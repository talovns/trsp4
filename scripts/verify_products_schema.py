from pathlib import Path

from sqlalchemy import create_engine, inspect, text

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DB_PATH = PROJECT_ROOT / "products.db"

engine = create_engine(f"sqlite:///{DB_PATH}")
inspector = inspect(engine)
columns = inspector.get_columns("products")
column_names = [column["name"] for column in columns]

print("Columns:", column_names)
assert "description" in column_names, "description column was not found"

description_column = next(column for column in columns if column["name"] == "description")
assert description_column["nullable"] is False, "description should be NOT NULL"

with engine.connect() as connection:
    rows = connection.execute(text("SELECT * FROM products ORDER BY id")).mappings().all()

print("Rows:")
for row in rows:
    print(dict(row))

print("Schema verification passed.")
