"""
ORION Data Models — all pipeline I/O is typed and validated via Pydantic.
"""
from __future__ import annotations

import hashlib
import uuid
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field, field_validator


# ─────────────────────────────────────────────
# Input Models
# ─────────────────────────────────────────────

class DocumentRef(BaseModel):
    """Reference to a document in object storage."""
    doc_id: str
    filename: str
    storage_path: str                      # local path or s3:// URI
    doc_type: str = "unknown"              # pdf | docx | xlsx | unknown
    description: Optional[str] = None


class SubmissionMetadata(BaseModel):
    """Primary JSON payload describing the applicant."""
    submission_id: str
    applicant_name: str
    applicant_legal_entity_type: str       # e.g. LLC, PLC, LLP
    jurisdiction: str
    declared_activities: List[str]
    estimated_annual_revenue_usd: Optional[float] = None
    num_employees: Optional[int] = None
    existing_licenses: Optional[List[str]] = None
    principal_officers: Optional[List[Dict[str, Any]]] = None
    documents: List[DocumentRef] = Field(default_factory=list)
    submitted_at: Optional[str] = None
    additional_metadata: Dict[str, Any] = Field(default_factory=dict)


# ─────────────────────────────────────────────
# Intermediate Models
# ─────────────────────────────────────────────

class ExtractedDocument(BaseModel):
    """Parsed text content from a single document."""
    doc_id: str
    filename: str
    char_count: int
    truncated: bool = False
    content: str
    extraction_method: str = "unknown"


class ExtractedFacts(BaseModel):
    """Structured facts pulled from metadata + documents by the LLM."""
    capital_adequacy_notes: Optional[str] = None
    aml_controls_described: Optional[str] = None
    governance_structure: Optional[str] = None
    beneficial_owners: Optional[List[str]] = None
    it_security_measures: Optional[str] = None
    prior_regulatory_actions: Optional[str] = None
    data_handling_practices: Optional[str] = None
    customer_complaint_process: Optional[str] = None
    key_risks_self_declared: Optional[List[str]] = None
    missing_information: List[str] = Field(default_factory=list)
    raw_llm_response: Optional[str] = None


# ─────────────────────────────────────────────
# Output Models
# ─────────────────────────────────────────────

class DimensionRating(BaseModel):
    """Risk score and rationale for a single dimension."""
    dimension: str
    score: float = Field(ge=0.0, le=10.0)       # 0 = lowest risk, 10 = highest risk
    confidence: float = Field(ge=0.0, le=1.0)
    rationale: str
    evidence_refs: List[str] = Field(default_factory=list)  # doc_ids or section titles

    @field_validator("score", "confidence")
    @classmethod
    def round_two(cls, v: float) -> float:
        return round(v, 2)


class AuthorizationLevel(str, Enum):
    FULL = "FULL"
    CONDITIONAL = "CONDITIONAL"
    PROVISIONAL = "PROVISIONAL"
    REFUSED = "REFUSED"


class ClarificationQuestion(BaseModel):
    question_id: str = Field(default_factory=lambda: str(uuid.uuid4())[:8])
    dimension: str
    question: str
    priority: str = "MEDIUM"    # HIGH | MEDIUM | LOW
    blocking: bool = False       # True = must resolve before authorization


class RiskAssessment(BaseModel):
    """
    Final structured output — reviewer-ready.
    Includes all scoring, recommendations, and audit metadata.
    """
    # Identity
    assessment_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    submission_id: str
    applicant_name: str
    assessed_at: str = Field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )
    pipeline_version: str = "1.0.0"

    # Scores
    dimension_ratings: List[DimensionRating]
    composite_score: float = Field(ge=0.0, le=10.0)
    composite_method: str = "weighted_mean"

    # Recommendation
    recommended_authorization: AuthorizationLevel
    authorization_rationale: str

    # Clarifications
    clarification_questions: List[ClarificationQuestion] = Field(default_factory=list)
    blocking_questions_count: int = 0

    # Extracted facts (for audit trail)
    extracted_facts: Optional[ExtractedFacts] = None

    # Audit
    input_hash: Optional[str] = None        # SHA-256 of raw submission JSON
    documents_processed: List[str] = Field(default_factory=list)
    llm_calls_made: int = 0
    warnings: List[str] = Field(default_factory=list)

    # Reviewer override fields (populated downstream)
    reviewer_id: Optional[str] = None
    reviewer_override_level: Optional[str] = None
    reviewer_notes: Optional[str] = None
    reviewed_at: Optional[str] = None

    @field_validator("composite_score")
    @classmethod
    def round_composite(cls, v: float) -> float:
        return round(v, 2)
