"""
generate_mock_data.py
=====================
Inserts realistic mock data into the Campus Placement System database.
Run from: Placement-Portal/  directory

Usage:
    python generate_mock_data.py
    python generate_mock_data.py --students 5000

Safe to run multiple times (uses ON DUPLICATE KEY UPDATE / INSERT IGNORE).
"""

import sys
import random
import argparse
from pathlib import Path

# â”€â”€ Load .env from same directory â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
def load_env():
    env_path = Path(__file__).parent / ".env"
    if env_path.exists():
        for line in env_path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            import os
            os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))

load_env()

import os
import mysql.connector # type: ignore
from mysql.connector import Error # type: ignore

# â”€â”€ DB Connection â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
def get_connection():
    return mysql.connector.connect(
        host     = os.getenv("DB_HOST",     "localhost"),
        user     = os.getenv("DB_USER",     "root"),
        password = os.getenv("DB_PASSWORD", ""),
        database = os.getenv("DB_NAME",     "placement_system"),
        port     = int(os.getenv("DB_PORT", "3306")),
        charset  = "utf8mb4",
        autocommit = False,
    )


# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
#  SEED DATA
# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•

DEPARTMENTS = [
    "Computer Science & Engineering",
    "Electronics & Communication Engineering",
    "Mechanical Engineering",
    "Civil Engineering",
    "Information Technology",
    "Electrical Engineering",
    "Data Science",
    "Artificial Intelligence & ML",
]

SKILLS = [
    ("Python",           "Programming"),
    ("Java",             "Programming"),
    ("C++",              "Programming"),
    ("JavaScript",       "Programming"),
    ("React",            "Frontend"),
    ("Node.js",          "Backend"),
    ("SQL",              "Database"),
    ("MySQL",            "Database"),
    ("MongoDB",          "Database"),
    ("Machine Learning", "AI/ML"),
    ("Deep Learning",    "AI/ML"),
    ("Data Analysis",    "Analytics"),
    ("Cloud Computing",  "Infrastructure"),
    ("Docker",           "DevOps"),
    ("Git",              "Tools"),
    ("Communication",    "Soft Skills"),
    ("Problem Solving",  "Soft Skills"),
    ("Teamwork",         "Soft Skills"),
    ("HTML/CSS",         "Frontend"),
    ("Flask",            "Backend"),
]

COMPANIES = [
    ("Google",          8.5, "Technology",   "Bangalore",  "careers@google.com"),
    ("Microsoft",       8.0, "Technology",   "Hyderabad",  "careers@microsoft.com"),
    ("Amazon",          7.5, "E-commerce",   "Delhi",      "careers@amazon.com"),
    ("TCS",             6.5, "IT Services",  "Mumbai",     "hr@tcs.com"),
    ("Infosys",         6.0, "IT Services",  "Pune",       "hr@infosys.com"),
    ("Wipro",           6.0, "IT Services",  "Bangalore",  "hr@wipro.com"),
    ("Accenture",       6.0, "Consulting",   "Bangalore",  "hr@accenture.com"),
    ("IBM",             7.0, "Technology",   "Bangalore",  "hr@ibm.com"),
    ("Oracle",          7.5, "Technology",   "Hyderabad",  "hr@oracle.com"),
    ("Cognizant",       6.5, "IT Services",  "Chennai",    "hr@cognizant.com"),
    ("HCL",             6.0, "IT Services",  "Noida",      "hr@hcl.com"),
    ("Capgemini",       6.5, "Consulting",   "Mumbai",     "hr@capgemini.com"),
    ("Deloitte",        7.0, "Consulting",   "Bangalore",  "hr@deloitte.com"),
    ("SAP",             7.5, "Software",     "Bangalore",  "hr@sap.com"),
    ("Startup Hub",     5.5, "Startup",      "Remote",     "hr@startuphub.com"),
]

