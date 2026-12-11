"""
init_db.py - Utility to initialize the MySQL database for Cyberbullying Detection
Can be run anytime: python init_db.py
"""

import os
import pymysql
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "Naveetha@2110")
DB_NAME = os.getenv("DB_NAME", "cyberbullying_detection")
DB_PORT = int(os.getenv("DB_PORT", 3306))


def initialize_database():
    print(f"Connecting to MySQL server at {DB_HOST}:{DB_PORT} as {DB_USER}...")
    
    # 1. Connect without selecting database to create DB if needed
    conn = pymysql.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASSWORD,
        port=DB_PORT,
        autocommit=True
    )
    
    with conn.cursor() as cur:
        cur.execute(f"CREATE DATABASE IF NOT EXISTS `{DB_NAME}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;")
        print(f"Database '{DB_NAME}' created/verified.")
    conn.close()

    # 2. Connect directly to the database and execute database.sql
    conn = pymysql.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASSWORD,
        database=DB_NAME,
        port=DB_PORT,
        autocommit=True
    )

    sql_file_path = os.path.join(os.path.dirname(__file__), "database.sql")
    with open(sql_file_path, "r", encoding="utf-8") as f:
        sql_content = f.read()

    # Split statements by semicolon while ignoring comments
    statements = []
    current_stmt = []
    
    for line in sql_content.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("--") or stripped.startswith("/*"):
            continue
        current_stmt.append(line)
        if stripped.endswith(";"):
            stmt_str = "\n".join(current_stmt).strip()
            # remove trailing semicolon
            if stmt_str.endswith(";"):
                stmt_str = stmt_str[:-1].strip()
            if stmt_str:
                statements.append(stmt_str)
            current_stmt = []

    with conn.cursor() as cur:
        executed_count = 0
        for stmt in statements:
            # Skip USE statement since we are already connected to DB_NAME
            if stmt.upper().startswith("USE "):
                continue
            try:
                cur.execute(stmt)
                executed_count += 1
            except Exception as e:
                print(f"Warning executing statement: {stmt[:60]}... -> {e}")

    print(f"Successfully executed {executed_count} statements from database.sql.")
    
    # Verify tables
    with conn.cursor() as cur:
        cur.execute("SHOW TABLES;")
        tables = [row[0] for row in cur.fetchall()]
        print("Existing tables in database:", tables)
        for t in tables:
            cur.execute(f"SELECT COUNT(*) FROM `{t}`;")
            count = cur.fetchone()[0]
            print(f"  - Table '{t}': {count} rows")
            
    conn.close()
    print("\nDatabase initialization completed successfully!")


if __name__ == "__main__":
    initialize_database()
