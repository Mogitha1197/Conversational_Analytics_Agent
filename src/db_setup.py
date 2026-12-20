#Creates your SQLite database and imports the cleaned datasets into their respective tables.

import pandas as pd
from pathlib import Path
from sqlalchemy import create_engine, text, event

#- SQLAlchemy creates and manages database connections.
# text helps execute SQL statements.
# event lets you register database connection behavior

# Define paths
BASE_DIR = Path(__file__).resolve().parent.parent

#parent moves to one upward directory

DATA_DIR = BASE_DIR / "data" / "processed"
DB_DIR = BASE_DIR / "database"

DB_DIR.mkdir(parents=True, exist_ok=True)
#mkdir creates a directory

DB_PATH = DB_DIR / "olist.db"

# Create database connection
engine = create_engine(f"sqlite:///{DB_PATH}")


# Enable foreign key enforcement
@event.listens_for(engine, "connect")
def enable_foreign_keys(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()


# Define table schemas
schemas = [

    """
    CREATE TABLE customers (
        customer_id TEXT PRIMARY KEY,
        customer_unique_id TEXT,
        customer_zip_code_prefix INTEGER,
        customer_city TEXT,
        customer_state TEXT
    )
    """,

    """
    CREATE TABLE products (
        product_id TEXT PRIMARY KEY,
        product_category_name TEXT,
        product_name_lenght REAL,
        product_description_lenght REAL,
        product_photos_qty REAL,
        product_weight_g REAL,
        product_length_cm REAL,
        product_height_cm REAL,
        product_width_cm REAL
    )
    """,

    """
    CREATE TABLE sellers (
        seller_id TEXT PRIMARY KEY,
        seller_zip_code_prefix INTEGER,
        seller_city TEXT,
        seller_state TEXT
    )
    """,

    """
    CREATE TABLE category_translation (
        product_category_name TEXT PRIMARY KEY,
        product_category_name_english TEXT
    )
    """,

    """
    CREATE TABLE orders (
        order_id TEXT PRIMARY KEY,
        customer_id TEXT,
        order_status TEXT,
        order_purchase_timestamp TEXT,
        order_approved_at TEXT,
        order_delivered_carrier_date TEXT,
        order_delivered_customer_date TEXT,
        order_estimated_delivery_date TEXT,
        FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
    )
    """,

    """
    CREATE TABLE order_items (
        order_id TEXT,
        order_item_id INTEGER,
        product_id TEXT,
        seller_id TEXT,
        shipping_limit_date TEXT,
        price REAL,
        freight_value REAL,
        PRIMARY KEY (order_id, order_item_id),
        FOREIGN KEY (order_id) REFERENCES orders(order_id),
        FOREIGN KEY (product_id) REFERENCES products(product_id),
        FOREIGN KEY (seller_id) REFERENCES sellers(seller_id)
    )
    """,

    """
    CREATE TABLE payments (
        order_id TEXT,
        payment_sequential INTEGER,
        payment_type TEXT,
        payment_installments INTEGER,
        payment_value REAL,
        PRIMARY KEY (order_id, payment_sequential),
        FOREIGN KEY (order_id) REFERENCES orders(order_id)
    )
    """,

    """
   
    CREATE TABLE reviews (
    review_record_id INTEGER PRIMARY KEY AUTOINCREMENT,
    review_id TEXT,
    order_id TEXT,
    review_score INTEGER,
    review_comment_title TEXT,
    review_comment_message TEXT,
    review_creation_date TEXT,
    review_answer_timestamp TEXT,
    FOREIGN KEY (order_id) REFERENCES orders(order_id)
    )

    """,

    """
    CREATE TABLE geolocation (
        geolocation_zip_code_prefix INTEGER,
        geolocation_lat REAL,
        geolocation_lng REAL,
        geolocation_city TEXT,
        geolocation_state TEXT
    )
    """
]


# Import order: Parent tables must be imported before child tables
import_order = [
    "olist_customers_dataset",
    "olist_products_dataset",
    "olist_sellers_dataset",
    "product_category_name_translation",
    "olist_orders_dataset",
    "olist_order_items_dataset",
    "olist_order_payments_dataset",
    "olist_order_reviews_dataset",
    "olist_geolocation_dataset"
]


# Map CSV names to SQL table names
table_names = {
    "olist_customers_dataset": "customers",
    "olist_products_dataset": "products",
    "olist_sellers_dataset": "sellers",
    "product_category_name_translation": "category_translation",
    "olist_orders_dataset": "orders",
    "olist_order_items_dataset": "order_items",
    "olist_order_payments_dataset": "payments",
    "olist_order_reviews_dataset": "reviews",
    "olist_geolocation_dataset": "geolocation"
}


# Reset and create database tables
print("Creating database tables...")

with engine.begin() as connection:

    connection.execute(text("DROP TABLE IF EXISTS order_items"))
    connection.execute(text("DROP TABLE IF EXISTS payments"))
    connection.execute(text("DROP TABLE IF EXISTS reviews"))
    connection.execute(text("DROP TABLE IF EXISTS orders"))
    connection.execute(text("DROP TABLE IF EXISTS customers"))
    connection.execute(text("DROP TABLE IF EXISTS products"))
    connection.execute(text("DROP TABLE IF EXISTS sellers"))
    connection.execute(text("DROP TABLE IF EXISTS category_translation"))
    connection.execute(text("DROP TABLE IF EXISTS geolocation"))

    for schema in schemas:
        connection.execute(text(schema))


# Insert CSV data into database
print("\nImporting datasets...\n")

for csv_name in import_order:

    csv_path = DATA_DIR / f"{csv_name}.csv"

    if not csv_path.exists():
        raise FileNotFoundError(f"Missing file: {csv_path}")

    df = pd.read_csv(csv_path)

    sql_table = table_names[csv_name]

    df.to_sql(
        name=sql_table,
        con=engine,
        if_exists="append",
        index=False,
        chunksize=5000
    )

    print(f"Imported {sql_table}: {len(df)} rows")


# Create indexes for frequently joined columns
indexes = [
    "CREATE INDEX idx_orders_customer ON orders(customer_id)",
    "CREATE INDEX idx_items_product ON order_items(product_id)",
    "CREATE INDEX idx_items_seller ON order_items(seller_id)",
    "CREATE INDEX idx_items_order ON order_items(order_id)",
    "CREATE INDEX idx_payments_order ON payments(order_id)",
    "CREATE INDEX idx_reviews_order ON reviews(order_id)"
]

with engine.begin() as connection:

    for index in indexes:
        connection.execute(text(index))


# Verify database
print("\n DATABASE SUMMARY ")

with engine.connect() as connection:

    result = connection.execute(
        text("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            ORDER BY name
        """)
    )

    for row in result:

        table = row[0]

        count = connection.execute(
            text(f"SELECT COUNT(*) FROM {table}")
        ).scalar_one()

        print(f"{table}: {count} rows")


print("\nDatabase created successfully!")
print("Database location:", DB_PATH)
