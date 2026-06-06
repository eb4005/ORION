# ORION — Operational Risk & Integrity Office Assessment Pipeline


An end-to-end serverless pipeline that reviews authorization submissions and produces structured risk assessments for human analyst review. Built to evaluate high-risk financial and digital infrastructure services operating within regulated economic zones.

---

## Deliverables & Features Checklist

This project was built to perfectly meet the ORION assessment specifications:

- [x] **Ingests submission metadata and documents:** Seamlessly parses primary `submission.json` and extracts full text from external `PDF`, `DOCX`, `XLSX`, and `TXT` files.
- [x] **Extracts relevant facts and signals:** Uses an LLM (Groq Llama 3.3 70B) to intelligently pull structured, evidenced facts from messy, unstructured application dossiers.
- [x] **Produces risk ratings and composite scores:** Rates 7 predefined dimensions (0–10) with confidence levels, and aggregates them into a weighted composite risk score.
- [x] **Determines an authorization level:** Maps signals to 4 explicit authorization recommendations (`FULL`, `CONDITIONAL`, `PROVISIONAL`, `REFUSED`) based on strict risk thresholds.
- [x] **Generates follow-up questions:** Dynamically generates targeted clarification questions, flagging critical missing info as `blocking` for authorization.
- [x] **Emits a reviewer-ready result:** Outputs a strictly validated JSON payload (via Pydantic) complete with empty fields designed for a human reviewer's final override/notes.

###  Constraints Addressed
- **Serverless Execution Limit:** Enforces a configurable strict timeout and handles massive document sets safely via intelligent text truncation (proven up to 100+ pages).
- **Object Storage Support:** Extensible `DocumentRef` design supports both local file paths and cloud URIs (e.g., `s3://`).
- **External Review API:** Final payloads are POSTed automatically to an external review API endpoint (configurable via `.env`).
- **Auditable & Reproducible:** Enforces low-temperature deterministic LLM inference, generates an append-only `audit.jsonl` log, and hashes all input metadata for immutability.

---

## Architecture

See [`docs/architecture.pdf`](docs/architecture.pdf) for the full 2-page architecture design, technical trade-offs, and data-flow diagrams.

```text
submission.json + documents
        │
        ▼
┌─────────────────┐
│   1. INGEST     │  Load metadata JSON, extract text from PDF/DOCX/XLSX
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   2. EXTRACT    │  Groq LLM: pull structured facts from dossier
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   3. SCORE      │  Groq LLM: score 7 risk dimensions, generate questions
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   4. OUTPUT     │  Save JSON, write audit log, POST to review API
└─────────────────┘
```

---

##  Quick Start (Local Setup)

### 1. Install dependencies
```bash
pip install -r requirements.txt
```


### 2. Run the pipeline directly
```bash
python main.py run --submission data/sample_submission/submission.json
```

---

##  Docker Compose (Recommended)

The absolute easiest way to run the pipeline and explore all the test scenarios is using Docker Compose. It automatically reads your `.env` file, mounts the necessary volumes, and handles the Python environment.

### Run ALL 5 tests concurrently:
```bash
docker compose up --build
docker compose  up
```

### Run individual test scenarios:

We have included 5 distinct test scenarios to demonstrate the full capabilities of the pipeline:

1. **Original Sample** (Standard baseline test)
   ```bash
   docker compose run --rm novapay
   ```
2. **High-Risk Test** (Tests pipeline's ability to catch red flags and fail an applicant)
   ```bash
   docker compose run --rm vortex
   ```
3. **Low-Risk Test** (Tests a perfectly clean submission)
   ```bash
   docker compose run --rm sterling
   ```
4. **Multi-Format Test** (Tests ingestion of `PDF`, `DOCX`, and `XLSX` files)
   ```bash
   docker compose run --rm arcfinance
   ```
5. **Long Document Test** (Tests safe truncation and scaling on massive 100+ page PDFs)
   ```bash
   docker compose run --rm globaltrade
   ```

---

##  Running Unit Tests
A full suite of unit tests verifying deterministic hashing, document truncation, and scoring boundary mathematics.
```bash
pip install pytest
pytest tests/ -v
```

---

## Output Format

Each pipeline run produces:
1. `output/assessment_{submission_id}_{assessment_id}.json` — the full structured assessment.
2. `output/audit.jsonl` — append-only audit log of all system runs.

### Example Assessment JSON Output
```json
{
  "assessment_id": "39c308c1-92ac-451b-a683-899a5ec1c25d",
  "submission_id": "ORION-2024-00417",
  "applicant_name": "NovaPay Financial Technologies Ltd",
  "assessed_at": "2024-10-27T10:00:13Z",
  "composite_score": 3.9,
  "recommended_authorization": "PROVISIONAL",
  "authorization_rationale": "Blocking clarifications required before full assessment...",
  "dimension_ratings": [
    {
      "dimension": "aml_cft_compliance",
      "score": 2.5,
      "confidence": 0.85,
      "rationale": "Strong transaction monitoring in place...",
      "evidence_refs": ["novapay_aml_policy.txt"]
    }
  ],
  "clarification_questions": [
    {
      "question_id": "a1b2c3d4",
      "dimension": "governance_integrity",
      "question": "Can you provide an update on the status of the vacant independent director position?",
      "priority": "MEDIUM",
      "blocking": true
    }
  ],
  "blocking_questions_count": 1,
  "input_hash": "154ee9054a08581e...",
  "llm_calls_made": 2,
  "reviewer_id": null,
  "reviewer_override_level": null,
  "reviewer_notes": null
}
```

---

