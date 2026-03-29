"""CrewAI orchestration + programmatic RAG + anti-hallucination gates."""

from __future__ import annotations

import crewai_home

crewai_home.ensure()

import json
import os
from pathlib import Path

# Non-interactive runs: no tracing prompts or stdin (avoids shutdown crashes in CI/CLI).
os.environ.setdefault("CREWAI_TRACING_ENABLED", "false")

from crewai import Crew, Task
from dotenv import load_dotenv

from agents.llm_factory import get_chat_llm, get_crew_llm, message_text
from agents.resolution_agent import get_resolution_writer_prompt
from agents.safety_agent import validate_resolution_safety
from agents.policy_retriever_agent import create_policy_retriever_agent
from agents.triage_agent import create_triage_agent
from ingestion.indexer import load_index, search
from orchestrator.json_extract import extract_json_list, extract_json_object
from orchestrator.writer_parse import parse_writer_llm_output
from schemas.input_schema import SupportTicket
from schemas.output_schema import Decision, IssueType, ResolutionOutput

load_dotenv()

# Layer 2 — minimum evidence threshold (retriever)
MIN_CHUNKS_REQUIRED = 2
MIN_RELEVANCE_SCORE = 0.45

_MACHINE_JSON_INSTRUCTION = (
    "After the sections above, output EXACTLY one line starting with MACHINE_JSON: "
    "immediately followed by a single JSON object (no line breaks inside the JSON) with keys: "
    'decision (string: approve|deny|partial|needs_more_info|needs_escalation), rationale (string), '
    "citations (array of strings, each only file_name::chunk_id, **maximum 4 entries**), customer_response (string), "
    "internal_notes (string), classification (string: refund|shipping|payment|promo|fraud|dispute|other), "
    "confidence (number 0-1), clarifying_questions (array of strings, max 3), "
    "compliance_all_supported (boolean), compliance_hallucination (boolean)."
)


def _project_root() -> Path:
    env = os.getenv("PROJECT_ROOT")
    if env:
        return Path(env).resolve()
    return Path(__file__).resolve().parents[1]


def _load_prompt(name: str) -> str:
    return (_project_root() / "prompts" / name).read_text(encoding="utf-8")


def validate_evidence(retrieved_chunks: list[dict]) -> bool:
    high_quality = [
        c for c in retrieved_chunks if float(c.get("relevance_score", 0.0)) >= MIN_RELEVANCE_SCORE
    ]
    if len(high_quality) < MIN_CHUNKS_REQUIRED:
        return False
    return True


def direct_retrieval(
    query: str,
    top_k: int = 5,
    index_dir: str | Path | None = None,
) -> list[dict]:
    """Search the vector store (utility for tools / debugging)."""
    root = _project_root()
    idx_path = Path(index_dir) if index_dir else root / "vectorstore"
    index, chunks = load_index(str(idx_path))
    return search(query, index, chunks, top_k=top_k)


def _dedupe_chunks(rows: list[dict]) -> list[dict]:
    seen: dict[str, dict] = {}
    for r in rows:
        cid = r.get("chunk_id", "")
        if cid and cid not in seen:
            seen[cid] = r
    return list(seen.values())


def _format_evidence_block(chunks: list[dict]) -> str:
    parts = []
    for i, c in enumerate(chunks, 1):
        parts.append(
            f"--- Chunk {i} ---\n"
            f"chunk_id: {c.get('chunk_id')}\n"
            f"source: {c.get('source')}\n"
            f"doc_title: {c.get('doc_title', c.get('source'))}\n"
            f"relevance_score: {c.get('relevance_score', 'n/a')}\n"
            f"text:\n{c.get('text', '')}\n"
        )
    return "\n".join(parts)


def _parse_issue_type(raw: str) -> IssueType:
    key = raw.lower().strip().replace(" ", "_").replace("-", "_")
    mapping = {e.value: e for e in IssueType}
    return mapping.get(key, IssueType.other)


def _normalize_decision(raw: str) -> Decision:
    s = raw.lower().strip().replace("-", "_")
    s = s.replace(" ", "_")
    synonyms = {
        "needs_more_info": Decision.needs_more_info,
        "needs_escalation": Decision.needs_escalation,
        "approve": Decision.approve,
        "deny": Decision.deny,
        "partial": Decision.partial,
    }
    if s in synonyms:
        return synonyms[s]
    mapping = {e.value: e for e in Decision}
    return mapping.get(s, Decision.needs_escalation)


