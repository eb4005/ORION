"""
ORION Test Suite
Run with: pytest tests/ -v
"""
import json
import os
import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))

from pipeline.config import Config, RISK_DIMENSIONS
from pipeline.ingest import load_submission, compute_hash, extract_text
from pipeline.models import (
    AuthorizationLevel,
    DocumentRef,
    ExtractedFacts,
    RiskAssessment,
    DimensionRating,
    SubmissionMetadata,
)
from pipeline.score import compute_composite_score, determine_authorization


# ── Fixtures ──────────────────────────────────────────────────────

@pytest.fixture
def sample_submission_path():
    return str(Path(__file__).parent.parent / "data/sample_submission/submission.json")


@pytest.fixture
def cfg():
    c = Config()
    c.storage_base_path = str(Path(__file__).parent.parent / "data")
    c.output_path = "/tmp/orion_test_output"
    c.grok_api_key = "test-key"
    return c


@pytest.fixture
def sample_metadata(sample_submission_path):
    metadata, _ = load_submission(sample_submission_path)
    return metadata


# ── Ingest Tests ──────────────────────────────────────────────────

def test_load_submission(sample_submission_path):
    metadata, raw = load_submission(sample_submission_path)
    assert metadata.submission_id == "ORION-2024-00417"
    assert metadata.applicant_name == "NovaPay Financial Technologies Ltd"
    assert len(metadata.documents) == 3
    assert raw  # non-empty string


def test_compute_hash_deterministic():
    data = '{"test": 1}'
    h1 = compute_hash(data)
    h2 = compute_hash(data)
    assert h1 == h2
    assert len(h1) == 64  # SHA-256 hex


def test_extract_text_txt(tmp_path, cfg):
    content = "Hello world test document content."
    f = tmp_path / "test.txt"
    f.write_text(content)
    doc = DocumentRef(doc_id="d1", filename="test.txt", storage_path=str(f))
    extracted = extract_text(doc, str(f), max_chars=1000)
    assert extracted.content == content
    assert not extracted.truncated


def test_extract_text_truncation(tmp_path, cfg):
    content = "x" * 2000
    f = tmp_path / "big.txt"
    f.write_text(content)
    doc = DocumentRef(doc_id="d2", filename="big.txt", storage_path=str(f))
    extracted = extract_text(doc, str(f), max_chars=500)
    assert extracted.truncated
    assert len(extracted.content) <= 600  # 500 + truncation message


def test_extract_text_missing_file():
    doc = DocumentRef(doc_id="d3", filename="gone.txt", storage_path="/tmp/gone_zzz.txt")
    extracted = extract_text(doc, "/tmp/gone_zzz.txt", max_chars=1000)
    assert "UNAVAILABLE" in extracted.content or "EXTRACTION FAILED" in extracted.content


# ── Scoring Tests ─────────────────────────────────────────────────

def make_ratings(score: float) -> list:
    return [
        DimensionRating(
            dimension=d, score=score, confidence=0.8, rationale="test"
        )
        for d in RISK_DIMENSIONS
    ]


def test_composite_score_low_risk():
    ratings = make_ratings(2.0)
    score = compute_composite_score(ratings)
    assert 1.5 <= score <= 2.5


def test_composite_score_high_risk():
    ratings = make_ratings(8.0)
    score = compute_composite_score(ratings)
    assert 7.5 <= score <= 8.5


def test_determine_authorization_full():
    cfg = Config()
    ratings = make_ratings(2.0)
    score = compute_composite_score(ratings)
    level, rationale = determine_authorization(score, ratings, [], cfg)
    assert level == AuthorizationLevel.FULL


def test_determine_authorization_conditional():
    cfg = Config()
    ratings = make_ratings(5.0)
    score = compute_composite_score(ratings)
    level, _ = determine_authorization(score, ratings, [], cfg)
    assert level == AuthorizationLevel.CONDITIONAL


def test_determine_authorization_refused_high_score():
    cfg = Config()
    ratings = make_ratings(8.5)
    score = compute_composite_score(ratings)
    level, _ = determine_authorization(score, ratings, [], cfg)
    assert level == AuthorizationLevel.REFUSED


def test_determine_authorization_refused_critical_dimension():
    cfg = Config()
    ratings = make_ratings(3.0)
    ratings[0] = DimensionRating(
        dimension=ratings[0].dimension,
        score=9.8,
        confidence=0.9,
        rationale="critical",
    )
    score = compute_composite_score(ratings)
    level, _ = determine_authorization(score, ratings, [], cfg)
    assert level == AuthorizationLevel.REFUSED


def test_determine_authorization_provisional_blocking_question():
    from pipeline.models import ClarificationQuestion
    cfg = Config()
    ratings = make_ratings(2.0)
    score = compute_composite_score(ratings)
    questions = [ClarificationQuestion(dimension="aml_cft_compliance", question="?", blocking=True)]
    level, _ = determine_authorization(score, ratings, questions, cfg)
    assert level == AuthorizationLevel.PROVISIONAL


# ── Model Validation ──────────────────────────────────────────────

def test_dimension_rating_clamps():
    r = DimensionRating(dimension="test", score=10.0, confidence=1.0, rationale="x")
    assert r.score == 10.0

    with pytest.raises(Exception):
        DimensionRating(dimension="test", score=11.0, confidence=1.0, rationale="x")


def test_risk_assessment_serialisation():
    ratings = make_ratings(3.0)
    composite = compute_composite_score(ratings)
    assessment = RiskAssessment(
        submission_id="TEST-001",
        applicant_name="Test Corp",
        dimension_ratings=ratings,
        composite_score=composite,
        recommended_authorization=AuthorizationLevel.FULL,
        authorization_rationale="Test rationale",
    )
    data = assessment.model_dump()
    assert data["submission_id"] == "TEST-001"
    assert "assessment_id" in data
    assert len(data["dimension_ratings"]) == len(RISK_DIMENSIONS)
