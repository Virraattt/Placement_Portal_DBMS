"""Create the 3 still-missing tables in placement_system."""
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
    port=int(os.getenv('DB_PORT', '3306')),
    charset='utf8mb4',
    autocommit=True,
)
cur = conn.cursor()

tables_sql = [
    ("student_academics", """
        CREATE TABLE IF NOT EXISTS student_academics (
            academic_id         INT AUTO_INCREMENT PRIMARY KEY,
            student_id          INT NOT NULL UNIQUE,
            tenth_percentage    DECIMAL(5,2),
            twelfth_percentage  DECIMAL(5,2),
            cgpa                DECIMAL(4,2),
            backlogs            INT DEFAULT 0,
            created_at          TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE
        )
    """),
    ("skill_tests", """
        CREATE TABLE IF NOT EXISTS skill_tests (
            test_id     INT AUTO_INCREMENT PRIMARY KEY,
            test_name   VARCHAR(200) NOT NULL,
            skill_id    INT NOT NULL,
            total_marks INT DEFAULT 100,
            duration    INT DEFAULT 60,
            description TEXT,
            created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (skill_id) REFERENCES skills(skill_id) ON DELETE CASCADE
        )
    """),
    ("student_test_results", """
        CREATE TABLE IF NOT EXISTS student_test_results (
            result_id      INT AUTO_INCREMENT PRIMARY KEY,
            student_id     INT NOT NULL,
            test_id        INT NOT NULL,
            score          DECIMAL(6,2),
            test_date      DATETIME DEFAULT CURRENT_TIMESTAMP,
            attempt_number INT DEFAULT 1,
            status         VARCHAR(20) DEFAULT 'completed',
            FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE,
            FOREIGN KEY (test_id)    REFERENCES skill_tests(test_id) ON DELETE CASCADE
        )
    """),
    ("resumes", """
        CREATE TABLE IF NOT EXISTS resumes (
            resume_id   INT AUTO_INCREMENT PRIMARY KEY,
            student_id  INT NOT NULL UNIQUE,
            filename    VARCHAR(255) NOT NULL,
            upload_date DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE
        )
    """),
]

print("Creating missing tables...")
for tname, sql in tables_sql:
    try:
        cur.execute(sql)
        print("  OK: " + tname)
    except Exception as e:
        print("  ERROR " + tname + ": " + str(e))

# Verify all required tables
required = [
    "departments", "users", "login_logs", "students", "student_academics",
    "skills", "student_skills", "companies", "company_skills",
    "courses", "student_courses", "internships", "placement_results",
    "placement_status", "skill_tests", "student_test_results", "resumes"
]

cur.execute("SHOW TABLES")
existing = [r[0] for r in cur.fetchall()]
cur.close()
conn.close()

print("\nFinal table check:")
all_ok = True
for t in required:
    status = "OK" if t in existing else "MISSING"
    if status == "MISSING":
        all_ok = False
    print("  [%s] %s" % (status, t))

if all_ok:
    print("\nAll tables created successfully!")
else:
    print("\nWARNING: Some tables are still missing!")
