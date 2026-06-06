"""
ORION Extraction Stage
Uses Grok to pull structured facts from the submission context.
"""
from __future__ import annotations

import json
import logging
from typing import List

from .config import Config
from .llm_client import GroqClient as GrokClient
from .models import ExtractedDocument, ExtractedFacts, SubmissionMetadata

logger = logging.getLogger("orion.extract")

EXTRACTION_SYSTEM_PROMPT = """You are a financial regulatory analyst assistant for ORION, a public authority that reviews authorization submissions from firms in regulated financial and digital infrastructure sectors.

Your task is to extract structured facts from a submission dossier. You will be given:
1. Submission metadata (JSON)
2. Extracted text from supporting documents

Return ONLY a valid JSON object with the following fields (use null for fields with no evidence):

{
  "capital_adequacy_notes": "<summary of capital base, solvency ratios, liquidity position, or null>",
  "aml_controls_described": "<summary of AML/CFT controls, KYC process, transaction monitoring, or null>",
  "governance_structure": "<summary of board composition, management, ownership chain, or null>",
  "beneficial_owners": ["<name + ownership % if available>"],
  "it_security_measures": "<summary of cybersecurity controls, data protection, BCP/DR, or null>",
  "prior_regulatory_actions": "<any enforcement actions, sanctions, license revocations, or null>",
  "data_handling_practices": "<summary of data storage, processing, third-party sharing, or null>",
  "customer_complaint_process": "<summary of complaints handling procedure, or null>",
  "key_risks_self_declared": ["<risk the applicant acknowledges>"],
  "missing_information": ["<critical item not found in the submission>"]
}

Be precise. Only include what is evidenced. Do not speculate. Return ONLY JSON — no preamble, no explanation."""


def build_extraction_prompt(metadata: SubmissionMetadata, docs: List[ExtractedDocument]) -> str:
    """Construct the user-facing extraction prompt."""
    parts = ["## SUBMISSION METADATA\n```json"]
    meta_dict = metadata.model_dump(exclude={"documents"})
    parts.append(json.dumps(meta_dict, indent=2, default=str))
    parts.append("```\n")

    parts.append("## SUPPORTING DOCUMENTS\n")
    for doc in docs:
        parts.append(f"### Document: {doc.filename} (id={doc.doc_id})")
        if "[UNAVAILABLE" in doc.content or "[EXTRACTION FAILED" in doc.content:
            parts.append(f"*{doc.content}*\n")
        else:
            parts.append(doc.content[:8000])   # per-doc cap in prompt
            if doc.truncated or len(doc.content) > 8000:
                parts.append("\n[... content truncated ...]")
            parts.append("")

    return "\n".join(parts)


def extract_facts(
    metadata: SubmissionMetadata,
    docs: List[ExtractedDocument],
    llm: "GrokClient",
    cfg: Config,
) -> ExtractedFacts:
    """
    Call Grok to extract structured facts.
    Falls back to an empty ExtractedFacts on LLM failure.
    """
    prompt = build_extraction_prompt(metadata, docs)
    logger.info("Running fact extraction (prompt ~%d chars)", len(prompt))

    try:
        result = llm.json_chat(EXTRACTION_SYSTEM_PROMPT, prompt)
        facts = ExtractedFacts(**{
            k: result.get(k) for k in ExtractedFacts.model_fields.keys()
            if k != "raw_llm_response"
        })
        facts.raw_llm_response = json.dumps(result)
        logger.info(
            "Extraction complete — %d missing items flagged",
            len(facts.missing_information),
        )
        return facts
    except Exception as exc:
        logger.error("Fact extraction failed: %s", exc)
        return ExtractedFacts(
            missing_information=["EXTRACTION FAILED — manual review required"],
            raw_llm_response=str(exc),
        )
