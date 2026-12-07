
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "sample_data" / "company.db"


def create_database():
    """Create the company database and insert sample data."""

    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    # Create departments table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS departments (
            department_id INTEGER PRIMARY KEY,
            department_name TEXT NOT NULL,
            location TEXT
        )
    """)

    # Create employees table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS employees (
            employee_id INTEGER PRIMARY KEY,
            employee_name TEXT NOT NULL,
            email TEXT,
            salary REAL,
            department_id INTEGER,
            joining_date TEXT,
            FOREIGN KEY (department_id)
                REFERENCES departments(department_id)
        )
    """)

    # Create projects table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS projects (
            project_id INTEGER PRIMARY KEY,
            project_name TEXT NOT NULL,
            employee_id INTEGER,
            status TEXT,
            budget REAL,
            FOREIGN KEY (employee_id)
                REFERENCES employees(employee_id)
        )
    """)

    # Insert sample departments
    cursor.executemany("""
        INSERT OR IGNORE INTO departments
        (department_id, department_name, location)
        VALUES (?, ?, ?)
    """, [
        (1, "Engineering", "Bangalore"),
        (2, "Human Resources", "Chennai"),
        (3, "Finance", "Mumbai"),
        (4, "Marketing", "Delhi")
    ])

    # Insert sample employees
    cursor.executemany("""
        INSERT OR IGNORE INTO employees
        (employee_id, employee_name, email, salary,
         department_id, joining_date)
        VALUES (?, ?, ?, ?, ?, ?)
    """, [
        (101, "Rahul Sharma", "rahul@company.com", 85000, 1, "2021-03-15"),
        (102, "Priya Kumar", "priya@company.com", 95000, 1, "2020-07-10"),
        (103, "Amit Verma", "amit@company.com", 65000, 2, "2022-01-20"),
        (104, "Sneha Reddy", "sneha@company.com", 75000, 3, "2021-11-05"),
        (105, "Arjun Mehta", "arjun@company.com", 90000, 1, "2019-06-12"),
        (106, "Neha Singh", "neha@company.com", 55000, 4, "2023-02-18"),
        (107, "Vikram Rao", "vikram@company.com", 70000, 2, "2022-09-01"),
        (108, "Ananya Das", "ananya@company.com", 105000, 3, "2018-04-25")
    ])

    # Insert sample projects
    cursor.executemany("""
        INSERT OR IGNORE INTO projects
        (project_id, project_name, employee_id, status, budget)
        VALUES (?, ?, ?, ?, ?)
    """, [
        (201, "AI Chatbot", 101, "In Progress", 500000),
        (202, "Employee Portal", 102, "Completed", 300000),
        (203, "Recruitment Automation", 103, "In Progress", 200000),
        (204, "Financial Dashboard", 104, "Completed", 400000),
        (205, "Cloud Migration", 105, "In Progress", 800000),
        (206, "Marketing Analytics", 106, "Planning", 150000),
        (207, "HR Analytics", 107, "Completed", 250000)
    ])

    connection.commit()
    connection.close()

    print(f"Database created successfully: {DB_PATH}")


if __name__ == "__main__":
    create_database()
