"""
Seed missing data using ACTUAL DB schema columns.
Run: python seed_missing_data.py
"""
import mysql.connector, random, os, pathlib
from datetime import date, timedelta

# ── DB Connection ─────────────────────────────────────────────────────────────
env_path = pathlib.Path(__file__).parent / ".env"
if env_path.exists():
    for line in env_path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))

conn = mysql.connector.connect(
    host     = os.getenv("DB_HOST", "localhost"),
    user     = os.getenv("DB_USER", "root"),
    password = os.getenv("DB_PASSWORD", ""),
    database = os.getenv("DB_NAME", "placement_system"),
    port     = int(os.getenv("DB_PORT", "3306")),
    charset  = "utf8mb4",
)
cur = conn.cursor(dictionary=True)
print("✅ Connected:", conn.database)

def rand_date(y1=2023, y2=2025):
    s = date(y1, 1, 1); e = date(y2, 12, 31)
    return s + timedelta(days=random.randint(0, (e - s).days))

# ── Fetch base data ───────────────────────────────────────────────────────────
cur.execute("SELECT student_id FROM students ORDER BY student_id LIMIT 500")
student_ids = [r['student_id'] for r in cur.fetchall()]

cur.execute("SELECT company_id FROM companies")
company_ids = [r['company_id'] for r in cur.fetchall()]

# ── 1. SKILLS ─────────────────────────────────────────────────────────────────
skills_data = [
    ("Python","Programming"),("Java","Programming"),("C++","Programming"),
    ("JavaScript","Programming"),("React","Web Development"),("Node.js","Web Development"),
    ("HTML/CSS","Web Development"),("SQL","Database"),("MySQL","Database"),
    ("MongoDB","Database"),("Machine Learning","AI/ML"),("Data Science","AI/ML"),
    ("Deep Learning","AI/ML"),("Data Structures","Computer Science"),
    ("Algorithms","Computer Science"),("Operating Systems","Computer Science"),
    ("Computer Networks","Computer Science"),("Cloud Computing","DevOps"),
    ("Docker","DevOps"),("Git","Tools"),("Linux","Tools"),
    ("Communication","Soft Skills"),("Problem Solving","Soft Skills"),
    ("Teamwork","Soft Skills"),("Leadership","Soft Skills"),
]
cur.execute("SELECT skill_name FROM skills")
existing = {r['skill_name'] for r in cur.fetchall()}
n = 0
for name, cat in skills_data:
    if name not in existing:
        cur.execute("INSERT INTO skills (skill_name,category) VALUES (%s,%s)", (name,cat))
        n += 1
conn.commit(); print(f"✅ Skills: +{n}")

cur.execute("SELECT skill_id FROM skills")
skill_ids = [r['skill_id'] for r in cur.fetchall()]

# ── 2. STUDENT SKILLS ─────────────────────────────────────────────────────────
cur.execute("SELECT student_id,skill_id FROM student_skills")
ex_ss = {(r['student_id'],r['skill_id']) for r in cur.fetchall()}
n = 0
for sid in student_ids:
    for skid in random.sample(skill_ids, min(random.randint(3,7), len(skill_ids))):
        if (sid,skid) not in ex_ss:
            cur.execute("INSERT INTO student_skills(student_id,skill_id,proficiency) VALUES(%s,%s,%s)",
                        (sid, skid, random.randint(1,5)))
            ex_ss.add((sid,skid)); n += 1
conn.commit(); print(f"✅ Student Skills: +{n}")

