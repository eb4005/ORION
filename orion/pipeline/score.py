"""
ORION Scoring Stage
- Uses Grok to score each risk dimension (0–10)
- Computes weighted composite score
- Determines authorization level
- Generates clarification questions
"""
from __future__ import annotations

import json
import logging
import math
from typing import Dict, List, Tuple

from .config import (
    AUTHORIZATION_LEVELS,
    RISK_DIMENSIONS,
    Config,
)
from .llm_client import GroqClient as GrokClient
from .models import (
    AuthorizationLevel,
    ClarificationQuestion,
    DimensionRating,
    ExtractedFacts,
    SubmissionMetadata,
)

logger = logging.getLogger("orion.score")

# Weights for composite score (must sum to 1.0)
DIMENSION_WEIGHTS: Dict[str, float] = {
    "financial_stability":     0.20,
    "aml_cft_compliance":      0.25,
    "governance_integrity":    0.20,
    "operational_resilience":  0.15,
    "regulatory_track_record": 0.10,
    "data_privacy":            0.05,
    "market_conduct":          0.05,
}
assert abs(sum(DIMENSION_WEIGHTS.values()) - 1.0) < 1e-9, "Weights must sum to 1.0"

SCORING_SYSTEM_PROMPT = """You are a senior risk officer at ORION, a financial regulatory authority. Your role is to assess authorization submissions for risk across defined dimensions.

Score each risk dimension from 0 to 10:
  0–3  = LOW risk (strong controls, clear evidence)
  4–6  = MEDIUM risk (partial evidence, minor gaps)
  7–9  = HIGH risk (significant gaps, red flags)
  10   = CRITICAL (disqualifying concern)

Also set confidence (0.0–1.0) based on how much evidence you have.

Return ONLY a valid JSON object in this exact structure:

{
  "ratings": [
    {
      "dimension": "<dimension_name>",
      "score": <float 0-10>,
      "confidence": <float 0-1>,
      "rationale": "<2-3 sentence explanation citing evidence>",
      "evidence_refs": ["<document filename or section>"]
    }
  ],
  "clarification_questions": [
    {
      "dimension": "<dimension_name>",
      "question": "<specific question>",
      "priority": "HIGH|MEDIUM|LOW",
      "blocking": true|false
    }
  ]
}

Dimensions to score: financial_stability, aml_cft_compliance, governance_integrity, operational_resilience, regulatory_track_record, data_privacy, market_conduct

Generate questions ONLY for material gaps. A blocking question means authorization cannot proceed without an answer.
Return ONLY JSON — no preamble."""


def build_scoring_prompt(
    metadata: SubmissionMetadata,
    facts: ExtractedFacts,
) -> str:
    meta_summary = {
        "applicant": metadata.applicant_name,
        "entity_type": metadata.applicant_legal_entity_type,
        "jurisdiction": metadata.jurisdiction,
        "activities": metadata.declared_activities,
        "revenue_usd": metadata.estimated_annual_revenue_usd,
        "employees": metadata.num_employees,
        "existing_licenses": metadata.existing_licenses,
    }

    facts_dict = facts.model_dump(exclude={"raw_llm_response"})

    return (
        "## APPLICANT SUMMARY\n"
        f"```json\n{json.dumps(meta_summary, indent=2, default=str)}\n```\n\n"
        "## EXTRACTED FACTS\n"
        f"```json\n{json.dumps(facts_dict, indent=2, default=str)}\n```\n\n"
        f"Score the submission across the 7 risk dimensions listed."
    )


def score_dimensions(
    metadata: SubmissionMetadata,
    facts: ExtractedFacts,
    llm: GrokClient,
    cfg: Config,
) -> Tuple[List[DimensionRating], List[ClarificationQuestion]]:
    """
    Ask Grok to score all dimensions and return questions.
    Falls back to maximum-risk scores if LLM fails.
    """
    prompt = build_scoring_prompt(metadata, facts)
    logger.info("Running dimension scoring")

    try:
        result = llm.json_chat(SCORING_SYSTEM_PROMPT, prompt)
        ratings = [DimensionRating(**r) for r in result.get("ratings", [])]
        questions = [
            ClarificationQuestion(**q) for q in result.get("clarification_questions", [])
        ]

        # Ensure all dimensions are present; fill missing with score=5, confidence=0.3
        rated_dims = {r.dimension for r in ratings}
        for dim in RISK_DIMENSIONS:
            if dim not in rated_dims:
                logger.warning("Missing score for dimension '%s', using default", dim)
                ratings.append(
                    DimensionRating(
                        dimension=dim,
                        score=5.0,
                        confidence=0.3,
                        rationale="No evidence found — defaulting to medium risk.",
                        evidence_refs=[],
                    )
                )
        logger.info("Scored %d dimensions, %d questions generated", len(ratings), len(questions))
        return ratings, questions

    except Exception as exc:
        logger.error("Scoring failed: %s", exc)
        # Conservative fallback: HIGH risk across the board
        ratings = [
            DimensionRating(
                dimension=dim,
                score=7.5,
                confidence=0.1,
                rationale=f"Scoring failed due to LLM error: {exc}",
                evidence_refs=[],
            )
            for dim in RISK_DIMENSIONS
        ]
        return ratings, []


def compute_composite_score(ratings: List[DimensionRating]) -> float:
    """Weighted mean of dimension scores."""
    scores_by_dim = {r.dimension: r.score for r in ratings}
    total = sum(
        DIMENSION_WEIGHTS.get(dim, 0.0) * scores_by_dim.get(dim, 5.0)
        for dim in DIMENSION_WEIGHTS
    )
    return round(total, 2)


def determine_authorization(
    composite: float,
    ratings: List[DimensionRating],
    questions: List[ClarificationQuestion],
    cfg: Config,
) -> Tuple[AuthorizationLevel, str]:
    """
    Map composite score and signals to an authorization level.

    Rules (in priority order):
    1. Any dimension score ≥ 9.5 → REFUSED
    2. Blocking clarification questions open → PROVISIONAL
    3. Composite ≥ high_threshold → REFUSED
    4. Composite ≥ medium_threshold → CONDITIONAL
    5. Otherwise → FULL
    """
    critical = [r for r in ratings if r.score >= 9.5]
    if critical:
        dims = ", ".join(r.dimension for r in critical)
        return (
            AuthorizationLevel.REFUSED,
            f"Critical risk detected in dimension(s): {dims}. Authorization refused pending resolution.",
        )

    blocking = [q for q in questions if q.blocking]
    if blocking:
        qs = "; ".join(q.question[:80] + "..." for q in blocking[:3])
        return (
            AuthorizationLevel.PROVISIONAL,
            f"Blocking clarifications required before full assessment: {qs}",
        )

    if composite >= cfg.high_risk_composite_threshold:
        return (
            AuthorizationLevel.REFUSED,
            f"Composite risk score {composite:.1f}/10 exceeds refusal threshold ({cfg.high_risk_composite_threshold}). Significant concerns across multiple dimensions.",
        )

    if composite >= cfg.medium_risk_composite_threshold:
        return (
            AuthorizationLevel.CONDITIONAL,
            f"Composite risk score {composite:.1f}/10 indicates moderate risk. Authorization may proceed with conditions and enhanced supervisory monitoring.",
        )

    return (
        AuthorizationLevel.FULL,
        f"Composite risk score {composite:.1f}/10 is within acceptable bounds. Full authorization is recommended subject to standard ongoing supervision.",
    )
