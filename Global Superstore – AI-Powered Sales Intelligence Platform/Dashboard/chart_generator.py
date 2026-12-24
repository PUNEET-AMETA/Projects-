
import matplotlib.pyplot as plt
from pathlib import Path
import re

OUTPUT_DIR = Path(__file__).resolve().parent.parent


def generate_chart(columns, rows, question):

    if not rows:
        print("No data available for chart.")
        return

    data = [
        dict(zip(columns, row))
        for row in rows
    ]

    question_lower = question.lower()

    # Select dimension
    dimensions = [
        "month",
        "sub_category",
        "category",
        "market"
    ]

    x_column = next(
        (col for col in dimensions if col in columns),
        None
    )

    if x_column is None:
        print("No supported chart dimension found.")
        return

    # Select metric
    if "profit" in question_lower:
        metric_candidates = ["total_profit", "profit"]

    elif "revenue" in question_lower:
        metric_candidates = ["total_revenue", "revenue"]

    elif "orders" in question_lower:
        metric_candidates = ["total_orders", "orders"]

    else:
        print("Could not identify chart metric.")
        return

    y_column = next(
        (col for col in metric_candidates if col in columns),
        None
    )

    if y_column is None:
        print("Required metric not found:", metric_candidates)
        print("Available columns:", columns)
        return

    labels = [str(row[x_column]) for row in data]
    values = [float(row[y_column]) for row in data]

    plt.figure(figsize=(12, 6))

    if x_column == "month":
        plt.plot(labels, values, marker="o", linewidth=2)
    else:
        plt.bar(labels, values)

    plt.title(
        f"{y_column.replace('_', ' ').title()} by "
        f"{x_column.replace('_', ' ').title()}"
    )

    plt.xlabel(x_column.replace("_", " ").title())
    plt.ylabel(y_column.replace("_", " ").title())

    plt.xticks(rotation=45)
    plt.grid(axis="y", alpha=0.3)
    plt.tight_layout()

    safe_name = re.sub(
        r"[^a-zA-Z0-9]+",
        "_",
        question_lower
    ).strip("_")[:60]

    output_path = OUTPUT_DIR / f"{safe_name}.png"

    plt.savefig(output_path, dpi=300)
    plt.close()

    print("Chart saved:", output_path)

    return str(output_path)


if __name__ == "__main__":

    columns = ["market", "total_profit"]

    rows = [
        ("APAC", 436000.05),
        ("EU", 372828.65),
        ("US", 286397.79),
        ("LATAM", 221643.64),
        ("Africa", 88871.13),
        ("EMEA", 43897.90),
        ("Canada", 17817.39)
    ]

    generate_chart(
        columns,
        rows,
        "Compare profit by market using a chart"
    )
