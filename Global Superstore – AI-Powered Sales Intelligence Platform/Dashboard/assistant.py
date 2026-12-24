
import os
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq

from rag_pipeline import generate_answer
from sql_generator import generate_sql
from sql_executor import execute_sql
from answer_generator import generate_business_answer
from chart_generator import generate_chart


PROJECT_DIR = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_DIR / ".env")

client = Groq(api_key=os.getenv("GROQ_API_KEY"))



def classify_question(question):

    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {
                "role": "system",
                "content": """
You are a question router for a business intelligence platform
connected to a MySQL database and a RAG knowledge base.

Classify every question into exactly one category: SQL or RAG.

Choose SQL when the question requires:
1. Actual business data or numerical results.
2. Revenue, profit, profit margin, orders, customers or sales.
3. Category, subcategory, product, customer or market comparisons.
4. Rankings, top/bottom performers or highest/lowest values.
5. Trends, aggregations, filtering or calculations.
6. Business recommendations that depend on actual business data.
7. Identifying opportunities, weak performance or loss-making areas
   using database results.

Choose RAG when the question asks about:
1. Definitions of business or financial metrics.
2. Database schema, tables, columns or relationships.
3. Business analysis guidelines and interpretation rules.
4. Forecasting methodology and evaluation metrics.
5. Previously documented model evaluation methodology.
6. General conceptual explanations that do not require live data.

Important classification rules:
- If a question requires actual business figures, choose SQL.
- If a question asks what the business should focus on based on
  revenue and profitability, choose SQL.
- If a question combines business interpretation with numerical
  analysis, choose SQL.
- Do not choose RAG merely because the question contains words
  such as "business insights", "analysis", or "recommendation".
- Prefer SQL whenever live database information is required.

Examples:

Question: What is total revenue?
Category: SQL

Question: Which category generates the highest profit?
Category: SQL

Question: Which category should the business focus on considering
revenue and profitability?
Category: SQL

Question: What are the rules for analyzing discounts?
Category: RAG

Question: What is profit margin?
Category: RAG

Question: Explain the relationships between database tables.
Category: RAG

Return only SQL or RAG.
"""
            },
            {
                "role": "user",
                "content": question
            }
        ],
        temperature=0
    )

    result = response.choices[0].message.content.strip().upper()

    if result not in ["SQL", "RAG"]:
        raise ValueError("Invalid question classification.")

    return result



def run_assistant(question):

    category = classify_question(question)

    result = {
        "question": question,
        "category": category,
        "answer": "",
        "sql": None,
        "columns": [],
        "rows": [],
        "chart": False,
        "chart_path": None
    }

    if category == "RAG":

        answer, sources = generate_answer(question)

        result["answer"] = answer
        result["sources"] = sources

    elif category == "SQL":

        generated_sql = generate_sql(question)

        columns, rows = execute_sql(generated_sql)

        answer = generate_business_answer(
            question,
            generated_sql,
            columns,
            rows
        )

        result["sql"] = generated_sql
        result["columns"] = list(columns)
        result["rows"] = rows
        result["answer"] = answer

        question_lower = question.lower()
        chart_path = None

        chart_keywords = [
            "chart",
            "graph",
            "visualize",
            "visualise",
            "plot",
            "trend",
            "comparison",
            "compare"
        ]

        if any(word in question_lower for word in chart_keywords):

            chart_path = generate_chart(
                columns,
                rows,
                question
            )

        result["chart_path"] = chart_path
        result["chart"] = bool(chart_path)

    return result


if __name__ == "__main__":

    print("GLOBAL SUPERSTORE AI ASSISTANT")
    print("Type 'exit' to stop.")

    while True:

        question = input("\nAsk a business question: ")

        if question.lower().strip() == "exit":
            break

        try:
            result = run_assistant(question)

            print("\nROUTED TO:", result["category"])
            print("\nBUSINESS ANSWER:")
            print(result["answer"])

            if result["sql"]:
                print("\nGENERATED SQL:")
                print(result["sql"])

        except Exception as error:
            print("\nError:", error)
