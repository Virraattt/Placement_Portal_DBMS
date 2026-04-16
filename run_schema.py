import os
import mysql.connector
from config import load_dotenv, config

load_dotenv()

db_host = os.getenv("DB_HOST", "localhost")
db_user = os.getenv("DB_USER", "root")
db_password = os.getenv("DB_PASSWORD", "change-me")
db_name = os.getenv("DB_NAME", "placement_system")
db_port = int(os.getenv("DB_PORT", "3306"))

print(f"Connecting to MySQL at {db_host}...")
try:
    conn = mysql.connector.connect(
        host=db_host,
        user=db_user,
        password=db_password,
        port=db_port
    )
    cursor = conn.cursor()
    
    cursor.execute("SET FOREIGN_KEY_CHECKS = 0;")
    
    with open(os.path.join('sql', '01_schema.sql'), 'r') as f:
        sql_commands = f.read()

    print("Executing new schema and dropping unwanted tables...")
    
    # Split the commands by semicolon and execute them one by one
    commands = sql_commands.split(';')
    for cmd in commands:
        cmd = cmd.strip()
        if cmd:
            cursor.execute(cmd)
        
    cursor.execute("SET FOREIGN_KEY_CHECKS = 1;")
    conn.commit()
    
    print("Successfully reset the database to match the new 15-table plural schema!")
    
except Exception as e:
    print(f"Error executing schema: {e}")
finally:
    if 'cursor' in locals():
        cursor.close()
    if 'conn' in locals() and conn.is_connected():
        conn.close()
