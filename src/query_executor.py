#Executes validated SQL queries against your SQLite database and returns the results.

import sqlite3
import time
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "olist.db"

MAX_EXECUTION_TIME = 10
MAX_ROWS = 100


def execute_query(sql):

    if not sql or not isinstance(sql, str):
        return {
            "success": False,
            "message": "Invalid SQL query.",
            "columns": [],
            "rows": [],
            "row_count": 0
        }

    if not DB_PATH.exists():
        return {
            "success": False,
            "message": "Database file not found.",
            "columns": [],
            "rows": [],
            "row_count": 0
        }

    connection = None

    try:
        connection = sqlite3.connect(
            f"file:{DB_PATH.as_posix()}?mode=ro", #read only mode
            uri=True,
            timeout=5
        )

        #allows the application to access database rows using column names
        connection.row_factory = sqlite3.Row

        # Enforce read-only execution
        connection.execute("PRAGMA query_only = ON")

        # Start execution timer
        start_time = time.monotonic()

        # Interrupt only if execution exceeds 10 seconds
        def timeout_handler():
            return int(
                time.monotonic() - start_time > MAX_EXECUTION_TIME
            )

        connection.set_progress_handler(timeout_handler, 100000)

        cursor = connection.execute(sql)

        rows = cursor.fetchmany(MAX_ROWS)

        columns = [
            description[0]
            for description in cursor.description
        ]

        results = [dict(row) for row in rows]

        return {
            "success": True,
            "message": "Query executed successfully.",
            "columns": columns,
            "rows": results,
            "row_count": len(results)
        }

    except sqlite3.Error as error:

        return {
            "success": False,
            "message": f"Query execution failed: {error}",
            "columns": [],
            "rows": [],
            "row_count": 0
        }

    finally:
        if connection:
            connection.close()


if __name__ == "__main__":

    test_sql = """
        SELECT
            p.product_category_name,
            SUM(oi.price) AS revenue
        FROM order_items oi
        JOIN products p
            ON oi.product_id = p.product_id
        GROUP BY p.product_category_name
        ORDER BY revenue DESC
        LIMIT 5
    """

    result = execute_query(test_sql)

    print("\nExecution Status:", result["success"])
    print("Message:", result["message"])
    print("Columns:", result["columns"])

    for row in result["rows"]:
        print(row)

    print("Total Rows:", result["row_count"])
