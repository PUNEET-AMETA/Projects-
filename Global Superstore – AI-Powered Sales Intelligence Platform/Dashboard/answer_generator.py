
from pathlib import Path
import os

from dotenv import load_dotenv
from groq import Groq


PROJECT_DIR = Path(__file__).resolve().parent.parent

load_dotenv(PROJECT_DIR / ".env")

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)


def generate_business_answer(question, sql, columns, rows):

    results = []

    for row in rows:
        results.append({
            column: str(value)
            for column, value in zip(columns, row)
        })

    prompt = f"""
You are a professional business analytics assistant
for Global Superstore.

Answer the user's question using only the SQL results.

USER QUESTION:
{question}

EXECUTED SQL:
{sql}

DATABASE RESULTS:
{results}

RULES:
1. Use only values present in the database results.
2. Never invent or modify numerical values.
3. Explain results in simple professional language.
4. Format financial values with commas and two decimal places.
5. Mention relevant rankings and comparisons.
6. If no rows are returned, clearly say no results were found.
7. Do not claim that a query result represents a current
   period unless the data supports that statement.
8. Do not include SQL in the final answer.
"""

    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {
                "role": "system",
                "content": "You are a reliable business intelligence assistant."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.1
    )

    return response.choices[0].message.content.strip()
if __name__ == "__main__":

    question = "What is the total revenue of the business?"

    sql = "SELECT total_revenue FROM vw_overall_kpis"

    columns = ["total_revenue"]

    rows = [(12642507.25,)]

    answer = generate_business_answer(
        question,
        sql,
        columns,
        rows
    )

    print("\nGENERATED BUSINESS ANSWER:\n")
    print(answer)