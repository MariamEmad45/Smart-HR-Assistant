
from pathlib import Path
import sqlite3
import re

from pypdf import PdfReader


# Project paths
PROJECT_DIR = Path(__file__).resolve().parents[1]

DB_PATH = PROJECT_DIR / "database" / "hr_database.db"
REVIEWS_DIR = PROJECT_DIR / "data" / "restricted_reviews"


def normalize(value):
    """Normalize names for matching."""
    return re.sub(r"[^a-z0-9]+", " ", value.casefold()).strip()


def main():

    if not DB_PATH.exists():
        raise FileNotFoundError(f"Database not found: {DB_PATH}")

    if not REVIEWS_DIR.exists():
        raise FileNotFoundError(
            f"Reviews folder not found: {REVIEWS_DIR}"
        )

    # Read employee records
    with sqlite3.connect(DB_PATH) as conn:

        employees = conn.execute("""
            SELECT employee_id, full_name
            FROM Employees
        """).fetchall()

    # Support duplicate names without silently choosing one
    employee_lookup = {}

    for employee_id, full_name in employees:

        normalized_name = normalize(full_name)

        employee_lookup.setdefault(
            normalized_name, []
        ).append((employee_id, full_name))

    pdf_files = sorted(REVIEWS_DIR.glob("review_*.pdf"))

    print("\n=== Employee Review Mapping ===")
    print(f"PDF files found: {len(pdf_files)}")

    matched = 0
    unmatched = 0

    for pdf_path in pdf_files:

        filename_name = pdf_path.stem.removeprefix("review_")
        normalized_filename = normalize(filename_name)

        candidates = employee_lookup.get(
            normalized_filename, []
        )

        if len(candidates) != 1:

            print(f"\n[NEEDS REVIEW] {pdf_path.name}")
            print("Reason: No unique employee match in SQLite.")

            unmatched += 1
            continue

        employee_id, full_name = candidates[0]

        try:
            reader = PdfReader(str(pdf_path))

            if not reader.pages:
                raise ValueError("PDF has no pages.")

            first_page_text = (
                reader.pages[0].extract_text() or ""
            )

            page_tokens = set(
                normalize(first_page_text).split()
            )

            filename_tokens = (
                normalized_filename.split()
            )

            identity_verified = all(
                token in page_tokens
                for token in filename_tokens
            )

            if not identity_verified:

                print(f"\n[NEEDS REVIEW] {pdf_path.name}")
                print(f"Candidate: {full_name} ({employee_id})")
                print("Reason: Name not verified on first PDF page.")

                unmatched += 1
                continue

            print(
                f"\n[MATCH] {pdf_path.name} "
                f"-> {employee_id} -> {full_name}"
            )

            matched += 1

        except Exception as error:

            print(f"\n[ERROR] {pdf_path.name}: {error}")
            unmatched += 1

    print("\n========== SUMMARY ==========")
    print(f"Verified matches: {matched}")
    print(f"Needs review: {unmatched}")
    print("=============================")


if __name__ == "__main__":
    main()
