
from pathlib import Path
import sqlite3
import re

from pypdf import PdfReader


PROJECT_DIR = Path(__file__).resolve().parents[1]

DB_PATH = PROJECT_DIR / "database" / "hr_database.db"
REVIEWS_DIR = PROJECT_DIR / "data" / "restricted_reviews"

IDENTITY_PATTERN = re.compile(
    r"employee\s*id|employee\s*name|employee\s*number|"
    r"reviewee|staff\s*id|subject|"
    r"\bEMP[-_ ]?\d+\b",
    re.IGNORECASE
)


def main():

    # Show a sample of employees from SQLite
    with sqlite3.connect(DB_PATH) as conn:
        employees = conn.execute("""
            SELECT employee_id, full_name
            FROM Employees
            ORDER BY employee_id
            LIMIT 8
        """).fetchall()

    print("\n=== Employee Database Sample ===")

    for employee_id, full_name in employees:
        print(f"{employee_id} | {full_name}")

    # Inspect employee identity inside review PDFs
    print("\n=== Review PDF Identity Inspection ===")

    pdf_files = sorted(REVIEWS_DIR.glob("review_*.pdf"))

    for pdf_path in pdf_files:

        print(f"\nFile: {pdf_path.name}")

        try:
            reader = PdfReader(str(pdf_path))

            if not reader.pages:
                print("No pages found.")
                continue

            first_page = reader.pages[0].extract_text() or ""

            lines = [
                line.strip()
                for line in first_page.splitlines()
                if line.strip()
            ]

            # Find identity-related lines
            matching_indices = [
                index
                for index, line in enumerate(lines)
                if IDENTITY_PATTERN.search(line)
            ]

            if matching_indices:

                for index in matching_indices[:3]:

                    print("Identity section:")

                    # Show matching line and next 3 lines
                    nearby_lines = lines[index:index + 4]

                    for nearby_line in nearby_lines:
                        print("-", nearby_line[:200])

            else:

                print("No explicit employee ID/name field found.")
                print("First page preview:")

                for line in lines[:10]:
                    print("-", line[:200])

        except Exception as error:

            print(f"Could not inspect PDF: {error}")


if __name__ == "__main__":
    main()
