from pathlib import Path

from sqlalchemy import create_engine, text

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DB_PATH = PROJECT_ROOT / "products.db"

engine = create_engine(f"sqlite:///{DB_PATH}")

with engine.begin() as connection:
    connection.execute(
        text("INSERT INTO products (title, price, count) VALUES (:title, :price, :count)"),
        [
            {"title": "Keyboard", "price": 49.99, "count": 15},
            {"title": "Mouse", "price": 19.50, "count": 40},
        ],
    )

print("Inserted two products into products table.")