FIRST_NAMES = [
    "Aarav", "Aditya", "Ananya", "Arjun", "Ayaan", "Diya", "Ishaan", "Kavya",
    "Krish", "Meera", "Nisha", "Priya", "Rahul", "Rohan", "Sahil", "Sanya",
    "Shruti", "Tanvi", "Virat", "Zara", "Abhinav", "Akash", "Bhavya", "Chirag",
    "Deepa", "Gaurav", "Harsha", "Isha", "Jay", "Keerthi", "Lavanya", "Manish",
    "Navya", "Om", "Pallavi", "Qadri", "Riya", "Suresh", "Trisha", "Utkarsh",
]

LAST_NAMES = [
    "Sharma", "Kumar", "Singh", "Verma", "Gupta", "Patel", "Nair", "Reddy",
    "Iyer", "Joshi", "Mehta", "Shah", "Chopra", "Malhotra", "Banerjee", "Das",
    "Bose", "Ghosh", "Roy", "Mukherjee", "Pillai", "Menon", "Krishnan", "Agarwal",
]

STATUSES = ["pending", "accepted", "rejected", "joined"]
POSITIONS = [
    "Software Engineer", "Data Analyst", "Business Analyst", "Systems Engineer",
    "DevOps Engineer", "ML Engineer", "Frontend Developer", "Backend Developer",
    "Full Stack Developer", "Cloud Engineer",
]


# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
#  HELPERS
# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•

def batch_insert(cursor, query, rows, batch=500):
    """Execute parameterised inserts in batches."""
    for i in range(0, len(rows), batch):
        cursor.executemany(query, rows[i:i+batch])


# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
#  MAIN
# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•

