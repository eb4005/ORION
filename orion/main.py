#!/usr/bin/env python3
"""
ORION CLI — run the risk assessment pipeline from the command line.

Usage:
    python -m orion.main run --submission data/sample_submission/submission.json
    python -m orion.main run --submission data/sample_submission/submission.json --log-level DEBUG
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

# Load .env file if python-dotenv is available (local dev)
try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).parent / ".env")
except ImportError:
    pass

# Add parent dir to path for local dev
sys.path.insert(0, str(Path(__file__).parent.parent))

from pipeline.config import Config
from pipeline.pipeline import run_pipeline, setup_logging


def cmd_run(args: argparse.Namespace) -> int:
    setup_logging(args.log_level)
    cfg = Config()
    if args.output:
        cfg.output_path = args.output
    if args.storage_path:
        cfg.storage_base_path = args.storage_path

    try:
        assessment = run_pipeline(args.submission, cfg=cfg)
        print("\n" + "=" * 60)
        print("ORION RISK ASSESSMENT COMPLETE")
        print("=" * 60)
        print(f"Submission ID   : {assessment.submission_id}")
        print(f"Applicant       : {assessment.applicant_name}")
        print(f"Composite Score : {assessment.composite_score:.2f} / 10.00")
        print(f"Authorization   : {assessment.recommended_authorization.value}")
        print(f"Blocking Qs     : {assessment.blocking_questions_count}")
        print(f"LLM Calls       : {assessment.llm_calls_made}")
        print(f"Assessment ID   : {assessment.assessment_id}")
        print("=" * 60)

        if assessment.clarification_questions:
            print("\nCLARIFICATION QUESTIONS:")
            for q in assessment.clarification_questions:
                marker = "[BLOCKING] " if q.blocking else ""
                print(f"  [{q.priority}] {marker}{q.question}")

        return 0
    except Exception as exc:
        print(f"\nERROR: {exc}", file=sys.stderr)
        return 1


def cmd_show(args: argparse.Namespace) -> int:
    """Pretty-print a saved assessment JSON."""
    try:
        with open(args.file) as f:
            data = json.load(f)
        print(json.dumps(data, indent=2))
        return 0
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="orion",
        description="ORION — Operational Risk & Integrity Office Assessment Pipeline",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # run command
    run_parser = subparsers.add_parser("run", help="Run the pipeline on a submission")
    run_parser.add_argument(
        "--submission", required=True,
        help="Path to the submission JSON file"
    )
    run_parser.add_argument(
        "--output", default=None,
        help="Output directory (overrides OUTPUT_PATH env var)"
    )
    run_parser.add_argument(
        "--storage-path", default=None,
        help="Base path for document storage (overrides STORAGE_BASE_PATH env var)"
    )
    run_parser.add_argument(
        "--log-level", default="INFO",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
    )
    run_parser.set_defaults(func=cmd_run)

    # show command
    show_parser = subparsers.add_parser("show", help="Pretty-print a saved assessment")
    show_parser.add_argument("file", help="Path to the assessment JSON file")
    show_parser.set_defaults(func=cmd_show)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
