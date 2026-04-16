"""Check row counts in key tables."""
import os
from pathlib import Path

env_path = Path(__file__).parent / ".env"
if env_path.exists():
    for line in env_path.read_text(encoding='utf-8').splitlines():
        line = line.strip()
        if not line or line.startswith('#') or '=' not in line:
            continue
        k, v = line.split('=', 1)
        os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))

import mysql.connector
conn = mysql.connector.connect(
    host=os.getenv('DB_HOST', 'localhost'),
    user=os.getenv('DB_USER', 'root'),
    password=os.getenv('DB_PASSWORD', ''),
    database=os.getenv('DB_NAME', 'placement_system'),
    charset='utf8mb4', autocommit=True,
)
cur = conn.cursor()
tables = ['students','departments','companies','skills',
          'placement_results','student_academics','student_skills',
          'company_skills','courses','internships']
for t in tables:
    try:
        cur.execute('SELECT COUNT(*) FROM ' + t)
        count = cur.fetchone()[0]
        print(t + ': ' + str(count))
    except Exception as e:
        print(t + ': ERROR - ' + str(e))
cur.close()
conn.close()
