
import os
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import text

from database import engine


# ============================================================
# 1. CONFIGURATION
# ============================================================

PROJECT_DIR = Path(__file__).resolve().parent.parent

load_dotenv(PROJECT_DIR / ".env")

CURRENCY = "$"
LOSS_CUSTOMER_LIMIT = 20


# ============================================================
# 2. DATA FORMATTING
# ============================================================

def format_currency(value):

    if pd.isna(value):
        return "$0.00"

    return f"${value:,.2f}"


def format_number(value):

    if pd.isna(value):
        return "0"

    return f"{value:,.0f}"


def format_percentage(value):

    if pd.isna(value):
        return "0.00%"

    return f"{value:.2f}%"


def create_markdown_table(dataframe, columns):

    if dataframe.empty:
        return "_No data available._\n"

    display_df = dataframe[columns].copy()

    currency_columns = [
        "revenue",
        "total_revenue",
        "profit",
        "total_profit",
        "highest_profit",
        "lowest_profit"
    ]

    percentage_columns = [
        "profit_margin",
        "profit_contribution",
        "average_discount"
    ]

    number_columns = [
        "total_orders",
        "transaction_lines",
        "total_units_sold",
        "unit_sold"
    ]

    for column in display_df.columns:

        if column in currency_columns:
            display_df[column] = display_df[column].apply(
                format_currency
            )

        elif column == "average_discount":
            display_df[column] = display_df[column].apply(
                format_percentage
            )

        elif column in percentage_columns:
            display_df[column] = display_df[column].apply(
                format_percentage
            )

        elif column in number_columns:
            display_df[column] = display_df[column].apply(
                format_number
            )

        else:
            display_df[column] = display_df[column].fillna("-")

    return display_df.to_markdown(index=False) + "\n"


# ============================================================
# 3. FETCH BUSINESS DATA
# ============================================================

def fetch_business_data():

    with engine.connect() as connection:

        category_data = pd.read_sql(
            text("""
                SELECT
                    category,
                    sub_category,
                    revenue,
                    profit,
                    unit_sold
                FROM vw_category_performance
            """),
            connection
        )

        discount_data = pd.read_sql(
            text("""
                SELECT
                    discount_range,
                    transaction_lines,
                    revenue,
                    profit,
                    average_discount
                FROM vw_discount_profitability
            """),
            connection
        )

        market_data = pd.read_sql(
            text("""
                SELECT
                    market,
                    region,
                    revenue,
                    profit
                FROM vw_market_regional_performance
            """),
            connection
        )

        customer_data = pd.read_sql(
            text("""
                SELECT
                    c.customer_id,
                    c.customer_name,
                    COUNT(DISTINCT o.order_id) AS total_orders,
                    SUM(o.sales) AS revenue,
                    SUM(o.profit) AS profit
                FROM customers c
                INNER JOIN orders o
                    ON c.customer_id = o.customer_id
                GROUP BY
                    c.customer_id,
                    c.customer_name
            """),
            connection
        )

    return {
        "category_performance": category_data,
        "discount_profitability": discount_data,
        "market_performance": market_data,
        "customer_performance": customer_data
    }


# ============================================================
# 4. CATEGORY ANALYSIS
# ============================================================

