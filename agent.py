
import sqlite3
from pathlib import Path

from reflection import reflect_and_correct_sql
from sql_executor import execute_sql
from sql_generator import generate_sql

DB_PATH = Path(__file__).parent / "sample_data" / "company.db"

MAX_RETRIES = 3


def get_database_schema():

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT name, sql
        FROM sqlite_master
        WHERE type = 'table'
        AND name NOT LIKE 'sqlite_%'
    """)

    tables = cursor.fetchall()
    connection.close()

    schema = ""

    for table_name, table_sql in tables:
        schema += f"\n{table_sql}\n"

    return schema


def run_agent(user_question, demo_mode=False):

    database_schema = get_database_schema()

    attempt_history = []

    # Step 1: Generate SQL using the LLM
    sql_query = generate_sql(
        user_question,
        database_schema,
        demo_mode=demo_mode
    )

    print("\nGenerated SQL:")
    print(sql_query)

    # Step 2: Check whether the request is supported
    if sql_query.strip() == "UNSUPPORTED_REQUEST":

        return {
            "success": False,
            "sql": None,
            "data": None,
            "columns": None,
            "attempts": 0,
            "error": "The requested information is not available in the database schema.",
            "attempt_history": attempt_history,
            "unsupported": True
        }

    # Step 3: Execute SQL and retry if necessary
    for attempt in range(MAX_RETRIES + 1):

        print(f"\nExecution Attempt: {attempt + 1}")

        result = execute_sql(sql_query)

        attempt_details = {
            "attempt": attempt + 1,
            "sql": sql_query,
            "success": result["success"],
            "error": result["error"]
        }

        attempt_history.append(attempt_details)

        if result["success"]:

            print("SQL execution successful!")

            # A valid query returning zero records is still successful
            if not result["data"]:
                print("No records found.")

            return {
                "success": True,
                "sql": sql_query,
                "data": result["data"],
                "columns": result["columns"],
                "attempts": attempt + 1,
                "error": None,
                "attempt_history": attempt_history,
                "unsupported": False
            }

        print("SQL execution failed!")
        print("Error:", result["error"])

        # Stop if maximum correction attempts reached
        if attempt == MAX_RETRIES:
            break

        # Step 4: Reflect and correct the failed SQL
        print("\nReflecting on the failure...")

        corrected_sql = reflect_and_correct_sql(
            failed_sql=sql_query,
            error_message=result["error"],
            database_schema=database_schema,
            user_question=user_question
        )

        attempt_details["corrected_sql"] = corrected_sql

        sql_query = corrected_sql

        print("\nCorrected SQL:")
        print(sql_query)

        # Handle unsupported request returned during reflection
        if sql_query.strip() == "UNSUPPORTED_REQUEST":

            return {
                "success": False,
                "sql": None,
                "data": None,
                "columns": None,
                "attempts": len(attempt_history),
                "error": "The requested information is not available in the database schema.",
                "attempt_history": attempt_history,
                "unsupported": True
            }

    return {
        "success": False,
        "sql": sql_query,
        "data": None,
        "columns": None,
        "attempts": len(attempt_history),
        "error": result["error"],
        "attempt_history": attempt_history,
        "unsupported": False
    }
