import mysql.connector
from faker import Faker
import random
import re
import os
from config import load_dotenv

load_dotenv()

fake = Faker()

# database connection
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password=os.getenv("DB_PASSWORD", "change-me"),
    database=os.getenv("DB_NAME", "placement_system")
)

cursor = conn.cursor()

# 1. GENERATE DEPARTMENTS
departments = ["CSE", "IT", "ECE", "EEE", "MECH"]
for dept in departments:
    try:
        cursor.execute("INSERT INTO department (dept_name) VALUES (%s)", (dept,))
    except mysql.connector.IntegrityError:
        pass # Dept might already exist

conn.commit()

# 2. GENERATE SKILLS
skills = [
    "Python","Java","SQL","Machine Learning","Data Analysis",
    "React","NodeJS","C++","Cloud Computing","Cybersecurity"
]
for skill in skills:
    try:
        cursor.execute("INSERT INTO skill (skill_name) VALUES (%s)", (skill,))
    except mysql.connector.IntegrityError:
        pass

conn.commit()

# 3. GENERATE COMPANIES
for i in range(50):
    try:
        cursor.execute(
            "INSERT INTO company (company_name, min_cgpa) VALUES (%s,%s)",
            (fake.unique.company(), round(random.uniform(6.0, 8.5), 2))
        )
    except mysql.connector.IntegrityError:
        pass

conn.commit()

# 4. FETCH BASE IDS
cursor.execute("SELECT dept_id FROM department")
dept_ids = [r[0] for r in cursor.fetchall()]

# 5. GENERATE STUDENTS (10000 students)
print("Generating 10000 students. This might take a minute...")
students_created = 0
while students_created < 10000:
    name = fake.name()
    
    # Process initials for email (e.g. John Doe -> jd)
    clean_parts = [re.sub(r'[^a-zA-Z]', '', p) for p in name.split()]
    clean_parts = [p for p in clean_parts if p]
    if len(clean_parts) >= 2:
        initials = (clean_parts[0][0] + clean_parts[-1][0]).lower()
    elif len(clean_parts) == 1 and len(clean_parts[0]) >= 2:
        initials = clean_parts[0][:2].lower()
    else:
        initials = "xx"
        
    nums = str(random.randint(1000, 9999))
    email = f"{initials}{nums}@srmist.edu.in"
    
    cgpa = round(random.uniform(5.5, 9.8), 2)
    dept_id = random.choice(dept_ids) if dept_ids else 1
    
    try:
        cursor.execute("""
            INSERT INTO student(name,cgpa,email,dept_id)
            VALUES(%s,%s,%s,%s)
        """, (name, cgpa, email, dept_id))
        students_created += 1
        
        # print progress every 1000
        if students_created % 1000 == 0:
            print(f"... {students_created}/10000 students created.")
    except mysql.connector.IntegrityError:
        # Probable email or name collision, try again with a newly generated fake
        pass

conn.commit()

# 6. FETCH STUDENT, SKILL AND COMPANY IDS
cursor.execute("SELECT student_id FROM student")
student_ids = [r[0] for r in cursor.fetchall()]

cursor.execute("SELECT skill_id FROM skill")
skill_ids = [r[0] for r in cursor.fetchall()]

cursor.execute("SELECT company_id FROM company")
company_ids = [r[0] for r in cursor.fetchall()]

# 7. ASSIGN SKILLS TO NEW STUDENTS
# We only want to map skills for the random sample so it's relatively fast
print("Assigning skills to students...")
import random
# To keep this fast, we will only take a subset if we don't want to hang
# Wait, user wants mock data. The previous code did 10000 students. Let's do it for newly fetched ones.
for sid in student_ids:
    # Just up to 2 skills per student so it doesn't take forever
    target_skills = random.sample(skill_ids, random.randint(1, 3))
    for skill_id in target_skills:
        proficiency = random.randint(1, 5)
        try:
            cursor.execute("""
            INSERT INTO student_skill(student_id,skill_id,proficiency)
            VALUES(%s,%s,%s)
            """, (sid, skill_id, proficiency))
        except:
            pass

conn.commit()

# 8. CREATE PLACEMENTS
print("Generating placement results...")
if student_ids and company_ids:
    for i in range(2000):
        s_id = random.choice(student_ids)
        c_id = random.choice(company_ids)
        rank = random.randint(1, 500)
        
        try:
            cursor.execute("""
            INSERT INTO placement_result(student_id,company_id,rank_no,status)
            VALUES(%s,%s,%s,'Selected')
            """, (s_id, c_id, rank))
        except:
            pass

conn.commit()

print("Mock data generated successfully! 10000 students added with srmist.edu.in emails.")
cursor.close()
conn.close()
