#Contains predefined SQL queries to test and analyse the database independently

import pandas as pd
from pathlib import Path
from sqlalchemy import create_engine, text

BASE_DIR = Path(__file__).resolve().parent.parent

DB_PATH = BASE_DIR / "database" / "olist.db"

engine = create_engine(f"sqlite:///{DB_PATH}")


# Query 1: Total number of orders
query1 = """
SELECT COUNT(*) AS total_orders
FROM orders
"""


# Query 2: Total revenue from order items
query2 = """
SELECT ROUND(SUM(price + freight_value), 2) AS total_revenue
FROM order_items
"""


# Query 3: Top 5 product categories by revenue
query3 = """
SELECT
    COALESCE(
        ct.product_category_name_english,
        p.product_category_name,
        'Unknown'
    ) AS category,
    ROUND(SUM(oi.price), 2) AS revenue

FROM order_items oi

JOIN products p
    ON oi.product_id = p.product_id

LEFT JOIN category_translation ct
    ON p.product_category_name = ct.product_category_name

GROUP BY category

ORDER BY revenue DESC

LIMIT 5
"""


# Execute and display results
queries = {
    "Total Orders": query1,
    "Total Revenue": query2,
    "Top Product Categories": query3
}

for title, query in queries.items():

    print(f"\n========== {title} ==========")

    with engine.connect() as connection:

        result = pd.read_sql_query(
            text(query),
            connection
        )

        print(result.to_string(index=False))
with engine.connect() as connection:

    result = connection.execute(
        text("PRAGMA foreign_key_check")
    ).fetchall()

    if len(result) == 0:
        print("\nForeign key integrity: PASSED")
    else:
        print("\nForeign key violations:", result)