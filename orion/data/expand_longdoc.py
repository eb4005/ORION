"""Expand test_longdoc files to ~100 pages each to test truncation."""
import os

DIR = os.path.join(os.path.dirname(__file__), "test_longdoc")

for fname in ["globaltrade_business_plan.txt", "globaltrade_aml_policy.txt", "globaltrade_governance.txt"]:
    path = os.path.join(DIR, fname)
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()

    target = 100_000  # ~33 pages per doc, ~100 pages total
    repeated = content
    section = 2
    while len(repeated) < target:
        separator = "\n\n" + "=" * 80 + f"\nCONTINUED - DETAILED APPENDIX SECTION {section}\n" + "=" * 80 + "\n\n"
        repeated += separator + content
        section += 1

    with open(path, "w", encoding="utf-8") as f:
        f.write(repeated)
    print(f"  {fname}: {len(repeated):,} chars (~{len(repeated) // 3000} pages)")

total = sum(
    os.path.getsize(os.path.join(DIR, f))
    for f in os.listdir(DIR) if f.endswith(".txt")
)
print(f"\n  TOTAL: {total:,} chars (~{total // 3000} pages)")
