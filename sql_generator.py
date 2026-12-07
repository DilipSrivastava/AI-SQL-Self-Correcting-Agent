
import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY")
)


def generate_sql(user_question, database_schema, demo_mode=False):

    demo_instruction = ""

    if demo_mode:
        demo_instruction = """
        DEMONSTRATION MODE:
        For this demonstration, deliberately generate an SQL query
        using the incorrect table name 'employee_details'
        instead of the actual 'employees' table.

        This is intentional. We want the SQL execution to fail
        so that another component can demonstrate reflection
        and self-correction.

        Do not explain the mistake.
        Return only the SQL query.
        """

    prompt = f"""
    You are an expert SQL query generator.

    Your task is to convert the user's question into
    a valid SQLite SQL query.

    DATABASE SCHEMA:
    {database_schema}

    USER QUESTION:
    {user_question}

    INSTRUCTIONS:

    1. Generate only a SQLite SELECT query.

    2. Generate SQL only using tables and columns
       available in the provided database schema.

    3. Never invent table names or column names.

    4. If the requested information is not available
       in the database schema, do not generate SQL.
       Instead, return exactly:
       UNSUPPORTED_REQUEST

    5. Do not generate INSERT, UPDATE, DELETE, DROP
       or other database modification queries.

    6. Do not include markdown formatting or code blocks.

    7. Return only the SQL query or UNSUPPORTED_REQUEST.

    8. A query returning zero records is not an SQL error.
       Do not change the query just because it might return
       zero records.

    9. When joining multiple tables, never use SELECT *.
       Explicitly select the required columns using table aliases.
       Ensure every output column has a unique name.
       Use column aliases when necessary to avoid duplicate names.

    {demo_instruction}
    """

    response = client.chat.completions.create(
        model="gpt-4.1-mini",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0
    )

    return response.choices[0].message.content.strip()
