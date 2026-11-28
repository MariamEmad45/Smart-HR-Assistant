
from multiprocessing import connection
import sqlite3
import csv
import random
from pathlib import Path
from datetime import date

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "hr_database.db"
CSV_PATH = BASE_DIR / "data" / "employees.csv"


def populate_employees(connection):
    """Import employees from CSV into SQLite."""

    cursor = connection.cursor()

    with open(CSV_PATH, "r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        print("CSV columns:", reader.fieldnames)

        employees = []

        for row in reader:
            manager_id = row["manager_id"]

            if manager_id == "NO_MANAGER" or not manager_id:
                manager_id = None

            employees.append((
                row["employee_id"],
                row["full_name"],
                row["email"],
                row["gender"],
                row["date_of_birth"],
                row["marital_status"],
                row["department"],
                row["job_title"],
                row["hire_date"],
                row["employment_status"],
                manager_id,
                row["country"],
                row["office_location"]
            ))

    cursor.executemany("""
        INSERT OR IGNORE INTO Employees (
            employee_id, full_name, email, gender,
            date_of_birth, marital_status, department,
            job_title, hire_date, employment_status,
            manager_id, country, office_location
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, employees)

    print(f"Employees processed: {len(employees)}")

def populate_work_arrangements(connection):
    """Create work arrangements for employees."""

    cursor = connection.cursor()

    cursor.execute("""
        SELECT employee_id
        FROM Employees
    """)

    employee_ids = [row[0] for row in cursor.fetchall()]

    random.seed(42)

    arrangements = []

    for employee_id in employee_ids:

        work_mode = random.choices(
            ["On-site", "Remote", "Hybrid"],
            weights=[40, 25, 35],
            k=1
        )[0]

        if work_mode == "On-site":
            office_days, remote_days = 5, 0

        elif work_mode == "Remote":
            office_days, remote_days = 0, 5

        else:
            office_days, remote_days = 3, 2

        arrangements.append((
            employee_id,
            work_mode,
            office_days,
            remote_days,
            date.today().isoformat()
        ))

    cursor.executemany("""
        INSERT OR IGNORE INTO Work_Arrangements (
            employee_id,
            work_mode,
            office_days_per_week,
            remote_days_per_week,
            effective_from
        )
        VALUES (?, ?, ?, ?, ?)
    """, arrangements)

    print(f"Work arrangements processed: {len(arrangements)}")

def populate_leave_types(connection):
    """Insert available leave types."""

    cursor = connection.cursor()

    leave_types = [
        (
            "Annual Leave", 21, 1,
            "Available according to company policy",
            1, "Paid annual leave"
        ),
        (
            "Sick Leave", 10, 1,
            "Subject to company policy and required documentation",
            1, "Paid sick leave"
        ),
        (
            "Emergency Leave", 5, 1,
            "Subject to manager approval",
            1, "Paid emergency leave"
        ),
        (
            "Maternity Leave", None, 1,
            "Subject to eligibility rules in company policy",
            1, "Maternity leave"
        ),
        (
            "Paternity Leave", None, 1,
            "Subject to eligibility rules in company policy",
            1, "Paternity leave"
        ),
        (
            "Unpaid Leave", None, 0,
            "Subject to company policy",
            1, "Unpaid leave"
        )
    ]

    cursor.executemany("""
        INSERT OR IGNORE INTO Leave_Types (
            leave_name,
            annual_allowance_days,
            is_paid,
            eligibility_rule,
            requires_approval,
            description
        )
        VALUES (?, ?, ?, ?, ?, ?)
    """, leave_types)

    print(f"Leave types processed: {len(leave_types)}")


def populate_leave_balances(connection):
    """Create annual leave balances for employees."""

    cursor = connection.cursor()

    current_year = date.today().year

    # Get employees
    cursor.execute("SELECT employee_id FROM Employees")
    employee_ids = [row[0] for row in cursor.fetchall()]

    # Get leave types with fixed annual allowance
    cursor.execute("""
        SELECT leave_type_id, annual_allowance_days
        FROM Leave_Types
        WHERE annual_allowance_days IS NOT NULL
    """)

    leave_types = cursor.fetchall()

    balances = []

    for employee_id in employee_ids:
        for leave_type_id, allowance in leave_types:

            balances.append((
                employee_id,
                leave_type_id,
                allowance,
                0,
                allowance,
                current_year
            ))

    cursor.executemany("""
        INSERT OR IGNORE INTO Leave_Balances (
            employee_id,
            leave_type_id,
            total_days,
            used_days,
            remaining_days,
            year
        )
        VALUES (?, ?, ?, ?, ?, ?)
    """, balances)

    print(f"Leave balances processed: {len(balances)}")


def populate_database():
    connection = sqlite3.connect(DB_PATH)

    try:
        connection.execute("PRAGMA foreign_keys = ON")

        populate_employees(connection)
        populate_work_arrangements(connection)
        populate_leave_types(connection)
        populate_leave_balances(connection)

        connection.commit()
        print("\nDatabase population completed successfully!")

    except Exception:
        connection.rollback()
        import traceback
        traceback.print_exc()

    finally:
        connection.close()


if __name__ == "__main__":
    populate_database()
