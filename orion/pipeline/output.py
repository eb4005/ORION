"""
ORION Output Stage
- Serialises the RiskAssessment to JSON
- Writes to local output path
- POSTs to the external review API
- Writes an audit log entry
"""
from __future__ import annotations

import json
import logging
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

import httpx

from .config import Config
from .models import RiskAssessment

logger = logging.getLogger("orion.output")


def save_assessment(assessment: RiskAssessment, cfg: Config) -> str:
    """Write the assessment JSON to the output directory. Returns the file path."""
    os.makedirs(cfg.output_path, exist_ok=True)
    filename = f"assessment_{assessment.submission_id}_{assessment.assessment_id[:8]}.json"
    filepath = os.path.join(cfg.output_path, filename)

    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(assessment.model_dump(), f, indent=2, default=str)

    logger.info("Assessment saved to %s", filepath)
    return filepath


def write_audit_log(assessment: RiskAssessment, cfg: Config, extra: Optional[dict] = None) -> str:
    """Append a single-line JSON audit record."""
    os.makedirs(cfg.output_path, exist_ok=True)
    log_path = os.path.join(cfg.output_path, "audit.jsonl")

    record = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "submission_id": assessment.submission_id,
        "assessment_id": assessment.assessment_id,
        "applicant": assessment.applicant_name,
        "composite_score": assessment.composite_score,
        "recommended_authorization": assessment.recommended_authorization,
        "llm_calls": assessment.llm_calls_made,
        "documents_processed": len(assessment.documents_processed),
        "blocking_questions": assessment.blocking_questions_count,
        "input_hash": assessment.input_hash,
        **(extra or {}),
    }

    with open(log_path, "a", encoding="utf-8") as f:
        f.write(json.dumps(record, default=str) + "\n")

    logger.info("Audit log appended: %s", log_path)
    return log_path


def post_to_review_api(assessment: RiskAssessment, cfg: Config) -> bool:
    """
    POST the assessment to the external reviewer API.
    Returns True on success, False on failure (non-blocking).
    """
    if not cfg.review_api_url or cfg.review_api_url.startswith("http://localhost:8080"):
        logger.info("Review API URL is localhost — skipping actual POST (dev mode)")
        return True

    headers = {"Content-Type": "application/json"}
    if cfg.review_api_key:
        headers["Authorization"] = f"Bearer {cfg.review_api_key}"

    payload = assessment.model_dump()

    try:
        resp = httpx.post(
            cfg.review_api_url,
            json=payload,
            headers=headers,
            timeout=30,
        )
        resp.raise_for_status()
        logger.info("Assessment posted to review API: HTTP %d", resp.status_code)
        return True
    except httpx.HTTPStatusError as exc:
        logger.error(
            "Review API returned HTTP %d: %s",
            exc.response.status_code,
            exc.response.text[:200],
        )
        return False
    except Exception as exc:
        logger.error("Failed to post to review API: %s", exc)
        return False


def deliver(assessment: RiskAssessment, cfg: Config) -> dict:
    """
    Full output stage:
    1. Save JSON to disk
    2. Write audit log
    3. POST to review API

    Returns a summary dict for CLI/logging.
    """
    file_path = save_assessment(assessment, cfg)
    audit_path = write_audit_log(assessment, cfg)
    api_ok = post_to_review_api(assessment, cfg)

    summary = {
        "assessment_id": assessment.assessment_id,
        "submission_id": assessment.submission_id,
        "composite_score": assessment.composite_score,
        "recommended_authorization": assessment.recommended_authorization,
        "blocking_questions": assessment.blocking_questions_count,
        "output_file": file_path,
        "audit_log": audit_path,
        "review_api_delivered": api_ok,
    }

    logger.info("Delivery complete: %s", json.dumps(summary, default=str))
    return summary