def calculate_category_analysis(category_data):

    category_summary = (
        category_data
        .groupby("category", as_index=False)
        .agg(
            total_revenue=("revenue", "sum"),
            total_profit=("profit", "sum"),
            total_units_sold=("unit_sold", "sum")
        )
    )

    total_profit = category_summary["total_profit"].sum()

    category_summary["profit_margin"] = (
        category_summary["total_profit"]
        / category_summary["total_revenue"]
        * 100
    )

    if total_profit != 0:

        category_summary["profit_contribution"] = (
            category_summary["total_profit"]
            / total_profit
            * 100
        )

    else:
        category_summary["profit_contribution"] = 0

    category_summary = category_summary.sort_values(
        "total_profit",
        ascending=False
    )

    subcategory_rows = []

    for category in category_data["category"].dropna().unique():

        subset = category_data[
            category_data["category"] == category
        ]

        highest = subset.loc[subset["profit"].idxmax()]
        lowest = subset.loc[subset["profit"].idxmin()]

        subcategory_rows.append({
            "category": category,
            "highest_profit_subcategory": highest["sub_category"],
            "highest_profit": highest["profit"],
            "lowest_profit_subcategory": lowest["sub_category"],
            "lowest_profit": lowest["profit"]
        })

    subcategory_summary = pd.DataFrame(subcategory_rows)

    return category_summary, subcategory_summary


# ============================================================
# 5. DISCOUNT ANALYSIS
# ============================================================

def calculate_discount_analysis(discount_data):

    result = discount_data.copy()

    result["profit_margin"] = (
        result["profit"]
        / result["revenue"].replace(0, pd.NA)
        * 100
    )

    result["profit_status"] = result["profit"].apply(
        lambda value: (
            "Profitable"
            if value > 0
            else "Loss-making"
            if value < 0
            else "Break-even"
        )
    )

    return result.sort_values(
        "average_discount",
        ascending=True
    )


# ============================================================
# 6. MARKET ANALYSIS
# ============================================================

def calculate_market_analysis(market_data):

    market_summary = (
        market_data
        .groupby("market", as_index=False)
        .agg(
            total_revenue=("revenue", "sum"),
            total_profit=("profit", "sum")
        )
    )

    market_summary["profit_margin"] = (
        market_summary["total_profit"]
        / market_summary["total_revenue"].replace(0, pd.NA)
        * 100
    )

    market_summary = market_summary.sort_values(
        "total_profit",
        ascending=False
    )

    region_summary = market_data.copy()

    region_summary = (
        region_summary
        .groupby(["market", "region"], as_index=False)
        .agg(
            revenue=("revenue", "sum"),
            profit=("profit", "sum")
        )
    )

    region_summary["profit_margin"] = (
        region_summary["profit"]
        / region_summary["revenue"].replace(0, pd.NA)
        * 100
    )

    region_summary = region_summary.sort_values(
        "profit",
        ascending=False
    )

    return market_summary, region_summary


# ============================================================
# 7. CUSTOMER ANALYSIS
# ============================================================

def calculate_customer_analysis(customer_data):

    result = customer_data.copy()

    result["profit_margin"] = (
        result["profit"]
        / result["revenue"].replace(0, pd.NA)
        * 100
    )

    top_revenue = (
        result
        .sort_values("revenue", ascending=False)
        .head(10)
        .copy()
    )

    top_profit = (
        result
        .sort_values("profit", ascending=False)
        .head(10)
        .copy()
    )

    loss_customers = (
        result[result["profit"] < 0]
        .sort_values("profit", ascending=True)
        .head(LOSS_CUSTOMER_LIMIT)
        .copy()
    )

    return top_revenue, top_profit, loss_customers


# ============================================================
# 8. BUSINESS OBSERVATIONS
# ============================================================

def generate_category_observations(
    category_summary,
    subcategory_summary
):

    highest = category_summary.iloc[0]
    lowest = category_summary.iloc[-1]

    lowest_subcategory = subcategory_summary.loc[
        subcategory_summary["lowest_profit"].idxmin()
    ]

    text_output = f"""
- **Highest-profit category:** {highest['category']}, generating
  {format_currency(highest['total_profit'])} in profit.

- **Lowest-profit category:** {lowest['category']}, generating
  {format_currency(lowest['total_profit'])} in profit.

- **Highest-profit subcategory:** {subcategory_summary.loc[subcategory_summary['highest_profit'].idxmax(), 'highest_profit_subcategory']}.

- **Subcategory requiring investigation:** {lowest_subcategory['lowest_profit_subcategory']} in {lowest_subcategory['category']},
  with a profit of {format_currency(lowest_subcategory['lowest_profit'])}.

- Categories should be evaluated using revenue, profit, and margin
  together rather than revenue alone.
"""

    return text_output


