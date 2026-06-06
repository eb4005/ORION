"""
Generate test submission files in PDF, DOCX, and XLSX formats.
Run from the orion directory: python data/generate_test_files.py
"""
import os
import json
import sys

# Output directory
OUT_DIR = os.path.join(os.path.dirname(__file__), "test_multiformat")
os.makedirs(OUT_DIR, exist_ok=True)

# ─── Company data ───
COMPANY = "ArcFinance Solutions GmbH"

BUSINESS_PLAN_TEXT = f"""{COMPANY}
BUSINESS PLAN AND FINANCIAL PROJECTIONS 2024–2027
Confidential – Submitted to ORION for Authorization Review

EXECUTIVE SUMMARY
{COMPANY} is a German-incorporated fintech company seeking authorization in RegZone Alpha
to operate as a digital lending platform and payment processor. Founded in 2019, the company
has been operating under BaFin supervision and serves 5,000+ SME clients across the DACH region.

BUSINESS MODEL
ArcFinance targets SMEs and mid-market corporates in the DACH region, offering:
 - Digital loan origination and underwriting (AI-based credit scoring)
 - SEPA Instant payment processing
 - Working capital management tools
 - Invoice factoring via blockchain-verified invoices

FINANCIAL PROJECTIONS
Year 1 (2024): Revenue EUR 8.5M, Operating Profit EUR 0.9M, Cash reserves EUR 6.2M
Year 2 (2025): Revenue EUR 14.2M, Operating Profit EUR 2.8M, Cash reserves EUR 9.1M
Year 3 (2027): Revenue EUR 23.0M, Operating Profit EUR 5.5M, Cash reserves EUR 14.3M

CAPITAL BASE
Current shareholder equity: EUR 12.4M
Safeguarded client funds: EUR 45M (held in segregated account at Deutsche Bank)
Capital adequacy ratio: 18.7% (against 8% minimum requirement)
Subordinated debt: EUR 3M from EIF (European Investment Fund) — compliant tier 2 capital.

LIQUIDITY
ArcFinance maintains a minimum liquidity buffer of 6 months operating expenses (EUR 4.8M)
in ECB-eligible liquid assets. Daily liquidity monitoring by Treasury team (3 FTE).
Quarterly stress testing per EBA guidelines.

RISK MANAGEMENT
Chief Risk Officer: Dr. Klaus Weber (15 years experience, FRM certified)
Risk team: 6 FTE including credit risk, market risk, and operational risk specialists.
Enterprise Risk Management aligned with ISO 31000 and EBA Guidelines.
Risk appetite statement reviewed and approved by Board semi-annually.
Monthly risk dashboard presented to Board.
Credit risk: Internal rating model validated annually by external provider (Oliver Wyman).

TECHNOLOGY INFRASTRUCTURE
Core processing: Azure Germany (Frankfurt) — primary and secondary regions
Disaster recovery: RPO < 30 minutes, RTO < 2 hours (tested semi-annually)
Uptime (2024 YTD): 99.97%
Penetration testing: Semi-annual by TÜV Rheinland
ISO 27001 certified since 2022. SOC 2 Type II in progress.
SDLC with security gates and automated SAST/DAST scanning.

CUSTOMER COMPLAINT PROCESS
Customer Service team (6 FTE) handles all complaints.
Complaints tracked in Zendesk with SLA monitoring.
Target: 90% resolution within 7 business days.
2024 performance: 88% within 7 days, CSAT score 4.3/5.
Quarterly complaint analysis reported to Compliance.
BaFin complaints return filed on schedule.
"""