# ── 3. COURSES ────────────────────────────────────────────────────────────────
courses_data = [
    ("Data Structures & Algorithms","CS201",4,16,"Core programming and problem solving"),
    ("Database Management Systems","CS301",4,16,"SQL, NoSQL, and database design"),
    ("Web Development","CS302",3,12,"HTML, CSS, JS, Flask/Django"),
    ("Machine Learning","CS401",4,16,"Supervised and unsupervised learning"),
    ("Operating Systems","CS303",4,16,"Process management, memory, I/O"),
    ("Computer Networks","CS304",3,12,"TCP/IP, routing, protocols"),
    ("Software Engineering","CS305",3,12,"SDLC, Agile, testing methodologies"),
    ("Artificial Intelligence","CS402",4,16,"Search, logic, AI agents"),
    ("Cloud Computing","CS501",3,12,"AWS, Azure, GCP fundamentals"),
    ("Cyber Security","CS502",3,12,"Cryptography and network security"),
    ("Data Science","CS403",4,16,"EDA, visualization, modeling"),
    ("Mobile App Development","CS306",3,12,"Android and iOS development"),
]
cur.execute("SELECT course_code FROM courses")
ex_c = {r['course_code'] for r in cur.fetchall() if r['course_code']}
n = 0
for cname,code,credits,dur,desc in courses_data:
    if code not in ex_c:
        cur.execute("INSERT INTO courses(course_name,course_code,credits,duration,description) VALUES(%s,%s,%s,%s,%s)",
                    (cname,code,credits,dur,desc)); n += 1
conn.commit(); print(f"✅ Courses: +{n}")

cur.execute("SELECT course_id FROM courses")
course_ids = [r['course_id'] for r in cur.fetchall()]

# ── 4. STUDENT COURSES ────────────────────────────────────────────────────────
cur.execute("SELECT student_id,course_id FROM student_courses")
ex_sc = {(r['student_id'],r['course_id']) for r in cur.fetchall()}
grades = ['A+','A','B+','B','C','D']
n = 0
for sid in student_ids[:300]:
    for cid in random.sample(course_ids, min(random.randint(3,6), len(course_ids))):
        if (sid,cid) not in ex_sc:
            status = random.choice(['completed','completed','enrolled'])
            grade  = random.choice(grades) if status == 'completed' else None
            enroll = rand_date(2022,2024)
            comp   = enroll+timedelta(days=random.randint(90,180)) if status=='completed' else None
            cur.execute("""INSERT INTO student_courses
                (student_id,course_id,enrollment_date,completion_date,grade,status)
                VALUES(%s,%s,%s,%s,%s,%s)""",
                (sid,cid,enroll,comp,grade,status))
            ex_sc.add((sid,cid)); n += 1
conn.commit(); print(f"✅ Student Courses: +{n}")

# ── 5. INTERNSHIPS (uses company_id FK + duration_months) ────────────────────
titles = ["Software Dev Intern","Data Science Intern","Web Dev Intern",
          "ML Intern","Cloud Engineering Intern","Backend Dev Intern",
          "Frontend Dev Intern","DevOps Intern","Cybersecurity Intern","DB Intern"]

