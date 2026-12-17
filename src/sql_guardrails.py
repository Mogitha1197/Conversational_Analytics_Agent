
import json
import sqlite3
from pathlib import Path

import sqlglot
from sqlglot import exp


# ==========================================
# 1. PROJECT CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

DB_PATH = BASE_DIR / "database" / "olist.db"
SCHEMA_PATH = BASE_DIR / "database" / "schema.json"

MAX_ROWS = 100


# ==========================================
# 2. LOAD DATABASE SCHEMA
# ==========================================

if not SCHEMA_PATH.exists():
    raise FileNotFoundError(
        "schema.json not found. Run schema_inspector.py first."
    )

with open(SCHEMA_PATH, "r", encoding="utf-8") as file:
    DATABASE_SCHEMA = json.load(file)

ALLOWED_TABLES = {
    table.lower() for table in DATABASE_SCHEMA.keys()
}


# ==========================================
# 3. CHECK DATABASE COLUMNS
# ==========================================

def check_database_columns(sql):

    if not DB_PATH.exists():
        return False, "Database file not found."

    try:
        # Open database in read-only mode
        connection = sqlite3.connect(
            f"file:{DB_PATH.as_posix()}?mode=ro",
            uri=True
        )

        connection.execute("PRAGMA query_only = ON")

        # Ask SQLite to prepare the query without executing it
        connection.execute(
            "EXPLAIN QUERY PLAN " + sql
        ).fetchall()

        connection.close()

        return True, "Tables and columns are valid."

    except sqlite3.Error as error:

        try:
            connection.close()
        except Exception:
            pass

        return False, f"Database validation failed: {error}"


# ==========================================
# 4. VALIDATE SQL QUERY
# ==========================================

def validate_sql(sql):

    if not sql or not isinstance(sql, str):
        return False, "SQL query is empty.", None

    sql = sql.strip()

    # --------------------------------------
    # Check database availability
    # --------------------------------------

    if not DB_PATH.exists():
        return False, "Database file not found.", None

    # --------------------------------------
    # Parse SQL using SQLGlot
    # --------------------------------------

    try:

        statements = sqlglot.parse(
            sql,
            read="sqlite"
        )

        # Only one statement is allowed
        if len(statements) != 1 or statements[0] is None:
            return False, "Multiple SQL statements are not allowed.", None

        tree = statements[0]

    except sqlglot.errors.ParseError as error:

        return False, f"Invalid SQL syntax: {error}", None

    # --------------------------------------
    # Allow SELECT and UNION queries only
    # --------------------------------------

    if not isinstance(tree, (exp.Select, exp.SetOperation)):
        return False, "Only SELECT queries are allowed.", None

    # --------------------------------------
    # Check for dangerous SQL operations
    # --------------------------------------

    forbidden_expressions = (
        exp.Insert,
        exp.Update,
        exp.Delete,
        exp.Drop,
        exp.Create,
        exp.Alter,
        exp.Command,
    )

    for expression in tree.walk():

        if isinstance(expression, forbidden_expressions):
            return False, "Dangerous SQL operation detected.", None

    # --------------------------------------
    # Check referenced tables
    # --------------------------------------

    cte_names = {
        cte.alias_or_name.lower()
        for cte in tree.find_all(exp.CTE)
    }

    referenced_tables = tree.find_all(exp.Table)

    for table in referenced_tables:

        table_name = table.name.lower()

        # Do not allow attached databases or schemas
        if table.db or table.catalog:
            return False, "Database-qualified tables are not allowed.", None

        # CTEs are allowed
        if table_name in cte_names:
            continue

        if table_name not in ALLOWED_TABLES:
            return False, f"Unknown table: {table_name}", None

    # --------------------------------------
    # Enforce maximum result rows
    # --------------------------------------

    limit_node = tree.args.get("limit")

    if limit_node is None:

        tree.limit(MAX_ROWS, copy=False)

    else:

        limit_expression = limit_node.expression

        if (
            not isinstance(limit_expression, exp.Literal)
            or limit_expression.is_string
        ):
            return False, "Only numeric LIMIT values are allowed.", None

        try:
            requested_limit = int(limit_expression.this)
        except (ValueError, TypeError):
            return False, "Invalid LIMIT value.", None

        if requested_limit < 0:
            return False, "Negative LIMIT values are not allowed.", None

        if requested_limit > MAX_ROWS:
            limit_node.set(
                "expression",
                exp.Literal.number(MAX_ROWS)
            )

    # --------------------------------------
    # Convert to SQLite SQL
    # --------------------------------------

    safe_sql = tree.sql(dialect="sqlite")

    # --------------------------------------
    # Validate actual tables and columns
    # --------------------------------------

    valid, message = check_database_columns(safe_sql)

    if not valid:
        return False, message, None

    return True, "SQL query passed all guardrails.", safe_sql


# ==========================================
# 5. MAIN TEST PROGRAM
# ==========================================

if __name__ == "__main__":

    test_queries = [

        # Valid query
        """
        SELECT
            product_category_name,
            COUNT(*) AS total_products
        FROM products
        GROUP BY product_category_name
        LIMIT 5
        """,

        # Dangerous query
        """
        DROP TABLE products
        """,

        # Unknown table
        """
        SELECT * FROM unknown_table
        """,

        # Multiple statements
        """
        SELECT * FROM products;
        DELETE FROM products;
        """,

        # Invalid column
        """
        SELECT invalid_column FROM products
        """,

        # Valid query without LIMIT
        """
        SELECT COUNT(*) AS total_orders
        FROM orders
        """
    ]

    for index, query in enumerate(test_queries, start=1):

        print("\n================================")
        print(f"TEST {index}")
        print("================================")

        print("Original SQL:")
        print(query)

        valid, message, safe_sql = validate_sql(query)

        print("\nValidation result:")

        if valid:

            print("APPROVED")
            print("Message:", message)
            print("Safe SQL:", safe_sql)

        else:

            print("BLOCKED")
            print("Reason:", message)
