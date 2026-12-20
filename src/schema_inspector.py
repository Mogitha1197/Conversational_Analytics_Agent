#Automatically examines SQLite database and creates a JSON file describing its schema for the LLM

from pathlib import Path
from sqlalchemy import create_engine, inspect
import json

# Database path
BASE_DIR = Path(__file__).resolve().parent.parent

DB_PATH = BASE_DIR / "database" / "olist.db"

engine = create_engine(f"sqlite:///{DB_PATH}")

# Create inspector
inspector = inspect(engine)


# Extract schema information
def get_database_schema():

    schema = {}

    tables = inspector.get_table_names()

    for table in tables:

        # Get column information
        columns = inspector.get_columns(table)

        column_details = []

        for column in columns:

            column_details.append({
                "name": column["name"],
                "type": str(column["type"]),
                "nullable": column["nullable"],
                "primary_key": column.get("primary_key", False)
            })

        # Get foreign key information
        foreign_keys = inspector.get_foreign_keys(table)

        relationships = []

        for fk in foreign_keys:

            relationships.append({
                "columns": fk["constrained_columns"],
                "references_table": fk["referred_table"],
                "references_columns": fk["referred_columns"]
            })

        schema[table] = {
            "columns": column_details,
            "relationships": relationships
        }

    return schema


# Display schema
database_schema = get_database_schema()

print("\n DATABASE SCHEMA \n")

for table, details in database_schema.items():

    print(f"\nTABLE: {table}")

    print("\nCOLUMNS:")

    for column in details["columns"]:

        print(
            f"  {column['name']} "
            f"({column['type']})"
        )

    print("\nRELATIONSHIPS:")

    for relation in details["relationships"]:

        print(
            f"  {relation['columns']} -> "
            f"{relation['references_table']} "
            f"{relation['references_columns']}"
        )


# Save schema as JSON
OUTPUT_PATH = BASE_DIR / "database" / "schema.json"

with open(OUTPUT_PATH, "w", encoding="utf-8") as file:

    json.dump(database_schema, file, indent=4)

print("\nSchema saved to:", OUTPUT_PATH)
