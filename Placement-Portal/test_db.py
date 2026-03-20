import os
import mysql.connector

from config import load_dotenv

load_dotenv()

db_user = os.getenv("DB_USER", "root")
db_host = os.getenv("DB_HOST", "localhost")
db_password = os.getenv("DB_PASSWORD")

if not db_password:
    raise RuntimeError(
        "DB_PASSWORD is not set. Create `Placement-Portal/.env` (ignored by git) "
        "or export DB_PASSWORD before running test_db.py."
    )

conn = mysql.connector.connect(
    user=db_user,
    password=db_password,
    host=db_host,
)

try:
    print(f"Connected to MySQL successfully on {db_host} as {db_user}!")
finally:
    conn.close()