cur.execute("SELECT COUNT(*) as cnt FROM internships")
if cur.fetchone()['cnt'] < 100:
    n = 0
    for sid in random.sample(student_ids, min(200, len(student_ids))):
        if random.random() < 0.6:
            cid    = random.choice(company_ids)
            title  = random.choice(titles)
            dur    = random.choice([2, 3, 4, 6])          # duration_months
            stipend = random.randint(8000, 50000)
            start  = rand_date(2023,2024)
            end    = start + timedelta(weeks=dur*4)
            status = random.choice(['completed','completed','ongoing'])
            desc   = f"Internship at company ID {cid} on {title}"
            cur.execute("""INSERT INTO internships
                (title, company_id, student_id, duration_months, stipend,
                 start_date, end_date, description, status)
                VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                (title, cid, sid, dur, stipend, start, end, desc, status))
            n += 1
    conn.commit(); print(f"✅ Internships: +{n}")
else:
    print("✅ Internships: already populated, skipped")

# ── 6. SKILL TESTS (no test_name column — only skill_id, total_marks, duration) ──
test_templates = [
    ("Python",         100, 60),
    ("Java",           100, 60),
    ("SQL",            80,  45),
    ("Data Structures",100, 90),
    ("JavaScript",     80,  60),
    ("Machine Learning",100,90),
    ("Linux",          60,  30),
    ("Git",            50,  30),
    ("Algorithms",     100, 90),
    ("MySQL",          80,  60),
]
cur.execute("SELECT skill_name,skill_id FROM skills")
skill_map = {r['skill_name']:r['skill_id'] for r in cur.fetchall()}

cur.execute("SELECT skill_id FROM skill_tests")
ex_test_skills = {r['skill_id'] for r in cur.fetchall()}

n = 0
for skill_name, total, dur in test_templates:
    if skill_name in skill_map:
        skid = skill_map[skill_name]
        if skid not in ex_test_skills:
            cur.execute("""INSERT INTO skill_tests(skill_id, total_marks, duration, description)
                VALUES(%s,%s,%s,%s)""",
                (skid, total, dur, f"Assessment for {skill_name}"))
            ex_test_skills.add(skid); n += 1
conn.commit(); print(f"✅ Skill Tests: +{n}")

cur.execute("SELECT test_id, total_marks FROM skill_tests")
tests_meta = cur.fetchall()

# ── 7. STUDENT TEST RESULTS ───────────────────────────────────────────────────
cur.execute("SELECT student_id,test_id FROM student_test_results")
ex_str = {(r['student_id'],r['test_id']) for r in cur.fetchall()}
n = 0
for sid in random.sample(student_ids, min(300, len(student_ids))):
    for t in random.sample(tests_meta, min(random.randint(1,4), len(tests_meta))):
        tid, total = t['test_id'], t['total_marks']
        if (sid,tid) not in ex_str:
            score  = round(random.uniform(total*0.3, float(total)), 1)
            status = 'completed' if score >= total*0.4 else 'failed'
            tdate  = rand_date(2024,2025)
            cur.execute("""INSERT INTO student_test_results
                (student_id, test_id, score, attempt_number, status, test_date)
                VALUES(%s,%s,%s,%s,%s,%s)""",
                (sid, tid, score, 1, status, tdate))
            ex_str.add((sid,tid)); n += 1
conn.commit(); print(f"✅ Student Test Results: +{n}")

# ── 8. INTERVIEWS / placement_status (no company_id — only student_id) ───────
# Actual columns: student_id, status, updated_on, application_date,
#                 interview_date, interview_round, current_status, feedback
cur.execute("SELECT COUNT(*) as cnt FROM placement_status")
if cur.fetchone()['cnt'] < 200:
    rounds = ["Resume Screening","Online Assessment","Technical Round 1",
              "Technical Round 2","HR Round","Managerial Round","Group Discussion"]
    statuses = ['applied','screening','interview','offer','rejected','selected']
    feedbacks = [
        "Strong technical skills demonstrated.",
        "Good communication, needs improvement in DSA.",
        "Excellent problem-solving approach.",
        "Not selected due to CGPA cutoff.",
        "Cleared all rounds successfully.",
        "Average performance in technical round.",
        "Outstanding candidate, offer extended.",
        "Need to improve coding speed.",
        "Shortlisted for final round.",
    ]
    n = 0
    for sid in random.sample(student_ids, min(300, len(student_ids))):
        num = random.randint(1,4)
        for _ in range(num):
            idate  = rand_date(2024,2025)
            status = random.choice(statuses)
            round_ = random.choice(rounds)
            fb     = random.choice(feedbacks)
            try:
                cur.execute("""INSERT INTO placement_status
                    (student_id, interview_round, interview_date, current_status, feedback, updated_on)
                    VALUES(%s,%s,%s,%s,%s,%s)""",
                    (sid, round_, idate, status, fb, idate))
                n += 1
            except Exception:
                pass
    conn.commit(); print(f"✅ Interview Records: +{n}")
else:
    print("✅ Interviews: already populated, skipped")

# ── Summary ───────────────────────────────────────────────────────────────────
print("\n" + "="*50)
for tbl in ['skills','student_skills','courses','student_courses',
            'internships','skill_tests','student_test_results','placement_status']:
    cur.execute(f"SELECT COUNT(*) as cnt FROM {tbl}")
    print(f"  {tbl:<32} {cur.fetchone()['cnt']:>6} rows")

cur.close(); conn.close()
print("\n✅ Done! Refresh the app.")