def generate_discount_observations(discount_summary):

    profitable = discount_summary[
        discount_summary["profit"] > 0
    ]

    loss_making = discount_summary[
        discount_summary["profit"] < 0
    ]

    text_output = "\n### Profitability Observations\n\n"

    if not profitable.empty:

        text_output += (
            "**Profitable discount ranges:** "
            + ", ".join(profitable["discount_range"].astype(str))
            + ".\n\n"
        )

    if not loss_making.empty:

        text_output += (
            "**Loss-making discount ranges:** "
            + ", ".join(loss_making["discount_range"].astype(str))
            + ".\n\n"
        )

    text_output += """
Higher discount ranges in this dataset are associated with weaker
profitability. This is an observed relationship, not proof that
discounts alone cause losses.

Product mix, cost structure, market conditions, and customer behavior
should be investigated before changing pricing policies.
"""

    return text_output


def generate_market_observations(
    market_summary,
    region_summary
):

    highest_profit = market_summary.iloc[0]

    highest_margin = market_summary.loc[
        market_summary["profit_margin"].idxmax()
    ]

    lowest_margin = market_summary.loc[
        market_summary["profit_margin"].idxmin()
    ]

    best_region = region_summary.iloc[0]

    return f"""
- **Highest absolute market profit:** {highest_profit['market']}
  with {format_currency(highest_profit['total_profit'])}.

- **Highest market profit margin:** {highest_margin['market']}
  at {format_percentage(highest_margin['profit_margin'])}.

- **Lowest market profit margin:** {lowest_margin['market']}
  at {format_percentage(lowest_margin['profit_margin'])}.

- **Highest-profit region:** {best_region['region']}
  ({best_region['market']}), generating
  {format_currency(best_region['profit'])} in profit.

Market size and profit margin should be considered separately.
A high-margin market is not necessarily the largest opportunity
for additional revenue or absolute profit.
"""


def generate_customer_observations(
    top_revenue,
    top_profit,
    loss_customers
):

    revenue_leader = top_revenue.iloc[0]
    profit_leader = top_profit.iloc[0]

    text_output = f"""
- **Highest-revenue customer:** {revenue_leader['customer_name']},
  with revenue of {format_currency(revenue_leader['revenue'])}.

- **Highest-profit customer:** {profit_leader['customer_name']},
  with profit of {format_currency(profit_leader['profit'])}.

- **Loss-making customers:** {len(loss_customers)} customers are
  displayed in the report's largest-loss shortlist.

Revenue and profit are different measures. A high-revenue customer
may not necessarily be a high-profit customer.

Customers with negative profit should be investigated using order
history, discount levels, product mix, and shipping costs.
"""

    return text_output


# ============================================================
# 9. BUSINESS RECOMMENDATIONS
# ============================================================

