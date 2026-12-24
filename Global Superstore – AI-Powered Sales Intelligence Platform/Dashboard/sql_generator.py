
from pathlib import Path
import os

from dotenv import load_dotenv
from groq import Groq

from get_schema import get_database_schema


PROJECT_DIR = Path(__file__).resolve().parent.parent

load_dotenv(PROJECT_DIR / ".env")

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)


def generate_sql(question):

    schema = get_database_schema()

    prompt = f"""
You are an expert MySQL analyst for the Global Superstore database.

Generate a MySQL query for the user's business question.

DATABASE SCHEMA:
{schema}

RULES:
1. Generate only one MySQL SELECT statement.
2. Never generate INSERT, UPDATE, DELETE, DROP, ALTER,
   CREATE, TRUNCATE or other modification statements.
3. Prefer analytical views when they answer the question.
4. Use base tables for detailed analysis not covered by views.
5. Use COUNT(DISTINCT order_id) for unique order counts.
6. Join customers to orders using customer_id.
7. Join products to orders using product_key.
8. Do not invent table or column names.
9. Use MySQL-compatible syntax.
10. Add LIMIT 100 for queries returning detailed rows.
11. When ranking categories or subcategories, aggregate
    revenue using SUM(revenue) and GROUP BY the requested dimension.
12. Never assume a view contains only one row per requested
    grouping dimension.
13. Return only SQL. Do not include explanations or Markdown.
14. For "top N subcategories by revenue", always use:
    SELECT sub_category, SUM(revenue) AS total_revenue
    FROM vw_category_performance
    GROUP BY sub_category
    ORDER BY total_revenue DESC
    LIMIT N;

15. Never select revenue directly when the question asks
    for aggregated revenue by subcategory.
16. For monthly revenue or profit trends, prefer
    vw_monthly_sales_trend.

17. The month column in vw_monthly_sales_trend is VARCHAR(7)
    in YYYY-MM format. For a year filter, use:
    WHERE month LIKE 'YYYY-%'.

18. vw_overall_kpis contains total_revenue, total_profit,
    total_orders, total_customer, average_discount,
    and profit_margin.

19. vw_top_10_customers already contains the top 10 customers.
20. For questions asking which market has the highest
    revenue or profit, aggregate the corresponding metric
    using SUM() and GROUP BY market because the view
    contains multiple regional rows per market.

USER QUESTION:
{question}
"""

    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {
                "role": "system",
                "content": "You generate accurate, read-only MySQL queries."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.1
    )

    sql = response.choices[0].message.content.strip()

    if sql.startswith("```"):
        sql = sql.replace("```sql", "")
        sql = sql.replace("```", "").strip()

    return sql


if __name__ == "__main__":

    questions = [
        "Which are the top 5 product subcategories by revenue?",
        "What is the total revenue and profit of the business?",
        "Which market generated the highest revenue?",
        "Show monthly revenue for 2014.",
        "Who are the top 10 customers by revenue?"
    ]

    for question in questions:

        generated_sql = generate_sql(question)

        print("\n" + "=" * 60)
        print("USER QUESTION:")
        print(question)

        print("\nGENERATED SQL:")
        print(generated_sql)
