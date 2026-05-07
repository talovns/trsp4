from __future__ import annotations

import os
import sqlite3
from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, inspect, text

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DB_PATH = PROJECT_ROOT / "products.db"
ALEMBIC_INI = PROJECT_ROOT / "alembic.ini"


def alembic_config() -> Config:
    cfg = Config(str(ALEMBIC_INI))
    cfg.set_main_option("script_location", str(PROJECT_ROOT / "migrations"))
    cfg.set_main_option("sqlalchemy.url", f"sqlite:///{DB_PATH}")
    return cfg


def print_schema(label: str) -> None:
    engine = create_engine(f"sqlite:///{DB_PATH}")
    inspector = inspect(engine)
    columns = inspector.get_columns("products")
    print(f"\n{label}")
    for column in columns:
        print(
            f"- {column['name']}: {column['type']}, "
            f"nullable={column['nullable']}, default={column['default']}"
        )


def print_rows(label: str) -> None:
    engine = create_engine(f"sqlite:///{DB_PATH}")
    with engine.connect() as connection:
        rows = connection.execute(text("SELECT * FROM products ORDER BY id")).mappings().all()
    print(f"\n{label}")
    for row in rows:
        print(dict(row))


def main() -> None:
    os.chdir(PROJECT_ROOT)
    if DB_PATH.exists():
        DB_PATH.unlink()

    cfg = alembic_config()

    print("1) Applying initial migration: 001_create_products")
    command.upgrade(cfg, "001_create_products")
    print_schema("Products table after initial migration:")

    print("\n2) Inserting two products before description column exists")
    with sqlite3.connect(DB_PATH) as connection:
        connection.execute(
            "INSERT INTO products (title, price, count) VALUES (?, ?, ?)",
            ("Keyboard", 49.99, 15),
        )
        connection.execute(
            "INSERT INTO products (title, price, count) VALUES (?, ?, ?)",
            ("Mouse", 19.50, 40),
        )
        connection.commit()
    print_rows("Rows after seeding:")

    print("\n3) Applying second migration: 002_add_product_description")
    command.upgrade(cfg, "head")
    print_schema("Products table after second migration:")
    print_rows("Rows after second migration:")

    print("\nDone. Existing rows received description='No description'.")


if __name__ == "__main__":
    main()
