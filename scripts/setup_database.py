
import sqlite3
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "hr_database.db"


def setup_database():
    connection = sqlite3.connect(DB_PATH)

    try:
        connection.execute("PRAGMA foreign_keys = ON")
        cursor = connection.cursor()

        # 1. Employees
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS Employees (
                employee_id TEXT PRIMARY KEY,
                full_name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                gender TEXT NOT NULL CHECK(gender IN ('Male', 'Female')),
                date_of_birth TEXT NOT NULL,
                marital_status TEXT NOT NULL,
                department TEXT NOT NULL,
                job_title TEXT NOT NULL,
                hire_date TEXT NOT NULL,
                employment_status TEXT NOT NULL
                    CHECK(employment_status IN ('Active', 'Inactive', 'On Leave')),
                manager_id TEXT,
                country TEXT NOT NULL,
                office_location TEXT NOT NULL,
                FOREIGN KEY (manager_id)
                    REFERENCES Employees(employee_id)
            )
        """)

        # 2. Work Arrangements
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS Work_Arrangements (
                arrangement_id INTEGER PRIMARY KEY AUTOINCREMENT,
                employee_id TEXT NOT NULL UNIQUE,
                work_mode TEXT NOT NULL
                    CHECK(work_mode IN ('On-site', 'Remote', 'Hybrid')),
                office_days_per_week INTEGER NOT NULL
                    CHECK(office_days_per_week BETWEEN 0 AND 5),
                remote_days_per_week INTEGER NOT NULL
                    CHECK(remote_days_per_week BETWEEN 0 AND 5),
                effective_from TEXT NOT NULL,
                FOREIGN KEY (employee_id)
                    REFERENCES Employees(employee_id),
                CHECK(office_days_per_week + remote_days_per_week = 5),
                CHECK(
                    (work_mode = 'On-site'
                        AND office_days_per_week = 5
                        AND remote_days_per_week = 0)
                    OR
                    (work_mode = 'Remote'
                        AND office_days_per_week = 0
                        AND remote_days_per_week = 5)
                    OR
                    (work_mode = 'Hybrid'
                        AND office_days_per_week > 0
                        AND remote_days_per_week > 0)
                )
            )
        """)

        # 3. Leave Types
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS Leave_Types (
                leave_type_id INTEGER PRIMARY KEY AUTOINCREMENT,
                leave_name TEXT NOT NULL UNIQUE,
                annual_allowance_days REAL,
                is_paid INTEGER NOT NULL CHECK(is_paid IN (0, 1)),
                eligibility_rule TEXT,
                requires_approval INTEGER NOT NULL DEFAULT 1
                    CHECK(requires_approval IN (0, 1)),
                description TEXT
            )
        """)

        # 4. Leave Balances
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS Leave_Balances (
                balance_id INTEGER PRIMARY KEY AUTOINCREMENT,
                employee_id TEXT NOT NULL,
                leave_type_id INTEGER NOT NULL,
                total_days REAL NOT NULL DEFAULT 0 CHECK(total_days >= 0),
                used_days REAL NOT NULL DEFAULT 0 CHECK(used_days >= 0),
                remaining_days REAL NOT NULL DEFAULT 0
                    CHECK(remaining_days >= 0),
                year INTEGER NOT NULL,
                UNIQUE(employee_id, leave_type_id, year),
                FOREIGN KEY (employee_id)
                    REFERENCES Employees(employee_id),
                FOREIGN KEY (leave_type_id)
                    REFERENCES Leave_Types(leave_type_id),
                CHECK(used_days + remaining_days = total_days)
            )
        """)

        # 5. Leave Requests
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS Leave_Requests (
                request_id INTEGER PRIMARY KEY AUTOINCREMENT,
                employee_id TEXT NOT NULL,
                leave_type_id INTEGER NOT NULL,
                start_date TEXT NOT NULL,
                end_date TEXT NOT NULL,
                requested_days REAL NOT NULL CHECK(requested_days > 0),
                reason TEXT,
                request_status TEXT NOT NULL DEFAULT 'Pending'
                    CHECK(request_status IN (
                        'Pending', 'Approved', 'Rejected', 'Cancelled'
                    )),
                requested_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                reviewed_by TEXT,
                reviewed_at TEXT,
                reviewer_comment TEXT,
                FOREIGN KEY (employee_id)
                    REFERENCES Employees(employee_id),
                FOREIGN KEY (leave_type_id)
                    REFERENCES Leave_Types(leave_type_id),
                FOREIGN KEY (reviewed_by)
                    REFERENCES Employees(employee_id),
                CHECK(end_date >= start_date)
            )
        """)

        # Indexes for faster queries
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_leave_requests_employee
            ON Leave_Requests(employee_id)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_leave_requests_status
            ON Leave_Requests(request_status)
        """)

        connection.commit()

        print("Database setup completed successfully!")

        # Verify tables
        cursor.execute("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
              AND name NOT LIKE 'sqlite_%'
            ORDER BY name
        """)

        print("\nDatabase tables:")
        for row in cursor.fetchall():
            print("-", row[0])

        # Verify foreign keys
        violations = cursor.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()

        if violations:
            print("\nForeign key violations:", violations)
        else:
            print("\nForeign key check: PASSED")

    except sqlite3.Error as error:
        connection.rollback()
        print("Database error:", error)

    finally:
        connection.close()


if __name__ == "__main__":
    setup_database()
