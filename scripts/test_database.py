
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATABASE_PATH = BASE_DIR / "database" / "hr_database.db"

connection = sqlite3.connect(DATABASE_PATH)
connection.execute("PRAGMA foreign_keys = ON")

cursor = connection.cursor()

# Test 1: Count employees
cursor.execute("SELECT COUNT(*) FROM Employees")
count = cursor.fetchone()[0]

print("Total Employees:", count)
assert count == 2000

# Test 2: Display first 5 employees
cursor.execute("""
    SELECT employee_id, full_name, department, job_title
    FROM Employees
    LIMIT 5
""")

print("\nFirst 5 employees:")

for employee in cursor.fetchall():
    print(employee)

# Test 3: Check unique employee IDs
cursor.execute("""
    SELECT COUNT(DISTINCT employee_id)
    FROM Employees
""")

unique_ids = cursor.fetchone()[0]

assert unique_ids == 2000

# Test 4: Check employees without managers
cursor.execute("""
    SELECT employee_id, full_name
    FROM Employees
    WHERE manager_id IS NULL
""")

print("\nEmployees without managers:")
print(cursor.fetchall())

# Test 5: Check foreign key violations
cursor.execute("PRAGMA foreign_key_check")
violations = cursor.fetchall()

assert len(violations) == 0

print("\nALL DATABASE TESTS PASSED!")

# Test 6: Employees with their managers
cursor.execute("""
    SELECT
        employee.full_name AS employee_name,
        manager.full_name AS manager_name
    FROM Employees AS employee
    LEFT JOIN Employees AS manager
        ON employee.manager_id = manager.employee_id
    LIMIT 10
""")

print("\nEmployees and their managers:")

for row in cursor.fetchall():
    print(row)

# Test 7: Work arrangements

cursor.execute("""
    SELECT COUNT(*)
    FROM Work_Arrangements
""")

arrangement_count = cursor.fetchone()[0]

print("\nTotal Work Arrangements:", arrangement_count)

assert arrangement_count == 2000

cursor.execute("""
    SELECT COUNT(*)
    FROM Work_Arrangements
    WHERE
        (work_mode = 'On-site'
            AND office_days_per_week = 5
            AND remote_days_per_week = 0)
        OR
        (work_mode = 'Remote'
            AND office_days_per_week = 0
            AND remote_days_per_week = 5)
        OR
        (work_mode = 'Hybrid'
            AND office_days_per_week = 3
            AND remote_days_per_week = 2)
""")

valid_arrangements = cursor.fetchone()[0]

assert valid_arrangements == 2000

print("PASS: All work arrangements are valid!")

# Test 8: Leave Balances

cursor.execute("""
    SELECT COUNT(*)
    FROM Leave_Balances
""")

balance_count = cursor.fetchone()[0]

print("\nTotal Leave Balances:", balance_count)

assert balance_count == 6000

# Check balance calculations
cursor.execute("""
    SELECT COUNT(*)
    FROM Leave_Balances
    WHERE total_days != used_days + remaining_days
""")

invalid_balances = cursor.fetchone()[0]

assert invalid_balances == 0

# Check duplicate employee/year/leave type combinations
cursor.execute("""
    SELECT employee_id, leave_type_id, year, COUNT(*)
    FROM Leave_Balances
    GROUP BY employee_id, leave_type_id, year
    HAVING COUNT(*) > 1
""")

duplicates = cursor.fetchall()

assert len(duplicates) == 0

print("PASS: All leave balances are valid!")

connection.close()