import mysql.connector, os, pathlib
from dotenv import load_dotenv
load_dotenv('.env')

conn = mysql.connector.connect(
    host=os.getenv('DB_HOST','localhost'),
    user=os.getenv('DB_USER','root'),
    password=os.getenv('DB_PASSWORD',''),
    database=os.getenv('DB_NAME','placement_system'),
    port=3306
)
cur = conn.cursor()
cur.execute("DESCRIBE student_test_results")
with open('out3.txt', 'w', encoding='utf-8') as f:
    for r in cur.fetchall():
        f.write(str(r) + '\n')
