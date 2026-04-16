"""
migrate_db.py
=============
Applies the complete v2 schema to the `placement_system` database.
Safe to run multiple times — uses CREATE TABLE IF NOT EXISTS.
Does NOT drop any existing tables or data.

Run from:  Placement-Portal/  directory
Usage:     python migrate_db.py
"""

import os
import sys
from pathlib import Path

# Load .env
env_path = Path(__file__).parent / ".env"
if env_path.exists():
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))

import mysql.connector

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_USER = os.getenv("DB_USER", "root")
DB_PASS = os.getenv("DB_PASSWORD", "")
DB_NAME = os.getenv("DB_NAME", "placement_system")
DB_PORT = int(os.getenv("DB_PORT", "3306"))

MIGRATION_SQL = """
-- =============================================
--  V2 MIGRATION: placement_system
--  Adds all missing tables safely.
--  Uses IF NOT EXISTS — no data is dropped.
-- =============================================

-- ── departments ──────────────────────────────
CREATE TABLE IF NOT EXISTS departments (
    dept_id     INT AUTO_INCREMENT PRIMARY KEY,
    dept_name   VARCHAR(100) NOT NULL UNIQUE,
    description TEXT,
    created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ── users ─────────────────────────────────────
CREATE TABLE IF NOT EXISTS users (
    user_id    INT AUTO_INCREMENT PRIMARY KEY,
    name       VARCHAR(100) NOT NULL,
    email      VARCHAR(100) NOT NULL UNIQUE,
    password   VARCHAR(255) NOT NULL,
    role       VARCHAR(20) DEFAULT 'student',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- ── login_logs ────────────────────────────────
CREATE TABLE IF NOT EXISTS login_logs (
    log_id       INT AUTO_INCREMENT PRIMARY KEY,
    user_id      INT NOT NULL,
    login_time   DATETIME,
    logout_time  DATETIME,
    ip_address   VARCHAR(45),
    user_agent   TEXT,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
);

-- ── students ──────────────────────────────────
CREATE TABLE IF NOT EXISTS students (
    student_id   INT AUTO_INCREMENT PRIMARY KEY,
    user_id      INT UNIQUE,
    name         VARCHAR(100) NOT NULL,
    email        VARCHAR(100) NOT NULL UNIQUE,
    phone        VARCHAR(20),
    dept_id      INT,
    roll_number  VARCHAR(30),
    passout_year INT,
    created_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (dept_id) REFERENCES departments(dept_id) ON DELETE SET NULL
);

-- ── student_academics ─────────────────────────
CREATE TABLE IF NOT EXISTS student_academics (
    academic_id         INT AUTO_INCREMENT PRIMARY KEY,
    student_id          INT NOT NULL UNIQUE,
    tenth_percentage    DECIMAL(5,2),
    twelfth_percentage  DECIMAL(5,2),
    cgpa                DECIMAL(4,2),
    backlogs            INT DEFAULT 0,
    created_at          TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE
);

-- ── skills ────────────────────────────────────
CREATE TABLE IF NOT EXISTS skills (
    skill_id   INT AUTO_INCREMENT PRIMARY KEY,
    skill_name VARCHAR(100) NOT NULL UNIQUE,
    category   VARCHAR(50),
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ── student_skills ────────────────────────────
CREATE TABLE IF NOT EXISTS student_skills (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    student_id  INT NOT NULL,
    skill_id    INT NOT NULL,
    proficiency INT DEFAULT 1,
    certified   TINYINT(1) DEFAULT 0,
    created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uq_student_skill (student_id, skill_id),
    FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE,
    FOREIGN KEY (skill_id)   REFERENCES skills(skill_id)   ON DELETE CASCADE
);

-- ── companies ─────────────────────────────────
CREATE TABLE IF NOT EXISTS companies (
    company_id    INT AUTO_INCREMENT PRIMARY KEY,
    company_name  VARCHAR(200) NOT NULL UNIQUE,
    industry      VARCHAR(100),
    website       VARCHAR(200),
    description   TEXT,
    min_cgpa      DECIMAL(4,2) DEFAULT 0.00,
    max_backlogs  INT DEFAULT 0,
    location      VARCHAR(200),
    contact_email VARCHAR(100),
    created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ── company_skills ────────────────────────────
CREATE TABLE IF NOT EXISTS company_skills (
    id             INT AUTO_INCREMENT PRIMARY KEY,
    company_id     INT NOT NULL,
    skill_id       INT NOT NULL,
    required_level INT DEFAULT 1,
    created_at     TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uq_company_skill (company_id, skill_id),
    FOREIGN KEY (company_id) REFERENCES companies(company_id) ON DELETE CASCADE,
    FOREIGN KEY (skill_id)   REFERENCES skills(skill_id)     ON DELETE CASCADE
);

-- ── courses ───────────────────────────────────
CREATE TABLE IF NOT EXISTS courses (
    course_id   INT AUTO_INCREMENT PRIMARY KEY,
    course_name VARCHAR(200) NOT NULL,
    course_code VARCHAR(20) UNIQUE,
    description TEXT,
    credits     INT DEFAULT 3,
    duration    INT,
    created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ── student_courses ───────────────────────────
CREATE TABLE IF NOT EXISTS student_courses (
    enrollment_id   INT AUTO_INCREMENT PRIMARY KEY,
    student_id      INT NOT NULL,
    course_id       INT NOT NULL,
    enrollment_date DATE,
    completion_date DATE,
    grade           VARCHAR(5),
    status          VARCHAR(20) DEFAULT 'enrolled',
    created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uq_student_course (student_id, course_id),
    FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE,
    FOREIGN KEY (course_id)  REFERENCES courses(course_id)  ON DELETE CASCADE
);

-- ── internships ───────────────────────────────
CREATE TABLE IF NOT EXISTS internships (
    internship_id INT AUTO_INCREMENT PRIMARY KEY,
    title         VARCHAR(200) NOT NULL,
    company       VARCHAR(200) NOT NULL,
    student_id    INT NOT NULL,
    duration      INT,
    stipend       DECIMAL(10,2),
    start_date    DATE,
    end_date      DATE,
    description   TEXT,
    status        VARCHAR(20) DEFAULT 'ongoing',
    created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE
);

-- ── placement_results ─────────────────────────
CREATE TABLE IF NOT EXISTS placement_results (
    result_id    INT AUTO_INCREMENT PRIMARY KEY,
    student_id   INT NOT NULL,
    company_id   INT NOT NULL,
    position     VARCHAR(100),
    salary       DECIMAL(12,2),
    location     VARCHAR(200),
    offer_date   DATE,
    joining_date DATE,
    status       VARCHAR(20) DEFAULT 'pending',
    created_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES students(student_id)  ON DELETE CASCADE,
    FOREIGN KEY (company_id) REFERENCES companies(company_id) ON DELETE CASCADE
);

-- ── placement_status ──────────────────────────
CREATE TABLE IF NOT EXISTS placement_status (
    status_id      INT AUTO_INCREMENT PRIMARY KEY,
    student_id     INT NOT NULL,
    company_id     INT NOT NULL,
    application_date DATE,
    interview_date DATE,
    interview_round VARCHAR(50),
    current_status VARCHAR(50) DEFAULT 'applied',
    feedback       TEXT,
    created_at     TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES students(student_id)  ON DELETE CASCADE,
    FOREIGN KEY (company_id) REFERENCES companies(company_id) ON DELETE CASCADE
);

-- ── skill_tests ───────────────────────────────
CREATE TABLE IF NOT EXISTS skill_tests (
    test_id     INT AUTO_INCREMENT PRIMARY KEY,
    test_name   VARCHAR(200) NOT NULL,
    skill_id    INT NOT NULL,
    total_marks INT DEFAULT 100,
    duration    INT DEFAULT 60,
    description TEXT,
    created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (skill_id) REFERENCES skills(skill_id) ON DELETE CASCADE
);

-- ── student_test_results ──────────────────────
CREATE TABLE IF NOT EXISTS student_test_results (
    result_id      INT AUTO_INCREMENT PRIMARY KEY,
    student_id     INT NOT NULL,
    test_id        INT NOT NULL,
    score          DECIMAL(6,2),
    test_date      DATETIME DEFAULT CURRENT_TIMESTAMP,
    attempt_number INT DEFAULT 1,
    status         VARCHAR(20) DEFAULT 'completed',
    FOREIGN KEY (student_id) REFERENCES students(student_id)  ON DELETE CASCADE,
    FOREIGN KEY (test_id)    REFERENCES skill_tests(test_id)  ON DELETE CASCADE
);

-- ── resumes ───────────────────────────────────
CREATE TABLE IF NOT EXISTS resumes (
    resume_id   INT AUTO_INCREMENT PRIMARY KEY,
    student_id  INT NOT NULL UNIQUE,
    filename    VARCHAR(255) NOT NULL,
    upload_date DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE
);
"""


