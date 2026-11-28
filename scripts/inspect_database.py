import sqlite3

DB_PATH = "database/hr_database.db"

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# عرض الجداول الموجودة
cursor.execute("""
    SELECT name
    FROM sqlite_master
    WHERE type = 'table';
""")

tables = cursor.fetchall()

print("Database Tables:")
for table in tables:
    print("-", table[0])

# عرض أعمدة Employees
print("\nEmployees Table Columns:")

cursor.execute("PRAGMA table_info(Employees);")

columns = cursor.fetchall()

for column in columns:
    print(column[1], "-", column[2])

# عدد الموظفين
cursor.execute("SELECT COUNT(*) FROM Employees;")
print("\nTotal Employees:", cursor.fetchone()[0])

conn.close()