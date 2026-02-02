# database.py
import os
import mysql.connector
from dotenv import load_dotenv

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ENV_PATH = os.path.join(BASE_DIR, ".env")

load_dotenv(ENV_PATH)  # 🔒 ล็อก path ชัดเจน

def get_db_connection():
    host = os.getenv("DB_HOST")
    user = os.getenv("DB_USER")
    password = os.getenv("DB_PASSWORD")
    dbname = os.getenv("DB_NAME")

    print("[DB]",
          "host=", host,
          "user=", user,
          "db=", dbname,
          "pw_set=", bool(password))

    if not all([host, user, password, dbname]):
        raise RuntimeError("❌ Missing DB environment variables")

    return mysql.connector.connect(
        host=host,
        user=user,
        password=password,
        database=dbname,
        autocommit=True,
    )
