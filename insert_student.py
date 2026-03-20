import os
from pathlib import Path

import mysql.connector


def load_dotenv() -> None:
    dotenv_path = Path(__file__).resolve().parent / ".env"
    if not dotenv_path.exists():
        return
    for raw_line in dotenv_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        os.environ.setdefault(key, value)


load_dotenv()

db_host = os.getenv("DB_HOST", "localhost")
db_user = os.getenv("DB_USER", "root")
db_password = os.getenv("DB_PASSWORD")
db_name = os.getenv("DB_NAME", "placement_system")

if not db_password:
    raise RuntimeError("DB_PASSWORD is not set. Add it to the root .env file.")

conn = mysql.connector.connect(
    host=db_host,
    user=db_user,
    password=db_password,
    database=db_name,
)

cur = conn.cursor()

cur.execute(
    "INSERT INTO students (name, dept, cgpa, email) VALUES (%s,%s,%s,%s)",
    ("Virat", "CSE", 8.4, "virat@gmail.com")
)

conn.commit()
print("Student inserted successfully")

conn.close()
