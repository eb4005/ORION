"""
Generate a long (~100 page) PDF test submission to verify the pipeline
handles large PDF documents with truncation correctly.
"""
import os
import json

OUT_DIR = os.path.join(os.path.dirname(__file__), "test_longdoc")
os.makedirs(OUT_DIR, exist_ok=True)

COMPANY = "GlobalTrade Infrastructure Holdings PLC"


def generate_business_plan_text():
    """Generate ~40 pages of business plan content."""
    sections = []
    sections.append(f"""{COMPANY}
COMPREHENSIVE BUSINESS PLAN AND FINANCIAL PROJECTIONS 2024-2030
Confidential - Submitted to ORION for Authorization Review
Version 3.7 | Board Approved: October 2024

EXECUTIVE SUMMARY

{COMPANY} ("GlobalTrade" or "the Company") is a UK-incorporated, publicly listed
financial infrastructure provider seeking expanded authorization in RegZone Alpha
to operate cross-border payment processing, trade finance facilitation, and
digital asset custody services. Founded in 2008, the Company has 16 years of
continuous regulatory compliance across 12 jurisdictions and serves over 45,000
institutional clients globally.

The Company processes approximately $180 billion in annual transaction volume
across its payment rails, with a 99.998% uptime record. GlobalTrade maintains
relationships with 340 correspondent banks and 89 central bank systems worldwide.

CAPITAL BASE
Current shareholder equity: $45M
Safeguarded client funds: $1.2B (held across 6 Tier 1 banks in segregated accounts)
Capital adequacy ratio: 22.4% (against 8% minimum requirement)
Investment grade credit rating: BBB+ (Fitch, 2024)
No outstanding debt instruments. Clean balance sheet.
Minimum liquidity buffer: 12 months operating expenses ($85M).

CUSTOMER COMPLAINT PROCESS
Dedicated Customer Relations team (18 FTE) handles all complaints across London, Dublin, Singapore.
Complaints logged in Salesforce Service Cloud with SLA tracking.
Target resolution: 90% within 5 business days, 100% within 30 days.
2024 performance: 91% resolved within 5 days, average satisfaction 4.4/5.
FCA complaints return filed on schedule. 847 complaints YTD, 23% upheld.
""")

    regions = [
        ("Asia-Pacific", ["Singapore", "Hong Kong", "Tokyo", "Sydney", "Mumbai"]),
        ("Europe", ["London", "Frankfurt", "Paris", "Amsterdam", "Zurich"]),
        ("Americas", ["New York", "Toronto", "Sao Paulo", "Mexico City", "Chicago"]),
        ("Middle East and Africa", ["Dubai", "Riyadh", "Johannesburg", "Lagos", "Cairo"]),
        ("Central and Eastern Europe", ["Warsaw", "Prague", "Budapest", "Bucharest", "Sofia"]),
    ]

    for region_name, cities in regions:
        sections.append(f"""
MARKET ANALYSIS: {region_name}

Regional Overview
GlobalTrade's {region_name} operations represent a significant portion of total group revenue.
The Company has maintained a physical presence in the region with offices in {', '.join(cities)}.
Direct connectivity to local payment schemes across the region enables real-time settlement.
Multi-currency treasury management capabilities support institutional clients.

The total addressable market for cross-border payment infrastructure in {region_name}
is estimated at over $100 billion annually, growing at a significant CAGR.
Digital transformation initiatives are accelerating demand for real-time settlement
and API-based payment infrastructure throughout the region.

Competitive Landscape
Key competitors include SWIFT gpi (dominant in correspondent banking), Ripple/ODL
(growing in remittance corridors), local RTGS systems (varies by country),
and regional fintechs (emerging players with aggregate market share growing).

Client Base and Revenue
The Company serves thousands of institutional clients in {region_name}, including
Tier 1 banks, regional banks, non-bank financial institutions, and corporate
treasury departments. Revenue streams include payment processing fees, FX conversion,
treasury management services, trade finance facilitation, and digital asset custody.

Regulatory Status
Licenses maintained across multiple jurisdictions in {region_name}.
All licenses current and in good standing. Last supervisory reviews satisfactory.
No enforcement actions or material findings in any jurisdiction.
""")

    for year in range(2024, 2031):
        base_rev = 180 + (year - 2024) * 20
        sections.append(f"""
FINANCIAL PROJECTIONS - YEAR {year}

Revenue Breakdown:
  Payment processing:      ${base_rev * 0.45:.0f}M
  FX services:             ${base_rev * 0.20:.0f}M
  Treasury management:     ${base_rev * 0.12:.0f}M
  Trade finance:           ${base_rev * 0.10:.0f}M
  Digital asset custody:   ${base_rev * 0.08:.0f}M
  Advisory and other:      ${base_rev * 0.05:.0f}M
  Total Revenue:           ${base_rev:.0f}M

Cost Structure:
  Technology and infrastructure: ${base_rev * 0.15:.0f}M (15% of revenue)
  Personnel:                     ${base_rev * 0.25:.0f}M
  Regulatory and compliance:     ${base_rev * 0.08:.0f}M
  Sales and marketing:           ${base_rev * 0.05:.0f}M
  General and administrative:    ${base_rev * 0.07:.0f}M
  Depreciation:                  ${base_rev * 0.04:.0f}M
  Total Operating Costs:         ${base_rev * 0.64:.0f}M

Operating Profit:                ${base_rev * 0.36:.0f}M (36% margin)
Net Profit:                      ${base_rev * 0.28:.0f}M
Cash Reserves:                   ${base_rev * 0.55:.0f}M
Capital Adequacy Ratio:          22%+
""")

    sections.append("""
TECHNOLOGY INFRASTRUCTURE

Core Payment Engine:
  Architecture: Microservices on Kubernetes (1,200+ services)
  Languages: Java 21, Kotlin, Go, Python 3.12
  Message broker: Apache Kafka (3 clusters, 500+ topics)
  Database: PostgreSQL 16 (primary), Apache Cassandra (event store)

Cloud Infrastructure:
  Primary: AWS eu-west-1 (Dublin)
  Secondary: AWS eu-central-1 (Frankfurt)
  DR: Azure West Europe (Amsterdam)
  Edge: 42 Cloudflare PoPs for API gateway

Security Certifications:
  ISO 27001:2022 (certified since 2015)
  SOC 2 Type II (since 2017)
  PCI DSS Level 1 (since 2016)
  SWIFT CSCF v2024 (compliant)
  ISO 22301 Business Continuity (certified 2023)

Penetration Testing:
  Quarterly external tests by NCC Group (CHECK/CREST accredited)
  Monthly internal red team exercises
  Bug bounty program (HackerOne, 340 valid reports lifetime)

Monitoring:
  Datadog APM (full distributed tracing)
  PagerDuty (incident management)
  SLO: 99.999% availability target (achieved 99.998% YTD)
  MTTR: 4.2 minutes average
""")

    # Repeat sections to bulk up
    base = "\n".join(sections)
    result = base
    for i in range(4):
        result += f"\n\nAPPENDIX {chr(65+i)}: DETAILED REGIONAL ANALYSIS (CONTINUED)\n\n" + base

    return result


