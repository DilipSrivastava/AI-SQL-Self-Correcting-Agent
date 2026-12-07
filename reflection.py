
import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY")
)


# This file analyzes why a generated SQL query failed
# and asks the LLM to correct it.

# Our reflection process:
# 1. Receive the failed SQL query.
# 2. Receive the database execution error.
# 3. Analyze the error along with the database schema.
# 4. Generate corrected SQL if the problem is fixable.
# 5. Return UNSUPPORTED_REQUEST if the requested
#    information is unavailable in the schema.


def reflect_and_correct_sql(
    failed_sql,
    error_message,
    database_schema,
    user_question
):

    prompt = f"""
    You are an expert SQLite developer responsible for
    reviewing and correcting SQL queries.

    ORIGINAL USER QUESTION:
    {user_question}

    DATABASE SCHEMA:
    {database_schema}

    FAILED SQL QUERY:
    {failed_sql}

    EXECUTION ERROR:
    {error_message}

    YOUR TASK:

    1. Analyze why the SQL query failed.

    2. Identify whether the problem is fixable.

    3. If the SQL contains an incorrect table name,
       column name, or syntax error, correct it using
       the available database schema.

    4. Preserve the original user intent while
       correcting the SQL.

    5. Generate SQL only using tables and columns
       available in the provided database schema.

    6. Never invent table names or column names.

    7. If the requested information genuinely does not
       exist in the database schema, do not attempt
       to invent an alternative query.

       Instead, return exactly:
       UNSUPPORTED_REQUEST

    8. Generate only a valid SQLite SELECT query
       when correction is possible.

    9. Never generate INSERT, UPDATE, DELETE, DROP,
       ALTER or other database modification queries.

    10. Do not include explanations, markdown
        or code blocks.

    IMPORTANT:
    Return only the corrected SQL query
    or UNSUPPORTED_REQUEST.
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

    corrected_sql = response.choices[0].message.content.strip()

    return corrected_sql
