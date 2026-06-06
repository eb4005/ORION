"""
ORION Pipeline Configuration
"""
import os
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Config:
    # LLM 
    groq_api_key: str = field(default_factory=lambda: os.environ.get("GROQ_API_KEY", ""))
    groq_base_url: str = "https://api.groq.com/openai/v1"
    groq_model: str = "llama-3.3-70b-versatile"   # swap to mixtral-8x7b-32768 if preferred
    groq_max_tokens: int = 4096
    groq_temperature: float = 0.1                  # low temperature for reproducibility

    # Storage / IO
    storage_base_path: str = field(
        default_factory=lambda: os.environ.get("STORAGE_BASE_PATH", "./data")
    )
    output_path: str = field(
        default_factory=lambda: os.environ.get("OUTPUT_PATH", "./output")
    )

    # Review API
    review_api_url: str = field(
        default_factory=lambda: os.environ.get("REVIEW_API_URL", "http://localhost:8080/api/review")
    )
    review_api_key: str = field(
        default_factory=lambda: os.environ.get("REVIEW_API_KEY", "")
    )

    # Execution limits
    max_doc_chars: int = 80_000              
    max_total_chars: int = 200_000           
    execution_timeout_seconds: int = 540     

    # Risk thresholds
    high_risk_composite_threshold: float = 7.0
    medium_risk_composite_threshold: float = 4.0


# Risk dimensions assessed for every submission
RISK_DIMENSIONS = [
    "financial_stability",       # Capital adequacy, solvency, liquidity
    "aml_cft_compliance",        # AML/CFT controls, KYC procedures
    "governance_integrity",      # Board quality, ownership transparency, conflicts
    "operational_resilience",    # IT security, BCP, vendor dependencies
    "regulatory_track_record",   # Prior sanctions, enforcement actions
    "data_privacy",              # GDPR / local data-protection alignment
    "market_conduct",            # Customer outcomes, complaints, fair dealing
]

# Authorization levels
AUTHORIZATION_LEVELS = ["FULL", "CONDITIONAL", "PROVISIONAL", "REFUSED"]

# Maximum score per dimension
MAX_DIMENSION_SCORE = 10.0
