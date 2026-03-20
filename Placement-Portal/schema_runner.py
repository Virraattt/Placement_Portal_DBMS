import mysql.connector
import os
from config import load_dotenv

load_dotenv()

with open('sql/01_schema.sql', 'r') as f:
    sql_script = f.read()

# Connect to mysql server without specifying DB, since the script creates it
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password=os.getenv("DB_PASSWORD", "change-me")
)
cursor = conn.cursor()

# Split statements by semicolon and execute them
# Removing comments to avoid parse errors
lines = sql_script.split('\n')
clean_sql = []
for line in lines:
    if not line.strip().startswith('--'):
        clean_sql.append(line)

statements = ' '.join(clean_sql).split(';')

for statement in statements:
    if statement.strip():
        try:
            cursor.execute(statement)
            print(f"Executed: {statement[:50]}...")
        except Exception as e:
            print(f"Error executing statement {statement[:50]}: {e}")

conn.commit()
cursor.close()
conn.close()
print("Schema generated successfully!")