def generate_aml_text():
    """Generate ~40 pages of AML policy content."""
    sections = []
    sections.append(f"""{COMPANY}
GROUP AML/CFT POLICY AND PROCEDURES MANUAL
Version 12.4 | Approved by Board: September 2024
Classification: CONFIDENTIAL

1. POLICY STATEMENT
{COMPANY} maintains a zero-tolerance approach to money laundering,
terrorist financing, and financial crime. This policy is binding on all employees,
contractors, and agents globally.

2. GOVERNANCE
Group MLRO: Robert Hughes (CAMS, ICA Advanced Certificate, 20 years experience)
Deputy MLRO: Dr. Amara Williams (CAMS, solicitor)
Financial Crime team: 24 FTE including 6 qualified investigators
Board AML Oversight: Financial Crime Committee (meets monthly)
Independent AML audit: Conducted annually by Deloitte

3. CUSTOMER DUE DILIGENCE
Standard CDD: Required for all customers at onboarding
  Electronic identity verification (Onfido integration)
  Real-time document verification with liveness checks
  Automated sanctions screening (Dow Jones, Refinitiv World-Check) continuous monitoring
  PEP screening at onboarding, on trigger events, and quarterly refresh
  Adverse media screening via Factiva integration
  Corporate structure verification to UBO level

Enhanced Due Diligence (EDD) triggered for:
  High-risk countries (per FATF grey/black list, plus internal list)
  PEPs, their family members, and close associates
  Transactions over $5,000 single or $15,000 cumulative in 30 days
  Complex corporate structures with 3+ layers
  Any cryptocurrency-related activity
  Correspondent banking relationships

4. TRANSACTION MONITORING
System: NICE Actimize (enterprise license) with rule-based, ML scoring, and network analytics
Model validation: Independently validated by KPMG annually
Alert volumes (Q3 2024): 2,847 alerts generated, 312 escalated, 89 SARs filed
12-month total: 312 SARs filed with relevant FIUs within required timeframes
False positive optimization: reduced false positives by 35% since 2023

5. RECORD KEEPING
All records retained for minimum 10 years.
Encrypted, immutable format in SOC 2 certified data centres.
Full audit trail maintained for all compliance decisions.

6. TRAINING
Mandatory AML training for all staff at onboarding and annually.
Role-specific advanced training quarterly.
Training completion: 100% in 2024. Average assessment score: 92%.

7. SANCTIONS COMPLIANCE
Real-time sanctions screening on all payment instructions (inbound and outbound).
Dual-system screening: Dow Jones and Refinitiv for redundancy.
OFAC, EU, UN, and HMT lists updated within 24 hours of publication.
No sanctions breaches in company history.
""")

    jurisdictions = [
        "United Kingdom: Money Laundering Regulations 2017, Proceeds of Crime Act 2002, FCA SYSC 6.3",
        "European Union: AMLD6, EU Regulation 2023/1113 (Travel Rule), EU Sanctions Regulations",
        "United States: Bank Secrecy Act, USA PATRIOT Act, FinCEN regulations, OFAC compliance",
        "Singapore: CDSA, MAS Notice 626",
        "Hong Kong: AMLO, HKMA guidelines",
        "UAE: Federal Decree-Law No. 20 of 2018, CBUAE Guidance",
        "Germany: Geldwaeschegesetz (GwG), BaFin interpretive guidance",
        "France: Code monetaire et financier, ACPR guidelines, TRACFIN procedures",
        "Ireland: Criminal Justice Act 2010 (as amended)",
        "Switzerland: AMLA, FINMA circulars",
    ]

    sections.append("\nLEGAL AND REGULATORY FRAMEWORK\n")
    for j in jurisdictions:
        sections.append(f"  {j}\n  Last supervisory review: 2024. Findings: No material findings.\n")

    risk_factors = [
        "Country/geographic risk", "Customer risk", "Product/service risk",
        "Delivery channel risk", "Transaction risk", "Industry/sector risk",
        "Beneficial ownership complexity", "PEP association", "Adverse media",
        "Source of wealth clarity", "Purpose of relationship", "Expected transaction patterns"
    ]

    sections.append("\nRISK ASSESSMENT METHODOLOGY\n")
    for i, factor in enumerate(risk_factors, 1):
        sections.append(f"""
{i}. {factor}
  Scoring: 1 (Low) to 5 (Critical)
  Assessment frequency: Continuous for top 3, trigger-based for others
  Escalation threshold: Score >= 4 triggers EDD
  Override authority: MLRO (score >= 4), Board Committee (score = 5)

  Detailed scoring criteria:
    Score 1: No indicators of elevated risk. Standard controls sufficient.
    Score 2: Minor indicators present but mitigated by existing controls.
    Score 3: Moderate risk requiring enhanced monitoring.
    Score 4: High risk requiring senior management approval.
    Score 5: Critical risk - relationship should be declined or exited.
""")

    rule_categories = [
        "Structuring Detection", "Velocity Alerts", "Geographic Risk",
        "Behavioral Analytics", "Network Analysis", "Trade Finance Specific",
    ]

    sections.append("\nTRANSACTION MONITORING RULES\n")
    for cat in rule_categories:
        for r in range(1, 8):
            sections.append(f"  Rule {cat[:3].upper()}-{r:03d}: Automated detection rule for {cat.lower()} pattern {r}\n"
                          f"    Alert priority: {'High' if r <= 3 else 'Medium'}\n"
                          f"    False positive rate: varies by client segment\n")

    countries_by_tier = {
        "Low Risk": ["UK", "Germany", "France", "Netherlands", "Sweden", "Norway", "Denmark",
                      "Finland", "Canada", "Australia", "New Zealand", "Japan", "Singapore"],
        "Medium Risk": ["Italy", "Spain", "Greece", "Poland", "Brazil", "Mexico", "India",
                        "South Korea", "Thailand", "Malaysia", "South Africa", "Turkey"],
        "High Risk": ["Nigeria", "Pakistan", "Bangladesh", "Philippines", "Vietnam",
                      "Indonesia", "Egypt", "Russia", "China", "UAE", "Saudi Arabia"],
        "Prohibited": ["North Korea", "Iran", "Syria", "Cuba", "Crimea region"],
    }

    sections.append("\nAPPENDIX A: COUNTRY RISK CLASSIFICATIONS\n")
    for tier, countries in countries_by_tier.items():
        sections.append(f"\nTier: {tier}")
        for c in countries:
            sections.append(f"  {c}: CDD level = {'Standard' if tier == 'Low Risk' else 'Enhanced'}, "
                          f"Review = {'Annual' if tier == 'Low Risk' else 'Quarterly'}")

    red_flags = [
        "Customer reluctant to provide required identification documents",
        "Discrepancies between information provided and publicly available data",
        "Unusual complexity in ownership structure with no clear business rationale",
        "Customer attempts to conduct transactions just below reporting thresholds",
        "Transactions inconsistent with customers stated business profile",
        "Rapid movement of funds through the account with no apparent purpose",
        "Transactions with counterparties in sanctioned or high-risk countries",
        "Trade finance documents contain inconsistencies or appear fabricated",
        "Customer associated with adverse media or negative news reports",
        "Customer previously rejected or exited by other financial institutions",
        "Transactions involving cryptocurrency with privacy-enhancing features",
        "Bearer shares or instruments identified in ownership structure",
    ]

    sections.append("\nAPPENDIX B: RED FLAG INDICATORS\n")
    for i, flag in enumerate(red_flags, 1):
        sections.append(f"  RF-{i:03d}: {flag}\n    Required action: Document and escalate to Compliance team within 24 hours.\n")

    base = "\n".join(sections)
    result = base
    for i in range(3):
        result += f"\n\nSUPPLEMENTARY APPENDIX {chr(65+i)}: EXTENDED PROCEDURES\n\n" + base

    return result


