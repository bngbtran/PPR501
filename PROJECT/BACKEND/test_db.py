import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()

DB_USER = os.getenv("user")
DB_PASSWORD = os.getenv("password")
DB_HOST = os.getenv("host")
DB_PORT = os.getenv("port")
DB_NAME = os.getenv("dbname")
DB_SSLMODE = os.getenv("sslmode")

try:

    conn = psycopg2.connect(
        user=DB_USER,
        password=DB_PASSWORD,
        host=DB_HOST,
        port=DB_PORT,
        database=DB_NAME,
        sslmode=DB_SSLMODE
    )
    
    print("✅ Connected OK")
    conn.close()

except Exception as e:
    print(f"❌ Connection failed: {e}")