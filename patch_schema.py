import os
import mysql.connector
from config import load_dotenv

load_dotenv()

conn = mysql.connector.connect(
    host=os.getenv("DB_HOST", "localhost"),
    user=os.getenv("DB_USER", "root"),
    password=os.getenv("DB_PASSWORD", "change-me"),
    database=os.getenv("DB_NAME", "placement_system"),
    port=int(os.getenv("DB_PORT", "3306"))
)

cursor = conn.cursor()

patches = [
    "ALTER TABLE companies ADD COLUMN industry VARCHAR(100);",
    "ALTER TABLE companies ADD COLUMN location VARCHAR(100);",
    "ALTER TABLE companies ADD COLUMN contact_email VARCHAR(100);",
    "ALTER TABLE companies ADD COLUMN description TEXT;",
    "ALTER TABLE skills ADD COLUMN category VARCHAR(50);",
    "ALTER TABLE company_skills ADD COLUMN required_level INT DEFAULT 1;",
    "ALTER TABLE students ADD COLUMN phone VARCHAR(20);",
    "ALTER TABLE students ADD COLUMN roll_number VARCHAR(20);",
    "ALTER TABLE students ADD COLUMN passout_year INT;",
]

for p in patches:
    try:
        if not p.startswith("--"):
            cursor.execute(p)
    except Exception as e:
        print(e)
        pass

conn.commit()
conn.close()
