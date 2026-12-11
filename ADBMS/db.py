"""
db.py - MySQL Database Connection and Helper Functions
Handles connection pooling, transactions, and parameter-safe query execution.
"""

import os
import pymysql
from pymysql.cursors import DictCursor
from dotenv import load_dotenv

load_dotenv()

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", 3306))
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "Naveetha@2110")
DB_NAME = os.getenv("DB_NAME", "cyberbullying_detection")


def get_db_connection():
    """
    Establishes and returns a connection to the MySQL database.
    Uses DictCursor so query results can be accessed like Python dictionaries.
    """
    try:
        connection = pymysql.connect(
            host=DB_HOST,
            port=DB_PORT,
            user=DB_USER,
            password=DB_PASSWORD,
            database=DB_NAME,
            cursorclass=DictCursor,
            autocommit=False,  # Transactions managed manually for data integrity
            charset="utf8mb4"
        )
        return connection
    except pymysql.MySQLError as e:
        print(f"[Database Connection Error]: {e}")
        raise e


def test_connection():
    """Tests whether the database server is reachable."""
    try:
        conn = get_db_connection()
        with conn.cursor() as cur:
            cur.execute("SELECT 1 AS test;")
            result = cur.fetchone()
        conn.close()
        return True, "Database connection successful"
    except Exception as e:
        return False, str(e)


if __name__ == "__main__":
    status, msg = test_connection()
    print("Database Test:", "SUCCESS" if status else "FAILED", "-", msg)
