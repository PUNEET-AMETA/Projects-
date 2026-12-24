
import re

from sqlalchemy import text
from database import engine


ALLOWED_TABLES = {
    "customers",
    "orders",
    "products",
    "vw_category_performance",
    "vw_discount_profitability",
    "vw_market_regional_performance",
    "vw_monthly_sales_trend",
    "vw_overall_kpis",
    "vw_shipping_performance",
    "vw_top_10_customers"
}


def validate_sql(sql):

    sql = sql.strip()

    sql = re.sub(r"^```sql\s*", "", sql, flags=re.IGNORECASE)
    sql = re.sub(r"^```\s*", "", sql)
    sql = re.sub(r"\s*```$", "", sql)

    sql = sql.rstrip(";").strip()

    if not re.match(r"^SELECT\b", sql, re.IGNORECASE):
        raise ValueError("Only SELECT queries are allowed.")

    if ";" in sql:
        raise ValueError("Multiple statements are not allowed.")

    forbidden = [
        "INSERT", "UPDATE", "DELETE", "DROP",
        "ALTER", "CREATE", "TRUNCATE", "REPLACE",
        "GRANT", "REVOKE", "CALL", "EXECUTE"
    ]

    pattern = r"\b(" + "|".join(forbidden) + r")\b"

    if re.search(pattern, sql, re.IGNORECASE):
        raise ValueError("Unsafe SQL operation detected.")

    if re.search(
        r"\bINTO\s+OUTFILE\b|\bINTO\s+DUMPFILE\b",
        sql,
        re.IGNORECASE
    ):
        raise ValueError("File export operations are not allowed.")

    if re.search(
        r"\bFOR\s+UPDATE\b|\bLOCK\s+IN\s+SHARE\s+MODE\b",
        sql,
        re.IGNORECASE
    ):
        raise ValueError("Locking queries are not allowed.")

    tables = re.findall(
        r"\b(?:FROM|JOIN)\s+`?([a-zA-Z_][a-zA-Z0-9_]*)`?",
        sql,
        re.IGNORECASE
    )

    if not tables:
        raise ValueError("No database table found.")

    for table in tables:

        if table.lower() not in ALLOWED_TABLES:
            raise ValueError(f"Table not allowed: {table}")

    return sql


def execute_sql(sql):

    safe_sql = validate_sql(sql)

    with engine.connect() as connection:

        result = connection.execute(
            text(safe_sql)
        )

        columns = result.keys()
        rows = result.fetchall()

        return columns, rows


if __name__ == "__main__":

    test_queries = [
        "SELECT * FROM customers",
        "DELETE FROM customers",
        "DROP TABLE orders",
        "UPDATE orders SET profit = 0",
        "SELECT * FROM unknown_table"
    ]

    for query in test_queries:

        print("\nTesting:", query)

        try:
            safe_query = validate_sql(query)
            print("ACCEPTED:", safe_query)

        except ValueError as error:
            print("BLOCKED:", error)