AML_POLICY_TEXT = f"""{COMPANY}
AML/CFT POLICY AND PROCEDURES MANUAL v4.2
Approved by Board: August 2024 | Next review: February 2025

1. POLICY STATEMENT
{COMPANY} is committed to preventing money laundering, terrorist financing,
and fraud. This policy complies with German GwG (Geldwäschegesetz) and EU AMLD6.

2. GOVERNANCE
MLRO (Geldwäschebeauftragter): Maria Hoffmann (CAMS, 12 years experience)
Deputy MLRO: Thomas Becker
Financial Crime team: 4 FTE
Board AML Oversight: Compliance Committee (meets bi-monthly)
External AML audit by KPMG annually.

3. CUSTOMER DUE DILIGENCE (CDD)
Standard CDD for all clients at onboarding:
 - Video-Ident or Post-Ident verification
 - Automated sanctions screening (World-Check) — continuous monitoring
 - PEP screening at onboarding and quarterly refresh
 - Company register (Handelsregister) verification for corporate clients
 - UBO identification and verification for all legal entities

Enhanced Due Diligence (EDD) triggered for:
 - High-risk countries (FATF grey/black list)
 - PEPs and their associates
 - Transactions > EUR 15,000 single or EUR 50,000 cumulative in 90 days
 - Complex corporate structures
 - Non-face-to-face business relationships exceeding defined thresholds

4. TRANSACTION MONITORING
System: SAS Anti-Money Laundering — rule-based with ML overlay
Alert volumes (H1 2024): 1,240 alerts, 156 escalated, 42 SARs filed
All SARs filed with FIU Germany within statutory timeframes.

5. RECORD KEEPING
All records retained for minimum 10 years per GwG requirements.
Encrypted storage in German-domiciled data centres (ISO 27001 certified).

6. TRAINING
Annual mandatory AML training for all employees.
Specialist training for compliance and customer-facing staff (semi-annual).
Training completion rate 2024: 99%.
"""

GOVERNANCE_DATA = {
    "Company": COMPANY,
    "Registration": "HRB 123456 (Munich)",
    "Jurisdiction": "Germany / RegZone Alpha (pending)",
    "Board Members": [
        {"Name": "Dr. Anna Richter", "Role": "Independent Chair", "Independent": True, "Background": "Former BaFin Director"},
        {"Name": "Stefan Gruber", "Role": "CEO", "Independent": False, "Background": "20 years banking, ex-Deutsche Bank MD"},
        {"Name": "Lisa Baumann", "Role": "CFO", "Independent": False, "Background": "CPA, ex-EY Partner"},
        {"Name": "Dr. Klaus Weber", "Role": "CRO", "Independent": False, "Background": "15 years risk, FRM certified"},
        {"Name": "Prof. Hans Mueller", "Role": "Independent NED", "Independent": True, "Background": "Finance professor, fintech researcher"},
        {"Name": "Sarah O'Brien", "Role": "Independent NED", "Independent": True, "Background": "Former Central Bank of Ireland supervisor"},
    ],
    "Ownership": [
        {"Shareholder": "EQT Growth Fund", "Percentage": "35%", "Jurisdiction": "Sweden", "Notes": "Regulated PE fund"},
        {"Shareholder": "Gruber & Baumann GmbH", "Percentage": "22%", "Jurisdiction": "Germany", "Notes": "Founders vehicle, UBOs verified"},
        {"Shareholder": "European Investment Fund", "Percentage": "15%", "Jurisdiction": "Luxembourg", "Notes": "EU institution"},
        {"Shareholder": "Employee Trust", "Percentage": "10%", "Jurisdiction": "Germany", "Notes": "ESOP"},
        {"Shareholder": "Other institutional", "Percentage": "18%", "Jurisdiction": "Various EU", "Notes": "All KYC verified"},
    ],
    "Regulatory History": "No enforcement actions. BaFin supervised since 2020. Clean supervisory record.",
    "Outsourcing": [
        {"Provider": "Microsoft Azure", "Function": "Cloud infrastructure", "Regulated": "Yes"},
        {"Provider": "World-Check (LSEG)", "Function": "Sanctions/PEP screening", "Regulated": "Yes"},
        {"Provider": "Oliver Wyman", "Function": "Credit model validation", "Regulated": "N/A"},
        {"Provider": "TÜV Rheinland", "Function": "Penetration testing", "Regulated": "N/A"},
    ]
}


