"""
ORION Ingestion Stage
- Loads submission JSON
- Resolves document references from local/object storage
- Extracts text from PDF, DOCX, XLSX
- Applies truncation to stay within context limits
"""
from __future__ import annotations

import hashlib
import json
import logging
import os
from pathlib import Path
from typing import List, Tuple

from .config import Config
from .models import DocumentRef, ExtractedDocument, SubmissionMetadata

logger = logging.getLogger("orion.ingest")


def load_submission(json_path: str) -> Tuple[SubmissionMetadata, str]:
    """
    Load and validate the primary submission JSON.
    Returns (metadata, raw_json_string) for hashing.
    """
    with open(json_path, "r", encoding="utf-8") as f:
        raw = f.read()
    data = json.loads(raw)
    metadata = SubmissionMetadata(**data)
    logger.info(
        "Loaded submission %s for %s (%d documents)",
        metadata.submission_id,
        metadata.applicant_name,
        len(metadata.documents),
    )
    return metadata, raw


def compute_hash(raw_json: str) -> str:
    return hashlib.sha256(raw_json.encode("utf-8")).hexdigest()


def resolve_storage_path(doc: DocumentRef, base_path: str) -> str:
    """
    Resolve a document path.
    Supports:
      - Absolute paths
      - Relative paths (relative to base_path)
      - s3:// URIs (requires boto3, falls back gracefully)
    """
    path = doc.storage_path
    if path.startswith("s3://"):
        return _download_from_s3(path, base_path)
    if not os.path.isabs(path):
        path = os.path.join(base_path, path)
    return path


def _download_from_s3(s3_uri: str, cache_dir: str) -> str:
    """Download from S3 to local cache. Requires boto3."""
    try:
        import boto3

        bucket, key = s3_uri[5:].split("/", 1)
        local_path = os.path.join(cache_dir, "s3_cache", key.replace("/", "_"))
        os.makedirs(os.path.dirname(local_path), exist_ok=True)
        if not os.path.exists(local_path):
            s3 = boto3.client("s3")
            s3.download_file(bucket, key, local_path)
            logger.info("Downloaded s3://%s/%s -> %s", bucket, key, local_path)
        return local_path
    except ImportError:
        raise RuntimeError("boto3 required for S3 access. Install with: pip install boto3")


# ──────────────────────────────────────────────
# Text Extraction
# ──────────────────────────────────────────────

def extract_text(doc: DocumentRef, storage_path: str, max_chars: int) -> ExtractedDocument:
    """Dispatch to the appropriate extractor based on file type."""
    ext = Path(storage_path).suffix.lower()
    try:
        if ext == ".pdf":
            text, method = _extract_pdf(storage_path)
        elif ext in (".docx", ".doc"):
            text, method = _extract_docx(storage_path)
        elif ext in (".xlsx", ".xls", ".csv"):
            text, method = _extract_xlsx(storage_path)
        else:
            # Attempt plain text read
            with open(storage_path, "r", encoding="utf-8", errors="replace") as f:
                text = f.read()
            method = "plaintext"
    except Exception as exc:
        logger.warning("Failed to extract %s: %s", storage_path, exc)
        text = f"[EXTRACTION FAILED: {exc}]"
        method = "error"

    truncated = len(text) > max_chars
    if truncated:
        text = text[:max_chars] + "\n\n[... TRUNCATED FOR CONTEXT LIMIT ...]"
        logger.warning("Truncated %s to %d chars", doc.filename, max_chars)

    return ExtractedDocument(
        doc_id=doc.doc_id,
        filename=doc.filename,
        char_count=len(text),
        truncated=truncated,
        content=text,
        extraction_method=method,
    )


def _extract_pdf(path: str) -> Tuple[str, str]:
    try:
        import pdfplumber

        pages = []
        with pdfplumber.open(path) as pdf:
            for page in pdf.pages:
                t = page.extract_text()
                if t:
                    pages.append(t)
        return "\n\n".join(pages), "pdfplumber"
    except ImportError:
        pass

    # Fallback: pypdf
    try:
        from pypdf import PdfReader

        reader = PdfReader(path)
        pages = [p.extract_text() or "" for p in reader.pages]
        return "\n\n".join(pages), "pypdf"
    except ImportError:
        raise RuntimeError("Install pdfplumber or pypdf: pip install pdfplumber pypdf")


def _extract_docx(path: str) -> Tuple[str, str]:
    try:
        from docx import Document

        doc = Document(path)
        paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
        # Also extract tables
        for table in doc.tables:
            for row in table.rows:
                row_text = " | ".join(cell.text.strip() for cell in row.cells)
                if row_text.strip():
                    paragraphs.append(row_text)
        return "\n".join(paragraphs), "python-docx"
    except ImportError:
        raise RuntimeError("Install python-docx: pip install python-docx")


def _extract_xlsx(path: str) -> Tuple[str, str]:
    try:
        import openpyxl
        import csv
        from io import StringIO

        if path.endswith(".csv"):
            with open(path, "r", encoding="utf-8", errors="replace") as f:
                return f.read(), "csv"

        wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
        sheets = []
        for sheet_name in wb.sheetnames:
            ws = wb[sheet_name]
            rows = []
            for row in ws.iter_rows(values_only=True):
                row_text = " | ".join(str(c) if c is not None else "" for c in row)
                if row_text.strip(" |"):
                    rows.append(row_text)
            sheets.append(f"=== Sheet: {sheet_name} ===\n" + "\n".join(rows))
        return "\n\n".join(sheets), "openpyxl"
    except ImportError:
        raise RuntimeError("Install openpyxl: pip install openpyxl")


# ──────────────────────────────────────────────
# Public API
# ──────────────────────────────────────────────

def ingest(json_path: str, cfg: Config) -> Tuple[SubmissionMetadata, str, List[ExtractedDocument]]:
    """
    Full ingestion: load metadata, extract all documents.
    Returns (metadata, input_hash, extracted_docs).
    """
    metadata, raw_json = load_submission(json_path)
    input_hash = compute_hash(raw_json)

    docs: List[ExtractedDocument] = []
    total_chars = 0

    for doc_ref in metadata.documents:
        if total_chars >= cfg.max_total_chars:
            logger.warning(
                "Total char limit reached (%d). Skipping remaining documents.", cfg.max_total_chars
            )
            break

        remaining = cfg.max_total_chars - total_chars
        per_doc_limit = min(cfg.max_doc_chars, remaining)

        try:
            resolved = resolve_storage_path(doc_ref, cfg.storage_base_path)
            extracted = extract_text(doc_ref, resolved, per_doc_limit)
            docs.append(extracted)
            total_chars += extracted.char_count
            logger.info(
                "Extracted %s: %d chars (method=%s, truncated=%s)",
                doc_ref.filename,
                extracted.char_count,
                extracted.extraction_method,
                extracted.truncated,
            )
        except Exception as exc:
            logger.error("Could not process document %s: %s", doc_ref.filename, exc)
            docs.append(
                ExtractedDocument(
                    doc_id=doc_ref.doc_id,
                    filename=doc_ref.filename,
                    char_count=0,
                    truncated=False,
                    content=f"[UNAVAILABLE: {exc}]",
                    extraction_method="error",
                )
            )

    logger.info(
        "Ingestion complete: %d docs, %d total chars, hash=%s",
        len(docs),
        total_chars,
        input_hash[:16],
    )
    return metadata, input_hash, docs