def main():
    print("=" * 60)
    print("  Placement System — DB Migration (v2 schema)")
    print(f"  Target DB : {DB_NAME}  @  {DB_HOST}:{DB_PORT}")
    print("=" * 60)

    try:
        conn = mysql.connector.connect(
            host=DB_HOST, user=DB_USER, password=DB_PASS,
            database=DB_NAME, port=DB_PORT,
            charset="utf8mb4", autocommit=True,
        )
        print("  ✓ Connected to MySQL\n")
    except Exception as e:
        print(f"  ✗ Connection failed: {e}")
        sys.exit(1)

    cur = conn.cursor()

    # Run statements one by one for clear reporting
    statements = [s.strip() for s in MIGRATION_SQL.split(";") if s.strip()]
    created = 0
    skipped = 0
    errors  = 0

    for stmt in statements:
        if not stmt or stmt.startswith("--"):
            continue
        try:
            cur.execute(stmt)
            # Extract table name for logging
            table = ""
            for word in stmt.split():
                if word.upper() in ("EXISTS", "TABLE"):
                    continue
                if word.upper() not in ("CREATE", "IF", "NOT"):
                    table = word.strip("`")
                    break
            print(f"  ✓ {table}")
            created += 1
        except mysql.connector.Error as e:
            if e.errno == 1050:   # Table already exists (shouldn't happen with IF NOT EXISTS)
                skipped += 1
            else:
                print(f"  ✗ Error ({e.errno}): {e.msg}")
                print(f"     SQL: {stmt[:80]}...")
                errors += 1

    cur.close()

    # ── Verify all tables exist ──────────────────────────────────────────────
    cur = conn.cursor()
    cur.execute("SHOW TABLES")
    existing_tables = [row[0] for row in cur.fetchall()]
    cur.close()
    conn.close()

    print("\n  Tables now in database:")
    required = [
        "departments", "users", "login_logs", "students", "student_academics",
        "skills", "student_skills", "companies", "company_skills",
        "courses", "student_courses", "internships", "placement_results",
        "placement_status", "skill_tests", "student_test_results", "resumes"
    ]
    all_ok = True
    for t in required:
        exists = t in existing_tables
        mark = "✓" if exists else "✗ MISSING"
        if not exists:
            all_ok = False
        print(f"    {mark}  {t}")

    print()
    if all_ok:
        print("  ✅ Migration complete — all tables ready!")
    else:
        print("  ⚠ Some tables are still missing — check errors above.")
    print("=" * 60)


if __name__ == "__main__":
    main()
