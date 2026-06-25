from database import engine
from sqlalchemy import text

def check_connection():
    try:
        with engine.connect() as conn:
            # This query asks MySQL for its version
            result = conn.execute(text("SELECT VERSION()"))
            version = result.fetchone()
            print(f"✅ Success! Connected to MySQL. Version: {version[0]}")
    except Exception as e:
        print(f"❌ Connection failed: {e}")

if __name__ == "__main__":
    check_connection()