def create_pdf(filepath, text):
    """Create a PDF from text content."""
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
    from reportlab.lib.units import mm

    doc = SimpleDocTemplate(filepath, pagesize=A4,
                            leftMargin=25*mm, rightMargin=25*mm,
                            topMargin=25*mm, bottomMargin=25*mm)
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle('CustomTitle', parent=styles['Heading1'], fontSize=14, spaceAfter=12)
    body_style = ParagraphStyle('CustomBody', parent=styles['Normal'], fontSize=10, leading=14, spaceAfter=6)

    elements = []
    for line in text.strip().split('\n'):
        line = line.strip()
        if not line:
            elements.append(Spacer(1, 6))
        elif line.isupper() or line.startswith(('EXECUTIVE', 'BUSINESS', 'FINANCIAL', 'CAPITAL',
                                                 'LIQUIDITY', 'RISK', 'TECHNOLOGY', 'CUSTOMER',
                                                 'GROWTH', '1.', '2.', '3.', '4.', '5.', '6.',
                                                 '7.', '8.')):
            # Escape special XML chars for reportlab
            safe = line.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
            elements.append(Paragraph(safe, title_style))
        else:
            safe = line.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
            elements.append(Paragraph(safe, body_style))

    doc.build(elements)
    print(f"  Created PDF: {filepath}")


def create_docx(filepath, text):
    """Create a DOCX from text content."""
    from docx import Document
    from docx.shared import Pt

    doc = Document()
    for line in text.strip().split('\n'):
        line = line.strip()
        if not line:
            continue
        if line.isupper() or line.startswith(('1.', '2.', '3.', '4.', '5.', '6.', '7.', '8.')):
            p = doc.add_heading(line, level=2)
        elif line.startswith(' -'):
            doc.add_paragraph(line.strip(), style='List Bullet')
        else:
            doc.add_paragraph(line)

    doc.save(filepath)
    print(f"  Created DOCX: {filepath}")


def create_xlsx(filepath, data):
    """Create an XLSX with governance data in multiple sheets."""
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill

    wb = Workbook()

    # Sheet 1: Board
    ws1 = wb.active
    ws1.title = "Board Composition"
    headers = ["Name", "Role", "Independent", "Background"]
    header_font = Font(bold=True, size=12)
    header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
    for col, h in enumerate(headers, 1):
        cell = ws1.cell(row=1, column=col, value=h)
        cell.font = header_font
        cell.fill = header_fill
    for row_idx, member in enumerate(data["Board Members"], 2):
        ws1.cell(row=row_idx, column=1, value=member["Name"])
        ws1.cell(row=row_idx, column=2, value=member["Role"])
        ws1.cell(row=row_idx, column=3, value="Yes" if member["Independent"] else "No")
        ws1.cell(row=row_idx, column=4, value=member["Background"])

    # Sheet 2: Ownership
    ws2 = wb.create_sheet("Ownership Structure")
    headers2 = ["Shareholder", "Percentage", "Jurisdiction", "Notes"]
    for col, h in enumerate(headers2, 1):
        cell = ws2.cell(row=1, column=col, value=h)
        cell.font = header_font
        cell.fill = header_fill
    for row_idx, owner in enumerate(data["Ownership"], 2):
        ws2.cell(row=row_idx, column=1, value=owner["Shareholder"])
        ws2.cell(row=row_idx, column=2, value=owner["Percentage"])
        ws2.cell(row=row_idx, column=3, value=owner["Jurisdiction"])
        ws2.cell(row=row_idx, column=4, value=owner["Notes"])

    # Sheet 3: Outsourcing
    ws3 = wb.create_sheet("Outsourcing Arrangements")
    headers3 = ["Provider", "Function", "Regulated"]
    for col, h in enumerate(headers3, 1):
        cell = ws3.cell(row=1, column=col, value=h)
        cell.font = header_font
        cell.fill = header_fill
    for row_idx, vendor in enumerate(data["Outsourcing"], 2):
        ws3.cell(row=row_idx, column=1, value=vendor["Provider"])
        ws3.cell(row=row_idx, column=2, value=vendor["Function"])
        ws3.cell(row=row_idx, column=3, value=vendor["Regulated"])

    # Sheet 4: Summary
    ws4 = wb.create_sheet("Summary")
    ws4.cell(row=1, column=1, value="Company").font = header_font
    ws4.cell(row=1, column=2, value=data["Company"])
    ws4.cell(row=2, column=1, value="Registration").font = header_font
    ws4.cell(row=2, column=2, value=data["Registration"])
    ws4.cell(row=3, column=1, value="Regulatory History").font = header_font
    ws4.cell(row=3, column=2, value=data["Regulatory History"])

    # Auto-width columns
    for ws in [ws1, ws2, ws3, ws4]:
        for col in ws.columns:
            max_len = max(len(str(cell.value or "")) for cell in col)
            ws.column_dimensions[col[0].column_letter].width = min(max_len + 2, 50)

    wb.save(filepath)
    print(f"  Created XLSX: {filepath}")


