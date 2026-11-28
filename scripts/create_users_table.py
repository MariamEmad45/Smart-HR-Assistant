
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "database" / "hr_database.db"

def create_users_table():
    conn = sqlite3.connect(DB_PATH)

    try:
        cursor = conn.cursor()

        cursor.execute("PRAGMA foreign_keys = ON;")

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS Users (
                user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                employee_id TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'employee',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (employee_id)
                REFERENCES Employees(employee_id)
                ON DELETE CASCADE
            );
        """)

        conn.commit()

        print("Users table created successfully!")

        cursor.execute("PRAGMA table_info(Users);")
        columns = cursor.fetchall()

        print("\nUsers Table Columns:")
        for column in columns:
            print(f"- {column[1]} ({column[2]})")

    except sqlite3.Error as error:
        conn.rollback()
        print("Database Error:", error)

    finally:
        conn.close()


if __name__ == "__main__":
    create_users_table()