def generate_business_recommendations(
    category_summary,
    subcategory_summary,
    discount_summary,
    market_summary,
    top_profit,
    loss_customers
):

    recommendations = []

    best_category = category_summary.iloc[0]

    recommendations.append(f"""
### 1. Strengthen the Leading Category

**Observation:** {best_category['category']} generates the
highest absolute category profit.

**Action:** Evaluate opportunities to expand its successful products
and protect their existing profitability.

**Business reason:** The category already contributes strongly
to the business's historical profit.
""")

    worst_subcategory = subcategory_summary.loc[
        subcategory_summary["lowest_profit"].idxmin()
    ]

    recommendations.append(f"""
### 2. Investigate Loss-Making Products

**Observation:** {worst_subcategory['lowest_profit_subcategory']}
in {worst_subcategory['category']} records the weakest
subcategory profit.

**Action:** Review its selling prices, discounts, product costs,
shipping expenses, and return-related costs before making
product portfolio decisions.

**Business reason:** Identifying the actual source of losses
is necessary before deciding whether to change pricing,
operations, or product availability.
""")

    loss_ranges = discount_summary[
        discount_summary["profit"] < 0
    ]

    if not loss_ranges.empty:

        ranges = ", ".join(
            loss_ranges["discount_range"].astype(str)
        )

        recommendations.append(f"""
### 3. Review High-Discount Transactions

**Observation:** The following discount ranges have negative
aggregate profit: {ranges}.

**Action:** Investigate the products, customer segments,
and markets associated with these transactions.

**Business reason:** This can help identify where discounting
is associated with financial losses without assuming that
discounts alone are responsible.
""")

    best_market = market_summary.iloc[0]

    recommendations.append(f"""
### 4. Evaluate Market Growth Opportunities

**Observation:** {best_market['market']} generates the highest
absolute market profit.

**Action:** Examine its regional performance, demand patterns,
and operating costs to identify scalable growth opportunities.

**Business reason:** Expanding profitable operations may improve
overall business performance, provided additional costs remain
under control.
""")

    if not loss_customers.empty:

        worst_customer = loss_customers.iloc[0]

        recommendations.append(f"""
### 5. Review Loss-Making Customer Relationships

**Observation:** {worst_customer['customer_name']} has the
largest customer-level loss in the displayed shortlist.

**Action:** Review this customer's order-level discounts,
product purchases, shipping expenses, and transaction history.

**Business reason:** Customer-level investigation can identify
whether losses are concentrated in particular products or orders.
""")

    return "\n".join(recommendations)


# ============================================================
# 10. GENERATE COMPLETE BUSINESS INTELLIGENCE REPORT
# ============================================================

