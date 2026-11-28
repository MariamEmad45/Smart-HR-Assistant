
from pathlib import Path
import sqlite3
import re

PROJECT_DIR = Path(__file__).resolve().parents[1]

DB_PATH = PROJECT_DIR / "database" / "hr_database.db"
REVIEWS_DIR = PROJECT_DIR / "data" / "restricted_reviews"


def normalize(text):
    return re.sub(
        r"[^a-z0-9]+",
        " ",
        text.casefold()
    ).strip()


with sqlite3.connect(DB_PATH) as conn:

    employees = conn.execute("""
        SELECT employee_id, full_name
        FROM Employees
    """).fetchall()


print(f"Total employees in database: {len(employees)}")

print("\n=== Review File Matching Candidates ===")

for pdf_path in sorted(REVIEWS_DIR.glob("review_*.pdf")):

    review_name = pdf_path.stem.removeprefix("review_")
    review_tokens = set(normalize(review_name).split())

    candidates = []

    for employee_id, full_name in employees:

        employee_tokens = set(normalize(full_name).split())

        if review_tokens.issubset(employee_tokens):
            candidates.append((employee_id, full_name))

    print(f"\n{pdf_path.name}")

    if candidates:
        for employee_id, full_name in candidates:
            print(f"  Candidate: {employee_id} | {full_name}")
    else:
        print("  No matching employee found.")
