"""
ORION Pipeline Orchestrator
Ties together: ingest → extract → score → output
"""
from __future__ import annotations

import logging
import sys
from typing import Optional

from .config import Config
from .extract import extract_facts
from .ingest import ingest
from .llm_client import GroqClient
from .models import RiskAssessment
from .output import deliver
from .score import (
    compute_composite_score,
    determine_authorization,
    score_dimensions,
)

logger = logging.getLogger("orion.pipeline")


def run_pipeline(
    submission_json_path: str,
    cfg: Optional[Config] = None,
) -> RiskAssessment:
    """
    Execute the full ORION risk assessment pipeline.

    Args:
        submission_json_path: Path to the submission metadata JSON file.
        cfg: Pipeline configuration (defaults to Config()).

    Returns:
        A validated RiskAssessment object.
    """
    if cfg is None:
        cfg = Config()

    if not cfg.groq_api_key:
        raise EnvironmentError(
            "GROQ_API_KEY environment variable is not set. "
            "Obtain an API key from https://console.groq.com"
        )

    llm = GroqClient(cfg)

    # ── Stage 1: Ingest ─────────────────────────────────────────────
    logger.info("=== STAGE 1: INGESTION ===")
    metadata, input_hash, docs = ingest(submission_json_path, cfg)

    # ── Stage 2: Extract facts ──────────────────────────────────────
    logger.info("=== STAGE 2: EXTRACTION ===")
    facts = extract_facts(metadata, docs, llm, cfg)

    # ── Stage 3: Score ──────────────────────────────────────────────
    logger.info("=== STAGE 3: SCORING ===")
    ratings, questions = score_dimensions(metadata, facts, llm, cfg)
    composite = compute_composite_score(ratings)
    auth_level, auth_rationale = determine_authorization(composite, ratings, questions, cfg)

    # ── Assemble result ─────────────────────────────────────────────
    blocking_count = sum(1 for q in questions if q.blocking)
    assessment = RiskAssessment(
        submission_id=metadata.submission_id,
        applicant_name=metadata.applicant_name,
        dimension_ratings=ratings,
        composite_score=composite,
        composite_method="weighted_mean",
        recommended_authorization=auth_level,
        authorization_rationale=auth_rationale,
        clarification_questions=questions,
        blocking_questions_count=blocking_count,
        extracted_facts=facts,
        input_hash=input_hash,
        documents_processed=[d.doc_id for d in docs],
        llm_calls_made=llm.calls_made,
        warnings=[f"Document {d.filename} truncated" for d in docs if d.truncated],
    )

    # ── Stage 4: Deliver ────────────────────────────────────────────
    logger.info("=== STAGE 4: OUTPUT ===")
    summary = deliver(assessment, cfg)

    logger.info(
        "Pipeline complete | submission=%s | score=%.2f | auth=%s | blocking_q=%d",
        metadata.submission_id,
        composite,
        auth_level.value,
        blocking_count,
    )

    return assessment


def setup_logging(level: str = "INFO") -> None:
    logging.basicConfig(
        level=getattr(logging, level.upper(), logging.INFO),
        format="%(asctime)s [%(name)s] %(levelname)s: %(message)s",
        datefmt="%Y-%m-%dT%H:%M:%S",
        stream=sys.stdout,
    )
