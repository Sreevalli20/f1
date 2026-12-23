"""Initialize the SQLite database from sql/schema.sql."""
from src.database.connection import init_db

if __name__ == "__main__":
    print(f"Database ready: {init_db()}")