def generate_governance_text():
    """Generate ~30 pages of governance content."""
    sections = []
    sections.append(f"""{COMPANY}
CORPORATE GOVERNANCE FRAMEWORK AND OWNERSHIP STRUCTURE
October 2024 | Version 6.2

CORPORATE STRUCTURE
Incorporated in England and Wales. Registration: 07654321
FCA Firm Reference: 567890. LSE Main Market Listed (Ticker: GTIH)
Market capitalisation: GBP 2.4 billion

Ultimate Beneficial Owners (>3% shareholding):
  BlackRock Inc: 8.7% (passive, index fund)
  Vanguard Group: 6.2% (passive, index fund)
  Capital Group: 5.1% (active manager)
  Fidelity International: 4.8% (active manager)
  Wellington Management: 4.3% (active manager)
  Norges Bank Investment Management: 3.9% (sovereign wealth fund)
  Founder shareholders: 3.1% (locked in until 2026)
  Free float: 63.9%

All shareholders verified through annual KYC refresh by Kroll.
""")

    board = [
        ("Sir Richard Blackwell", "Independent Non-Executive Chairman",
         "Former Deputy Governor of the Bank of England. Previously Group CEO of Barclays International. KBE for services to financial regulation. PhD Economics, LSE."),
        ("Catherine Zhang", "Group CEO",
         "25 years in payments. Previously COO at Mastercard Europe, VP at JPMorgan Chase. MBA Wharton. Named Top 50 Women in FinTech by FT."),
        ("David Okafor", "Group CFO",
         "Chartered Accountant (ICAEW). Ex-PwC Partner, ex-CFO Worldpay Group. 22 years financial services. CFA charterholder."),
        ("Dr. Maria Santos", "Group CRO",
         "PhD Quantitative Risk Management, Imperial College. FRM, PRM certified. 18 years enterprise risk management. Ex-Deutsche Bank."),
        ("Dame Eleanor Vance", "Senior Independent Director",
         "Former Director of NCSC. DBE for services to cybersecurity. Ex-CISO HSBC Holdings."),
        ("Professor Ahmed Al-Rashid", "Independent NED",
         "Professor of FinTech, Oxford University. Ex-non-executive Dubai Financial Services Authority."),
        ("Sarah McKinnon", "Independent NED",
         "Former CEO Irish Payment Services Organisation. Ex-Central Bank of Ireland. 30 years payments regulation."),
        ("James Chen", "Independent NED",
         "Former MD Goldman Sachs, Head of APAC Technology. Venture partner Sequoia Capital. BSc Stanford."),
        ("Dr. Hans Weber", "Independent NED",
         "Former President of BaFin. Professor Banking Law, University of Frankfurt. ESRB Scientific Advisory Committee."),
    ]

    sections.append(f"\nBOARD COMPOSITION\nBoard size: {len(board)} directors\nIndependent: 6 of 9 (67%)\nFemale: 4 of 9 (44%)\n")
    for name, role, bio in board:
        sections.append(f"\n{name} - {role}\n{bio}\nFit-and-proper: Assessed 2024 by Kroll. No adverse findings.\n")

    committees = ["Audit Committee", "Risk Committee", "Remuneration Committee", "Nomination Committee", "Financial Crime Committee"]
    for c in committees:
        sections.append(f"\n{c}\nChaired by Independent NED. Meets {'monthly' if 'Risk' in c or 'Crime' in c else 'quarterly'}.\nAttendance rate 2024: 98%+.\nAll material decisions documented and minuted.\n")

    sections.append("""
REGULATORY HISTORY (COMPLETE)

2024: FCA periodic review - strong compliance culture. BaFin review - satisfactory. MAS inspection - no findings.
2023: FCA S166 review - effective monitoring controls. CBI AML inspection - no material findings.
2022: FCA supervisory visit - satisfactory. ISO 27001 re-certification - zero non-conformities.
2021: No supervisory reviews or enforcement actions.
2020: FCA COVID-19 review - strong BCP activation. BaFin initial authorization granted.
2019: FCA periodic review - satisfactory.
2018: LSE listing - all approvals obtained. FCA variation of permission approved.
2008-2017: No enforcement actions, fines, censures, or licence revocations. All reviews satisfactory.

TOTAL ENFORCEMENT ACTIONS IN COMPANY HISTORY: ZERO
TOTAL FINES: ZERO
TOTAL LICENCE REVOCATIONS: ZERO

OUTSOURCING
Critical outsourced functions:
  IBM Cloud - infrastructure (contract reviewed by General Counsel)
  Mastercard Payment Gateway Services - payment processing
  Dow Jones and Refinitiv - AML screening (dual provider)
  Ernst and Young LLP - external audit
All material outsourcing approved by Board Risk Committee.
Exit plans documented for all critical vendors.
Business Continuity tested annually (last: October 2024, successful).
""")

    base = "\n".join(sections)
    result = base
    for i in range(6):
        result += f"\n\nDETAILED APPENDIX {chr(65+i)}: SUPPLEMENTARY GOVERNANCE DATA\n\n" + base

    return result