def _citations_as_strings(raw: object) -> list[str]:
    if raw is None:
        return []
    out: list[str] = []
    if isinstance(raw, list):
        for x in raw:
            if isinstance(x, str) and x.strip() and x.strip().lower() not in ("none", "n/a"):
                out.append(x.strip())
            elif isinstance(x, dict):
                cid = str(x.get("chunk_id", "")).strip()
                dt = str(x.get("doc_title", "") or x.get("source", "")).strip()
                if cid and "::" in cid:
                    out.append(cid)
                elif dt and cid:
                    tail = cid.split("::")[-1] if "::" in cid else cid
                    out.append(f"{dt}::{tail}")
                elif cid:
                    out.append(cid)
    return out[:4]


def run_ticket(ticket: SupportTicket) -> ResolutionOutput:
    root = _project_root()
    crew_llm = get_crew_llm(temperature=0)
    llm = get_chat_llm(temperature=0)
    llm_writer = get_chat_llm(temperature=0)

    index, chunk_store = load_index(str(root / "vectorstore"))

    # ── Triage (CrewAI) ───────────────────────────────────────────────
    triage_prompt = _load_prompt("triage_prompt.txt").format(
        ticket_text=ticket.ticket_text,
        order_context=ticket.order_context.model_dump_json(),
    )
    triage_agent = create_triage_agent(crew_llm)
    triage_task = Task(
        description=triage_prompt,
        agent=triage_agent,
        expected_output="JSON with issue_type, confidence, clarifying_questions",
    )
    crew_triage = Crew(
        agents=[triage_agent], tasks=[triage_task], verbose=False, tracing=False
    )
    triage_raw = str(crew_triage.kickoff())
    try:
        triage_json = extract_json_object(triage_raw)
    except (ValueError, json.JSONDecodeError):
        triage_json = {
            "issue_type": "other",
            "confidence": 0.4,
            "clarifying_questions": [],
        }
    issue_type_raw = triage_json.get("issue_type", "other")
    confidence = float(triage_json.get("confidence", 0.5))
    clarifying = triage_json.get("clarifying_questions") or []
    if isinstance(clarifying, str):
        clarifying = [clarifying]
    clarifying = clarifying[:3]
    classification = _parse_issue_type(str(issue_type_raw))

    # ── Query generation (LLM) ─────────────────────────────────────────
    rq_prompt = _load_prompt("retriever_prompt.txt").format(
        issue_type=issue_type_raw,
        ticket_text=ticket.ticket_text,
        order_context=ticket.order_context.model_dump_json(),
    )
    q_raw = llm.invoke(rq_prompt)
    try:
        queries = extract_json_list(message_text(q_raw))
    except (ValueError, json.JSONDecodeError):
        queries = [ticket.ticket_text[:500]]

    # ── Retrieve + Layer 2 validation ────────────────────────────────
    merged: list[dict] = []
    for q in queries[:5]:
        merged.extend(search(str(q), index, chunk_store, top_k=5))
    merged = _dedupe_chunks(merged)
    evidence_ok = validate_evidence(merged)

    # ── Retriever crew: structure citations from grounded chunks ───────
    retriever_agent = create_policy_retriever_agent(crew_llm)
    retriever_task = Task(
        description=(
            "You are given pre-retrieved chunks from the vector index (ground truth). "
            "Do not invent text. Output JSON ONLY: {\"citations_preview\": [{\"doc_title\", \"chunk_id\", \"excerpt\"}], "
            "\"summary\": \"one paragraph\"}\n\n"
            f"CHUNKS:\n{_format_evidence_block(merged)}"
        ),
        agent=retriever_agent,
        expected_output="JSON citations_preview",
    )
    crew_ret = Crew(
        agents=[retriever_agent], tasks=[retriever_task], verbose=False, tracing=False
    )
    ret_raw = str(crew_ret.kickoff())
    try:
        ret_json = extract_json_object(ret_raw)
    except (ValueError, json.JSONDecodeError):
        ret_json = {}

    retrieved_block = _format_evidence_block(merged)
    if ret_json.get("summary"):
        retrieved_block = f"{ret_json.get('summary')}\n\n{retrieved_block}"

    # ── Writer (strict structured prompt + MACHINE_JSON) ───────────────
    writer_base = get_resolution_writer_prompt()

    def run_writer(extra_instruction: str = "") -> dict:
        body = writer_base.format(
            policy_context=retrieved_block + extra_instruction,
            ticket_text=ticket.ticket_text,
            order_context=ticket.order_context.model_dump_json(),
            evidence_sufficient=("true" if evidence_ok else "false"),
            machine_json_instruction=_MACHINE_JSON_INSTRUCTION,
        )
        out = llm_writer.invoke(body)
        return parse_writer_llm_output(message_text(out))

    draft = run_writer()

    status, reason = validate_resolution_safety(draft, merged)
    if status == "REWRITE_REQUIRED":
        draft = run_writer(f"\n\nSAFETY REWRITE REQUIRED: {reason}\n")

    decision = _normalize_decision(str(draft.get("decision", "needs_escalation")))

    if not evidence_ok:
        decision = Decision.needs_escalation

    cq = draft.get("clarifying_questions")
    if isinstance(cq, list) and cq:
        clarifying = [str(x) for x in cq[:3]]
    conf_d = draft.get("confidence")
    if isinstance(conf_d, (int, float)):
        confidence = float(conf_d)
    cls_d = draft.get("classification")
    if isinstance(cls_d, str) and cls_d.strip():
        classification = _parse_issue_type(cls_d)

    # ── Compliance loop (Layer 3) ─────────────────────────────────────
    compliance_prompt_base = _load_prompt("compliance_prompt.txt")
    compliance_result: dict = {
        "compliance_passed": True,
        "compliance_notes": "",
        "action": "pass",
    }

    for _ in range(2):
        draft_str = json.dumps(draft, ensure_ascii=False)
        cp = compliance_prompt_base.format(
            draft_resolution=draft_str,
            retrieved_chunks=retrieved_block,
        )
        cout = llm.invoke(cp)
        try:
            compliance_result = extract_json_object(message_text(cout))
        except (ValueError, json.JSONDecodeError):
            compliance_result = {
                "compliance_passed": False,
                "compliance_notes": "Failed to parse compliance output",
                "action": "escalate",
            }

        action = str(compliance_result.get("action", "pass")).lower()
        if action == "escalate":
            decision = Decision.needs_escalation
            break
        if action == "rewrite":
            instr = compliance_result.get("rewrite_instructions") or compliance_result.get(
                "compliance_notes", ""
            )
            draft = run_writer(
                f"\n\nCOMPLIANCE REWRITE REQUIRED:\n{instr}\n",
            )
            decision = _normalize_decision(str(draft.get("decision", "needs_escalation")))
            continue
        if action == "pass":
            break

    compliance_passed = bool(compliance_result.get("compliance_passed", False))
    compliance_notes = str(compliance_result.get("compliance_notes", ""))

    if str(compliance_result.get("action", "")).lower() == "escalate":
        decision = Decision.needs_escalation

    citations = _citations_as_strings(draft.get("citations"))
    not_in_policy = "NOT IN POLICY" in str(draft.get("rationale", "")).upper()

    if decision in (Decision.approve, Decision.deny) and len(citations) == 0 and not not_in_policy:
        decision = Decision.needs_escalation
        compliance_passed = False
        compliance_notes += (
            " | Auto-escalation: approve/deny requires at least one citation (compliance rule)."
        )

    compliance_all_supported = bool(draft.get("compliance_all_supported", True))
    compliance_hallucination = bool(draft.get("compliance_hallucination", False))

    return ResolutionOutput(
        ticket_id=ticket.ticket_id,
        classification=classification,
        confidence=confidence,
        clarifying_questions=clarifying,
        decision=decision,
        rationale=str(draft.get("rationale", ""))[:4000],
        citations=citations,
        customer_response=str(draft.get("customer_response", ""))[:4000],
        internal_notes=str(draft.get("internal_notes", ""))[:4000],
        compliance_passed=compliance_passed,
        compliance_notes=compliance_notes,
        compliance_all_supported=compliance_all_supported,
        compliance_hallucination=compliance_hallucination,
    )