def main(num_students=1000):
    print("=" * 60)
    print("  Campus Placement â€” Mock Data Generator")
    print(f"  Target: {num_students} students")
    print("=" * 60)

    conn = get_connection()
    cur  = conn.cursor()

    # â”€â”€ 1. Departments â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
    print("\n[1/7] Inserting departmentsâ€¦")
    for dept in DEPARTMENTS:
        cur.execute("""
            INSERT INTO departments (dept_name)
            VALUES (%s)
            ON DUPLICATE KEY UPDATE dept_name = dept_name
        """, (dept,))
    conn.commit()
    cur.execute("SELECT dept_id FROM departments ORDER BY dept_id")
    dept_ids = [row[0] for row in cur.fetchall()]
    print(f"      âœ“ {len(dept_ids)} departments ready.")

    # â”€â”€ 2. Skills â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
    print("[2/7] Inserting skillsâ€¦")
    for skill_name, category in SKILLS:
        cur.execute("""
            INSERT IGNORE INTO skills (skill_name)
            VALUES (%s)
        """, (skill_name,))
    conn.commit()
    cur.execute("SELECT skill_id FROM skills ORDER BY skill_id")
    skill_ids = [row[0] for row in cur.fetchall()]
    print(f"      âœ“ {len(skill_ids)} skills ready.")

    # â”€â”€ 3. Companies â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
    print("[3/7] Inserting companiesâ€¦")
    for co_name, min_cgpa, industry, location, email in COMPANIES:
        cur.execute("""
            INSERT IGNORE INTO companies (company_name, min_cgpa)
            VALUES (%s, %s)
        """, (co_name, min_cgpa))
    conn.commit()
    cur.execute("SELECT company_id FROM companies ORDER BY company_id")
    company_ids = [row[0] for row in cur.fetchall()]
    print(f"      âœ“ {len(company_ids)} companies ready.")

    # â”€â”€ 3b. Company skills â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
    print("[3b/7] Assigning skills to companiesâ€¦")
    for co_id in company_ids:
        for sk_id in random.sample(skill_ids, min(5, len(skill_ids))):
            cur.execute("""
                INSERT IGNORE INTO company_skills (company_id, skill_id)
                VALUES (%s, %s)
            """, (co_id, sk_id))
    conn.commit()
    print("      âœ“ Company skills assigned.")

    # â”€â”€ 4. Students â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
    print(f"[4/7] Inserting {num_students} studentsâ€¦")
    student_rows = []
    seen_emails  = set()

    for i in range(num_students):
        fname     = random.choice(FIRST_NAMES)
        lname     = random.choice(LAST_NAMES)
        name      = f"{fname} {lname}"
        email     = f"{fname.lower()}{lname.lower()}{i:04d}@srmist.edu.in"
        # ensure uniqueness
        while email in seen_emails:
            email = f"{fname.lower()}{lname.lower()}{i:04d}x@srmist.edu.in"
        seen_emails.add(email)
        dept_id   = random.choice(dept_ids)
        cgpa      = round(random.uniform(5.0, 10.0), 2)
        student_rows.append((name, cgpa, email, dept_id))

    batch_insert(cur, """
        INSERT IGNORE INTO students (name, cgpa, email, dept_id)
        VALUES (%s, %s, %s, %s)
    """, student_rows)
    conn.commit()

    cur.execute("SELECT student_id FROM students ORDER BY student_id DESC LIMIT %s", (num_students + 500,))
    all_student_ids = [int(row[0]) for row in cur.fetchall()] # type: ignore
    print(f"      âœ“ Inserted {len(student_rows)} students.")

    # Progress checkpoints
    for checkpoint in [100, 500, 1000]:
        if num_students >= checkpoint:
            print(f"      [OK] inserted {checkpoint} students milestone")

    # â”€â”€ 5. Skipped Student academics (Merged into students table) â”€â”€â”€â”€â”€â”€

    # â”€â”€ 6. Student skills â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
    print("[6/7] Inserting student_skillsâ€¦")
    sk_rows = []
    for sid in all_student_ids[:num_students]: # type: ignore
        num_skills = random.randint(2, 5)
        for sk_id in random.sample(skill_ids, min(num_skills, len(skill_ids))):
            sk_rows.append((sid, sk_id, random.randint(1, 5)))
    batch_insert(cur, """
        INSERT IGNORE INTO student_skills (student_id, skill_id, proficiency)
        VALUES (%s, %s, %s)
    """, sk_rows)
    conn.commit()
    print(f"      âœ“ {len(sk_rows)} student skill records inserted.")

    # â”€â”€ 7. Placement results (40% of students) â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
    print("[7/7] Inserting placement_results for ~40% of studentsâ€¦")
    placed_ids   = random.sample(all_student_ids[:num_students], # type: ignore
                                 k=int(num_students * 0.4))
    pl_rows = []
    for sid in placed_ids:
        co_id    = random.choice(company_ids)
        position = random.choice(POSITIONS)
        status   = random.choices(STATUSES, weights=[5, 50, 30, 15])[0]
        # In schema: result_id, student_id, company_id, rank_no, status
        rank_no  = random.randint(1, 100)
        pl_rows.append((sid, co_id, rank_no, status))
    batch_insert(cur, """
        INSERT IGNORE INTO placement_results (student_id, company_id, rank_no, status)
        VALUES (%s, %s, %s, %s)
    """, pl_rows)
    conn.commit()
    print(f"      âœ“ {len(pl_rows)} placement records inserted.")

    # â”€â”€ Final summary â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
    cur.execute("SELECT COUNT(*) FROM students")
    total_students = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM placement_results")
    total_placed = cur.fetchone()[0]

    cur.close()
    conn.close()

    print("\n" + "=" * 60)
    print("  Mock data generation completed!")
    print(f"  Total students in DB : {total_students}")
    print(f"  Total placements     : {total_placed}")
    print(f"  Departments          : {len(DEPARTMENTS)}")
    print(f"  Companies            : {len(COMPANIES)}")
    print(f"  Skills               : {len(SKILLS)}")
    print("=" * 60)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate mock placement data")
    parser.add_argument("--students", type=int, default=1000,
                        help="Number of students to insert (default: 1000)")
    args = parser.parse_args()
    main(num_students=args.students)