def text_to_pdf(text, filepath):
    """Convert text to a multi-page PDF."""
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
    from reportlab.lib.units import mm

    doc = SimpleDocTemplate(filepath, pagesize=A4,
                            leftMargin=20*mm, rightMargin=20*mm,
                            topMargin=20*mm, bottomMargin=20*mm)
    styles = getSampleStyleSheet()
    heading = ParagraphStyle('Heading', parent=styles['Heading2'], fontSize=12, spaceAfter=8, spaceBefore=12)
    body = ParagraphStyle('Body', parent=styles['Normal'], fontSize=9, leading=12, spaceAfter=4)

    elements = []
    for line in text.split('\n'):
        line = line.strip()
        if not line:
            elements.append(Spacer(1, 4))
            continue
        # Escape XML special characters
        safe = line.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
        if line.isupper() and len(line) > 5:
            elements.append(Paragraph(safe, heading))
        else:
            elements.append(Paragraph(safe, body))

    doc.build(elements)


def create_submission_json(filepath):
    submission = {
        "submission_id": "ORION-2024-02001",
        "applicant_name": COMPANY,
        "applicant_legal_entity_type": "Public Limited Company",
        "jurisdiction": "RegZone Alpha",
        "declared_activities": [
            "cross_border_payment_processing",
            "trade_finance_facilitation",
            "digital_asset_custody",
            "multi_currency_treasury_management"
        ],
        "estimated_annual_revenue_usd": 180000000,
        "num_employees": 1200,
        "existing_licenses": [
            "UK FCA Authorized Payment Institution (since 2008)",
            "BaFin Payment Institution (since 2020)",
            "MAS Major Payment Institution (since 2019)",
            "LSE Main Market Listed (since 2018)",
            "ISO 27001 Certified (since 2015)",
            "SOC 2 Type II (since 2017)",
            "PCI DSS Level 1 (since 2016)"
        ],
        "principal_officers": [
            {"name": "Catherine Zhang", "role": "CEO", "nationality": "British-Chinese", "years_in_fintech": 25},
            {"name": "David Okafor", "role": "CFO", "nationality": "British-Nigerian", "years_in_fintech": 22, "certifications": ["ACA", "CFA"]},
            {"name": "Dr. Maria Santos", "role": "CRO", "nationality": "Portuguese", "years_in_fintech": 18, "certifications": ["FRM", "PRM"]},
            {"name": "Robert Hughes", "role": "MLRO", "nationality": "British", "years_in_fintech": 20, "certifications": ["CAMS", "ICA Advanced Certificate"]}
        ],
        "documents": [
            {
                "doc_id": "DOC-001",
                "filename": "globaltrade_business_plan.pdf",
                "storage_path": "test_longdoc/globaltrade_business_plan.pdf",
                "doc_type": "pdf",
                "description": "Comprehensive business plan and financial projections (40+ pages PDF)"
            },
            {
                "doc_id": "DOC-002",
                "filename": "globaltrade_aml_policy.pdf",
                "storage_path": "test_longdoc/globaltrade_aml_policy.pdf",
                "doc_type": "pdf",
                "description": "Group AML/CFT Policy and Procedures Manual (40+ pages PDF)"
            },
            {
                "doc_id": "DOC-003",
                "filename": "globaltrade_governance.pdf",
                "storage_path": "test_longdoc/globaltrade_governance.pdf",
                "doc_type": "pdf",
                "description": "Corporate governance framework (30+ pages PDF)"
            }
        ],
        "submitted_at": "2024-12-01T09:00:00Z",
        "additional_metadata": {
            "submission_channel": "ORION_PORTAL",
            "application_type": "NEW_AUTHORIZATION",
            "application_fee_paid": True,
            "preferred_review_timeline": "standard"
        }
    }
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(submission, f, indent=2)


