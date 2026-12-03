
import mysql.connector
import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env from the main ShopSphere folder
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


def get_db_connection():
    connection = mysql.connector.connect(
        host="127.0.0.1",
        port=3306,
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )
    return connection


if __name__ == "__main__":
    try:
        connection = get_db_connection()
        print("MySQL Database Connected Successfully!")
        connection.close()

    except Exception as e:
        print("Database Connection Failed:", e)
