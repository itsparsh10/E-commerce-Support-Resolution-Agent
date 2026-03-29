# E-commerce Support Agent — Design Write-Up

## 1. Architecture overview

The system is a **retrieve-then-generate** pipeline with **four CrewAI agents** (currently using **Google Gemini** via LangChain `ChatGoogleGenerativeAI`) and **programmatic FAISS retrieval**:

```mermaid
flowchart LR
  T[Triage Crew] --> Q[Query LLM]
  Q --> S[FAISS search + dedupe]
  S --> V[validate_evidence threshold]
  V --> R[Retriever Crew formats citations]
  R --> W[Writer LLM JSON]
  W --> C[Compliance LLM loop]
  C --> O[ResolutionOutput]
```

**Embeddings** use **sentence-transformers** `all-MiniLM-L6-v2` locally (no embedding API), stored in **FAISS** `IndexFlatIP` with L2-normalized vectors for cosine similarity.

## 2. Agent responsibilities and prompts

| Agent | Role | Prompt strategy |
|-------|------|-------------------|
| Triage | `issue_type`, confidence, ≤3 clarifying questions | `prompts/triage_prompt.txt` — JSON-only |
| Retriever | Confirms / structures citations from **ground-truth chunks** already retrieved in code | Avoids inventing policy; uses indexed text only |
| Writer | Decision, rationale, citations, customer + internal copy | `prompts/writer_prompt.txt` — **evidence-only**; `evidence_sufficient` flag |
| Compliance | pass / rewrite / escalate | `prompts/compliance_prompt.txt` — uncited claims, leakage, hallucination |

## 3. Data sources

Twelve synthetic documents in `data/raw/` (returns, cancellations, shipping, promos, disputes, marketplace, US/EU regional, perishables, final sale, hygiene, fraud). Total **~25,600+ words**. Regeneration: `scripts/generate_policy_corpus.py`. Metadata: `data/raw/sources.md`.

## 4. Chunking rationale

- **400 tokens:** fits a full clause + enough context for retrieval precision.
- **80-token overlap (~20%):** reduces boundary splits when a rule spans chunk edges.
- Implemented with **tiktoken** `cl100k_base` for stable token alignment with common LLM tokenizers.

## 5. Evaluation summary

`evaluation/test_tickets.json` holds **20** cases: **8** standard, **6** exception-heavy, **3** conflict, **3** not-in-policy. Run the full suite with `run_eval.py`, or one case with `run_eval.py --ticket-id TKT-015` / `run.py --ticket-index 15`. `run_eval.py` reports:

- **Citation coverage rate** — share of runs with ≥1 citation in structured output.
- **Unsupported claim rate** — share of runs where compliance flags unsupported/hallucinated content or an approve/deny/partial decision lacks citations outside NOT IN POLICY path.
- **Correct escalation rate** — among conflict + not-in-policy cases, how often the decision is `needs_escalation` or `needs_more_info`.

**Failure modes:** brittle JSON parsing from models, borderline relevance scores near **0.45**, and marketplace/EU edge cases that often require human judgment regardless of automation.

## 6. Next improvements

- **Async / batched retrieval** and **cross-encoder reranking** on candidate chunks.
- **Structured outputs** (tool / schema) for each stage to reduce parse errors.
- **Confidence calibration** on triage and retrieval scores.
- **Optional cloud embeddings** (e.g. Gemini or OpenAI) for higher recall on long-tail policy updates.

## 7. Model dependency note

An LLM is required for triage reasoning, draft generation, and compliance critique. Gemini is the current backend, but the implementation keeps provider-specific code in `agents/llm_factory.py`, so swapping to another LangChain-compatible model is straightforward.
