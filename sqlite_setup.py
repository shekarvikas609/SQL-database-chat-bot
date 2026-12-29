"""
Database initialization script for the AI-Powered SQL Database Chat Assistant.

Creates the local SQLite database (`student.db`) with the STUDENT table schema
defined in the project specification:
    - NAME    VARCHAR(25)
    - CLASS   VARCHAR(25)
    - SECTION VARCHAR(25)
    - MARKS   INT
"""

import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "student.db"

SAMPLE_STUDENTS = [
    ("Aarav Sharma", "Data Science", "A", 94),
    ("Priya Nair", "Data Science", "A", 91),
    ("Rohan Verma", "Data Science", "B", 82),
    ("Sneha Patel", "Data Science", "B", 76),
    ("Vikram Rao", "Data Science", "A", 88),
    ("Ananya Iyer", "DEVOPS", "A", 95),
    ("Kabir Mehta", "DEVOPS", "B", 68),
    ("Divya Krishnan", "DEVOPS", "A", 84),
    ("Arjun Reddy", "Machine Learning", "A", 92),
    ("Meera Joshi", "Machine Learning", "B", 79),
    ("Siddharth Das", "Machine Learning", "A", 97),
    ("Neha Gupta", "Web Development", "A", 86),
    ("Karan Malhotra", "Web Development", "B", 73),
    ("Pooja Desai", "Web Development", "A", 90),
    ("Rahul Singh", "Cyber Security", "A", 89),
]


def init_database(db_path: Path = DB_PATH, reset: bool = False) -> None:
    """Create the STUDENT table and populate sample records."""
    conn = sqlite3.connect(db_path)
    try:
        cursor = conn.cursor()

        if reset:
            cursor.execute("DROP TABLE IF EXISTS STUDENT")

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS STUDENT (
                NAME    VARCHAR(25) NOT NULL,
                CLASS   VARCHAR(25) NOT NULL,
                SECTION VARCHAR(25) NOT NULL,
                MARKS   INT NOT NULL
            )
            """
        )

        cursor.execute("SELECT COUNT(*) FROM STUDENT")
        count = cursor.fetchone()[0]

        if count == 0:
            cursor.executemany(
                "INSERT INTO STUDENT (NAME, CLASS, SECTION, MARKS) VALUES (?, ?, ?, ?)",
                SAMPLE_STUDENTS,
            )
            conn.commit()
            print(f"Inserted {len(SAMPLE_STUDENTS)} records into STUDENT table in '{db_path.name}'.")
        else:
            print(f"Database '{db_path.name}' already contains {count} records. Use reset=True to re-seed.")

        print("\nCurrent records:")
        for row in cursor.execute("SELECT NAME, CLASS, SECTION, MARKS FROM STUDENT"):
            print(f"  {row}")
    finally:
        conn.close()


if __name__ == "__main__":
    init_database(reset=True)