if __name__ == "__main__":
    print("Generating long PDF test documents...\n")

    bp_text = generate_business_plan_text()
    print(f"  Business plan text: {len(bp_text):,} chars")
    bp_pdf = os.path.join(OUT_DIR, "globaltrade_business_plan.pdf")
    text_to_pdf(bp_text, bp_pdf)
    print(f"  Created PDF: {bp_pdf} ({os.path.getsize(bp_pdf):,} bytes)")

    aml_text = generate_aml_text()
    print(f"  AML policy text: {len(aml_text):,} chars")
    aml_pdf = os.path.join(OUT_DIR, "globaltrade_aml_policy.pdf")
    text_to_pdf(aml_text, aml_pdf)
    print(f"  Created PDF: {aml_pdf} ({os.path.getsize(aml_pdf):,} bytes)")

    gov_text = generate_governance_text()
    print(f"  Governance text: {len(gov_text):,} chars")
    gov_pdf = os.path.join(OUT_DIR, "globaltrade_governance.pdf")
    text_to_pdf(gov_text, gov_pdf)
    print(f"  Created PDF: {gov_pdf} ({os.path.getsize(gov_pdf):,} bytes)")

    total_chars = len(bp_text) + len(aml_text) + len(gov_text)
    print(f"\n  TOTAL text content: {total_chars:,} chars (~{total_chars // 3000} pages)")

    create_submission_json(os.path.join(OUT_DIR, "submission.json"))
    print(f"  submission.json created (references PDF files)")
    print(f"\nRun: python main.py run --submission data/test_longdoc/submission.json")