def generate_business_insights():

    print("\nFetching business data...")

    business_data = fetch_business_data()

    print("Calculating business metrics...")

    category_summary, subcategory_summary = (
        calculate_category_analysis(
            business_data["category_performance"]
        )
    )

    print("Generating category analysis...")

    discount_summary = calculate_discount_analysis(
        business_data["discount_profitability"]
    )

    print("Generating discount analysis...")

    market_summary, region_summary = calculate_market_analysis(
        business_data["market_performance"]
    )

    print("Generating market analysis...")

    top_revenue, top_profit, loss_customers = (
        calculate_customer_analysis(
            business_data["customer_performance"]
        )
    )

    print("Generating customer analysis...")

    recommendations = generate_business_recommendations(
        category_summary,
        subcategory_summary,
        discount_summary,
        market_summary,
        top_profit,
        loss_customers
    )

    print("Generating business recommendations...")

    report = []

    report.append("# Global Superstore Business Intelligence Report\n")

    report.append(
        "*Prepared using live MySQL business analytics data.*\n"
    )

    # --------------------------------------------------------
    # SECTION 1: CATEGORY PERFORMANCE
    # --------------------------------------------------------

    report.append("\n## 1. CATEGORY PERFORMANCE\n")

    report.append("### Overall Category Performance\n")

    report.append(
        create_markdown_table(
            category_summary,
            [
                "category",
                "total_revenue",
                "total_profit",
                "total_units_sold",
                "profit_margin",
                "profit_contribution"
            ]
        )
    )

    report.append("\n### Highest and Lowest Profit Subcategories\n")

    report.append(
        create_markdown_table(
            subcategory_summary,
            [
                "category",
                "highest_profit_subcategory",
                "highest_profit",
                "lowest_profit_subcategory",
                "lowest_profit"
            ]
        )
    )

    report.append("\n### Business Observations\n")

    report.append(
        generate_category_observations(
            category_summary,
            subcategory_summary
        )
    )

    # --------------------------------------------------------
    # SECTION 2: DISCOUNT ANALYSIS
    # --------------------------------------------------------

    report.append("\n## 2. DISCOUNT ANALYSIS\n")

    report.append(
        create_markdown_table(
            discount_summary,
            [
                "discount_range",
                "transaction_lines",
                "revenue",
                "profit",
                "average_discount",
                "profit_status",
                "profit_margin"
            ]
        )
    )

    report.append(
        generate_discount_observations(discount_summary)
    )

    # --------------------------------------------------------
    # SECTION 3: MARKET ANALYSIS
    # --------------------------------------------------------

    report.append("\n## 3. MARKET ANALYSIS\n")

    report.append("### Market-Level Performance\n")

    report.append(
        create_markdown_table(
            market_summary,
            [
                "market",
                "total_revenue",
                "total_profit",
                "profit_margin"
            ]
        )
    )

    report.append("\n### Region-Level Performance\n")

    report.append(
        create_markdown_table(
            region_summary,
            [
                "market",
                "region",
                "revenue",
                "profit",
                "profit_margin"
            ]
        )
    )

    report.append("\n### Key Observations\n")

    report.append(
        generate_market_observations(
            market_summary,
            region_summary
        )
    )

    # --------------------------------------------------------
    # SECTION 4: CUSTOMER ANALYSIS
    # --------------------------------------------------------

    report.append("\n## 4. CUSTOMER ANALYSIS\n")

    report.append("### Top 10 Customers by Revenue\n")

    report.append(
        create_markdown_table(
            top_revenue,
            [
                "customer_id",
                "customer_name",
                "total_orders",
                "revenue",
                "profit",
                "profit_margin"
            ]
        )
    )

    report.append("\n### Top 10 Customers by Profit\n")

    report.append(
        create_markdown_table(
            top_profit,
            [
                "customer_id",
                "customer_name",
                "total_orders",
                "revenue",
                "profit",
                "profit_margin"
            ]
        )
    )

    report.append(
        f"\n### Top {LOSS_CUSTOMER_LIMIT} Customers Generating Losses\n"
    )

    report.append(
        create_markdown_table(
            loss_customers,
            [
                "customer_id",
                "customer_name",
                "total_orders",
                "revenue",
                "profit",
                "profit_margin"
            ]
        )
    )

    report.append("\n### Customer Insights\n")

    report.append(
        generate_customer_observations(
            top_revenue,
            top_profit,
            loss_customers
        )
    )

    # --------------------------------------------------------
    # SECTION 5: BUSINESS RECOMMENDATIONS
    # --------------------------------------------------------

    report.append("\n## 5. BUSINESS RECOMMENDATIONS\n")

    report.append(recommendations)

    # --------------------------------------------------------
    # CONCLUSION
    # --------------------------------------------------------

    report.append("""
---

## Conclusion

This report evaluates historical business performance using
MySQL transaction and analytical data.

The findings highlight category profitability, discount-related
risks, market performance, customer profitability, and areas
requiring further investigation.

All recommendations should be validated through additional
operational and financial analysis before implementation.

**Data period:** January 2011 – December 2014.

The results describe historical performance and should not
be interpreted as current real-world business results.
""")

    final_report = "\n".join(report)

    print("\nBusiness Intelligence Report generated successfully.")

    return final_report


# ============================================================
# 11. TEST EXECUTION
# ============================================================

if __name__ == "__main__":

    print("\nGenerating AI Business Intelligence Report...")

    try:

        insights = generate_business_insights()

        print("\n" + "=" * 70)
        print("GLOBAL SUPERSTORE BUSINESS INTELLIGENCE REPORT")
        print("=" * 70)

        print(insights)

        output_path = PROJECT_DIR / "business_intelligence_report.md"

        with open(output_path, "w", encoding="utf-8") as file:
            file.write(insights)

        print("\nReport saved to:")
        print(output_path)

    except Exception as error:

        print("\nReport generation failed.")
        print("Error:", error)

        raise
