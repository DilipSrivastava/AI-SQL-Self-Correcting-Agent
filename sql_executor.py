
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "sample_data" / "company.db"


def execute_sql(sql_query):

    # Basic safety validation
    cleaned_query = sql_query.strip().rstrip(";").strip()

    if not cleaned_query:
        return {
            "success": False,
            "error": "SQL query cannot be empty.",
            "data": None,
            "columns": None
        }

    # Allow SELECT queries and WITH queries (CTEs)
    normalized_query = cleaned_query.upper()

    if not (
        normalized_query.startswith("SELECT")
        or normalized_query.startswith("WITH")
    ):
        return {
            "success": False,
            "error": "Only SELECT queries are allowed.",
            "data": None,
            "columns": None
        }

    connection = None

    try:
        connection = sqlite3.connect(DB_PATH)

        # Enforce read-only execution
        connection.execute("PRAGMA query_only = ON")

        cursor = connection.cursor()
        cursor.execute(cleaned_query)

        columns = [
            description[0]
            for description in cursor.description
        ]

        rows = cursor.fetchall()

        return {
            "success": True,
            "data": rows,
            "columns": columns,
            "error": None
        }

    except sqlite3.Error as error:

        return {
            "success": False,
            "error": str(error),
            "data": None,
            "columns": None
        }

    finally:
        if connection:
            connection.close()
