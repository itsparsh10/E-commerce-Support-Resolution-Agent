# E-commerce Support Resolution Agent

**Multi-agent RAG assistant** that reads internal policy documents and produces structured resolutions for customer support tickets—classification, decision, citations, customer-facing reply, and compliance checks—using **CrewAI**, **Google Gemini**, **FAISS**, and **local embeddings** (no embedding API key).

---

## Repository deliverables (required submission)

This repo is organized so reviewers can verify a complete **ingest → index → agents → evaluate** pipeline in one clone. The table below maps typical **GitHub submission** requirements (e.g. Purple Merit Technologies–style take-homes) to concrete paths and commands.

| Requirement | What to look at |
|-------------|-----------------|
| **Clear README** — setup & run | Sections [Quick start](#quick-start), [Commands at a glance](#commands-at-a-glance), [`run.py`](#runpy--cli-reference), [`run_eval.py`](#run_evalpy--evaluation--batch-output), [Testing](#testing) |
| **Ingestion** | `ingestion/` (load/chunk policies), top-level `ingest.py`, `python run.py --ingest` |
| **Indexing** | FAISS + embeddings in `ingestion/`; generated artifacts: `data/processed/chunks.json`, `vectorstore/index.faiss`, `vectorstore/index.pkl` |
| **Agent orchestration** | `orchestrator/crew.py` (CrewAI graph), `agents/` (triage, retriever, writer, compliance), entry `run.py` |
| **Evaluation** | `evaluation/test_tickets.json` (20 cases), `evaluation/evaluator.py`, `python run_eval.py` → `evaluation/results/eval_report.json` + `.md` |
| **Example inputs / outputs** | [Example JSON below](#example-input-and-output-json); sample tickets in `evaluation/test_tickets.json`; formatted reports from `orchestrator/text_format.py` |
| **Dependencies** | **`requirements.txt`** — install with pip; **`pyproject.toml`** — project name/version, Python constraint, `pytest` / `ruff` tool config, package discovery |

---

## Dependencies & packaging

| File | Role |
|------|------|
| [`requirements.txt`](requirements.txt) | Pinned runtime stack (CrewAI, LangChain, Gemini, FAISS, FastAPI, pytest, etc.). **Install:** `pip install -r requirements.txt` |
| [`pyproject.toml`](pyproject.toml) | Project metadata (`ecommerce-support-agent`), `requires-python = ">=3.11,<3.12"`, `[tool.pytest.ini_options]`, `[tool.ruff]` |

Optional: after a successful install, `pip freeze > requirements.lock.txt` for fully pinned repro.

---

## Example input and output (JSON)

**Input** — HTTP `POST /v1/resolve` and internal pipelines use `SupportTicket` (`schemas/input_schema.py`). Minimal shape:

```json
{
  "ticket_id": "TKT-001",
  "ticket_text": "My order arrived late and the item was damaged. I want a full refund.",
  "order_context": {
    "order_id": "ORD-9921",
    "order_date": "2024-11-01",
    "delivery_date": "2024-11-08",
    "item_category": "perishable",
    "fulfillment_type": "first_party",
    "shipping_region": "US-TX",
    "order_status": "delivered",
    "payment_method": "credit_card",
    "item_marked_final_sale": false,
    "item_opened": true
  }
}
```

**Output** — `ResolutionOutput` (`schemas/output_schema.py`). Illustrative structure (values vary per run):

```json
{
  "ticket_id": "TKT-001",
  "classification": "refund",
  "confidence": 0.85,
  "clarifying_questions": ["When did you report the damage?"],
  "decision": "needs_more_info",
  "rationale": "Policy requires timely reporting; ticket lacks confirmation of timing.",
  "citations": ["perishables_policy.txt::chunk_1"],
  "customer_response": "We understand your concern. Please confirm when you reported this issue so we can review eligibility.",
  "internal_notes": "Verify report window vs delivery timestamp.",
  "compliance_passed": true,
  "compliance_notes": "",
  "compliance_all_supported": true,
  "compliance_hallucination": false
}
```

**CLI (human-readable report):** `python run.py` or `python run.py --ticket-id TKT-009` prints the same sections as labeled text (see `orchestrator/text_format.py`). **Structured JSON:** append `--json`.

---

## Why this exists

| Challenge | How this project addresses it |
|-----------|--------------------------------|
| Policies are long and scattered | **Retrieval** over chunked policy PDFs/text with FAISS + sentence-transformers |
| Answers must follow policy, not invent rules | **Evidence-first retrieval** (score thresholds), **structured JSON writer**, **compliance reviewer** with rewrite/escalation |
| Ops need explainability | **Citations** as `file::chunk_id`, rationale, and compliance flags in every resolution |
| Many ticket types | **20 evaluation cases** (standard, exceptions, conflicts, not-in-policy) with rubric-style metrics |

---

## What you get (recruiter / reviewer checklist)

- **End-to-end pipeline:** ingest → index → multi-agent crew → `ResolutionOutput` (Pydantic).
- **Explicit architecture:** triage → retriever → writer → compliance; configurable in `orchestrator/` and `agents/`.
- **Runnable locally:** one venv, `pip install -r requirements.txt`, `.env` with `GEMINI_API_KEY`.
- **Evaluation script:** `python run_eval.py` batches tickets, prints **full resolution reports** per batch, writes `evaluation/results/eval_report.json` + `.md`.
- **Tests:** `pytest`—JSON parsing, bootstrap, HTTP API, ticket loader, dataset shape—**no live Gemini calls** in the default suite (suitable for CI).
- **HTTP API:** `POST /v1/resolve` for integration demos (`python run.py --serve`).

---

## Tech stack

| Layer | Choice |
|-------|--------|
| Orchestration | CrewAI |
| LLM | Gemini via LangChain (`langchain-google-genai`) |
| Vector search | FAISS (`faiss-cpu`) |
| Embeddings | `sentence-transformers` (`all-MiniLM-L6-v2`), local |
| Chunking | `tiktoken` (cl100k_base), 400 tokens / 80 overlap |
| API | FastAPI + Uvicorn |
| Config / validation | Pydantic v2, `python-dotenv` |
| CLI UX (eval) | Rich (spinner, panels) |

**Python:** `3.11` (see `pyproject.toml` / `requires-python`).

---

## Quick start

```bash
cd ecommerce-support-agent
python3.11 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env               # add GEMINI_API_KEY from https://aistudio.google.com/apikey
python run.py                      # sample ticket; auto-ingests if vectorstore/ is missing
```

If `.env` is missing on first run, the app may copy `.env.example` and exit until you add the key.

---

## Commands at a glance

| Goal | Command |
|------|---------|
| Resolve the built-in sample ticket | `python run.py` |
| Resolve one evaluation ticket by ID | `python run.py --ticket-id TKT-009` |
| List evaluation tickets (no API key) | `python run.py --list-tickets` |
| Build FAISS index only (no LLM) | `python run.py --ingest` |
| Run HTTP API | `python run.py --serve` |
| **Full evaluation (20 tickets)** | `python run_eval.py` |
| **Automated tests** | `pytest` or `pytest -q` |

---

## Architecture (high level)

```mermaid
flowchart LR
  subgraph ingest [Ingestion]
    Raw[data/raw policies]
    Chunks[data/processed/chunks.json]
    VS[vectorstore FAISS]
    Raw --> Chunks --> VS
  end
  subgraph crew [Crew]
    T[Triage]
    R[Policy retriever]
    W[Resolution writer]
    C[Compliance]
    T --> R --> W --> C
  end
  Ticket[SupportTicket] --> crew
  VS --> R
  crew --> Out[ResolutionOutput]
```

- **Layer 2 retrieval:** at least **2** chunks with relevance ≥ **0.45** (see `orchestrator/crew.py`).
- **Agents:** triage → policy retrieval (citations) → resolution writer (JSON) → compliance (rewrite / escalation gate).
- **Policies:** synthetic **Northstar Commerce Group** pack under `data/raw/` (~12 documents; see `data/raw/sources.md`).

---

## `run.py` — CLI reference

| Command | Behavior |
|---------|----------|
| `python run.py` | Sample ticket; auto-ingest if index missing |
| `python main.py` | Same entry behavior |
| `python run.py --list-tickets` | Print ticket IDs from `evaluation/test_tickets.json` (no key) |
| `python run.py --ticket-id TKT-XXX` | Resolve one case from the evaluation JSON |
| `python run.py --ticket-index N` | Same, **1-based** index |
| `python run.py --json` | Print `ResolutionOutput` as JSON |
| `python run.py --ingest` | Build `data/processed/chunks.json` + `vectorstore/` only |
| `python run.py --serve` | API on `127.0.0.1:8000` (override `--host` / `--port`) |
| `python run.py --no-auto-ingest` | Fail if index missing (no silent ingest) |

### HTTP API (`python run.py --serve`)

| Endpoint | Purpose |
|----------|---------|
| `GET /health` | Index present + Gemini key configured |
| `POST /v1/resolve` | Body: `SupportTicket` (`schemas/input_schema.py`) → `ResolutionOutput` |

```bash
curl -s http://127.0.0.1:8000/health
```

### Ingest only (alias)

```bash
python ingest.py
```

Same as `python run.py --ingest`. Optional corpus regeneration: `python scripts/generate_policy_corpus.py`.

---

## `run_eval.py` — evaluation & batch output

**Important:** Each Gemini call processes **one ticket at a time**. `evaluation/test_tickets.json` is read locally to build `SupportTicket` objects; the model does **not** receive the entire JSON in one request.

### Full run (all tickets)

```bash
python run_eval.py
```

**Default:** `--batch-size 2`. After each batch completes you get:

- A **full plain-text resolution** for every ticket in that batch (classification, clarifying questions, decision, **full rationale**, citations, customer response, internal notes, compliance)—same structure as `format_resolution_text` / production output.
- Rich UI: spinner while each ticket runs, then **panels** per ticket; `--no-rich` for plain logs (CI / no TTY).

**Outputs:**

- `evaluation/results/eval_report.json` — per-ticket summary + aggregate metrics  
- `evaluation/results/eval_report.md` — human-readable summary  

On failure (default), the run **stops** and writes a **partial** `eval_report.json` with `status: incomplete` and completed count.

| Flag | Purpose |
|------|---------|
| `--batch-size N` | Print full reports after every **N** tickets (default `2`) |
| `--batch-size 20` | One “wave” of output after all tickets (still one LLM call per ticket) |
| `--no-rich` | No spinner/panels |
| `--continue-on-error` | Record failed tickets, continue; may yield `complete_with_errors` |

### Single ticket (debug / demo)

```bash
python run_eval.py --list
python run_eval.py --ticket-id TKT-015
python run_eval.py --ticket-index 18 --json
```

Prints dataset metadata (expected decision, category) then resolution text or JSON.

### Metrics (full eval)

Report includes **citation coverage**, **unsupported-claim rate** (heuristic), **correct escalation rate** on conflict / not-in-policy cases, and category counts—useful for comparing runs, not as a legal guarantee.

---

## Testing

Configure pytest via `pyproject.toml` (`testpaths = tests`, `pythonpath = .`).

```bash
cd ecommerce-support-agent
source .venv/bin/activate
pytest              # full suite
pytest -q           # quiet
pytest -v           # verbose names
pytest tests/test_json_extract.py -q   # one file
```

| Test module | Covers |
|-------------|--------|
| `test_json_extract.py` | Writer JSON extraction helpers |
| `test_bootstrap.py` | Vector index / env assumptions used at startup |
| `test_server.py` | FastAPI app (no live Gemini) |
| `test_ticket_loader.py` | Evaluation JSON loading |
| `test_assignment_dataset.py` | Dataset shape / consistency |

The default suite **does not** call Gemini—safe for **CI** once dependencies are installed.

---

## Environment variables

| Variable | Purpose |
|----------|---------|
| `GEMINI_API_KEY` | **Required** for any LLM resolution |
| `GEMINI_MODEL` | Override model (e.g. `gemini-2.5-flash` if quota errors) |
| `PROJECT_ROOT` | Optional absolute path if cwd differs |
| `CREWAI_TRACING_ENABLED` | `false` recommended for non-interactive runs |
| `CREWAI_SKIP_HOME_REDIRECT` | Set to `1` to skip portable CrewAI home redirect |

---

## Project layout

```
ecommerce-support-agent/
├── agents/              # LLM factory, triage, retriever, writer, safety
├── orchestrator/        # Crew wiring, JSON parse, text formatting
├── ingestion/           # Chunking + FAISS index build
├── schemas/             # Input/output Pydantic models
├── evaluation/          # test_tickets.json, evaluator, results/
├── data/raw/            # Policy documents
├── data/processed/      # chunks.json (generated)
├── vectorstore/         # FAISS artifacts (generated; partial .gitignore)
├── tests/
├── run.py               # Main CLI
├── run_eval.py          # Batch evaluation
├── server.py            # FastAPI app
├── ingest.py
├── requirements.txt     # pip dependencies (primary install path)
└── pyproject.toml       # metadata, pytest/ruff, Python version
```

---

## Demo scenarios (evaluation IDs)

| Scenario | Ticket | Typical outcome shape |
|----------|--------|------------------------|
| Exception / final sale | `TKT-009` | Often `deny` or `needs_escalation` if evidence thin |
| Conflict / jurisdiction | `TKT-015` | Often `needs_escalation` |
| Not covered by policy | `TKT-018` | Often `needs_escalation` |

```bash
python run.py --ticket-id TKT-009
python run_eval.py --ticket-id TKT-009
```

---

## Troubleshooting

| Symptom | What to try |
|---------|-------------|
| `429` / quota | Change `GEMINI_MODEL` in `.env` to a model your project can use |
| Missing index | Run `python run.py --ingest` or let auto-ingest run |
| CrewAI home errors | Set `CREWAI_SKIP_HOME_REDIRECT=1` or ensure writable home |
| Long eval runs | Normal: 20 tickets × full multi-agent pipeline; reduce scope with `--ticket-id` |

---

## Reproducible installs

After a working `pip install -r requirements.txt`:

```bash
pip freeze > requirements.lock.txt
```

Use `requirements.lock.txt` for stricter repro (CI/production).

---

## License

MIT (see `pyproject.toml`).