def create_submission_json(filepath):
    """Create the submission JSON referencing the multi-format files."""
    submission = {
        "submission_id": "ORION-2024-01567",
        "applicant_name": COMPANY,
        "applicant_legal_entity_type": "GmbH (German Limited Liability Company)",
        "jurisdiction": "RegZone Alpha",
        "declared_activities": [
            "digital_lending",
            "payment_processing",
            "working_capital_management",
            "invoice_factoring"
        ],
        "estimated_annual_revenue_usd": 9350000,
        "num_employees": 72,
        "existing_licenses": [
            "BaFin Payment Institution License (since 2020)",
            "ISO 27001 Certified (since 2022)"
        ],
        "principal_officers": [
            {
                "name": "Stefan Gruber",
                "role": "CEO",
                "nationality": "German",
                "years_in_fintech": 20
            },
            {
                "name": "Lisa Baumann",
                "role": "CFO",
                "nationality": "German",
                "years_in_fintech": 16,
                "certifications": ["CPA", "CFA"]
            },
            {
                "name": "Maria Hoffmann",
                "role": "MLRO",
                "nationality": "German",
                "years_in_fintech": 12,
                "certifications": ["CAMS"]
            }
        ],
        "documents": [
            {
                "doc_id": "DOC-001",
                "filename": "arcfinance_business_plan.pdf",
                "storage_path": "test_multiformat/arcfinance_business_plan.pdf",
                "doc_type": "pdf",
                "description": "Business plan and financial projections (PDF)"
            },
            {
                "doc_id": "DOC-002",
                "filename": "arcfinance_aml_policy.docx",
                "storage_path": "test_multiformat/arcfinance_aml_policy.docx",
                "doc_type": "docx",
                "description": "AML/CFT Policy and Procedures Manual (Word)"
            },
            {
                "doc_id": "DOC-003",
                "filename": "arcfinance_governance.xlsx",
                "storage_path": "test_multiformat/arcfinance_governance.xlsx",
                "doc_type": "xlsx",
                "description": "Corporate governance data (Excel)"
            }
        ],
        "submitted_at": "2024-11-20T08:30:00Z",
        "additional_metadata": {
            "submission_channel": "ORION_PORTAL",
            "application_type": "NEW_AUTHORIZATION",
            "application_fee_paid": True,
            "preferred_review_timeline": "standard"
        }
    }

    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(submission, f, indent=2)
    print(f"  Created JSON: {filepath}")


if __name__ == "__main__":
    print(f"Generating multi-format test files in {OUT_DIR}...\n")

    create_pdf(os.path.join(OUT_DIR, "arcfinance_business_plan.pdf"), BUSINESS_PLAN_TEXT)
    create_docx(os.path.join(OUT_DIR, "arcfinance_aml_policy.docx"), AML_POLICY_TEXT)
    create_xlsx(os.path.join(OUT_DIR, "arcfinance_governance.xlsx"), GOVERNANCE_DATA)
    create_submission_json(os.path.join(OUT_DIR, "submission.json"))

    print(f"\nDone! Run the pipeline with:")
    print(f"  python main.py run --submission data/test_multiformat/submission.json")
