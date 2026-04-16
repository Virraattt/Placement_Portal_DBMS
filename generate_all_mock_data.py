import random
import os
import datetime
from placement.db import Database

def generate_mock_data():
    conn = Database.get_connection()
    cursor = conn.cursor(dictionary=True)

    print("Generating comprehensive mock data...")
    # 1. Departments (Ensure they exist)
    # They should already exist via 01_schema or 02_mock_data, but let's confirm.
    cursor.execute("SELECT dept_id, dept_name FROM departments")
    departments = cursor.fetchall()
    if not departments:
        # Default depts
        cursor.execute("INSERT INTO departments (dept_name) VALUES ('Computer Science'), ('Electronics'), ('Mechanical'), ('Civil')")
        cursor.execute("SELECT dept_id, dept_name FROM departments")
        departments = cursor.fetchall()
    dept_ids = [d['dept_id'] for d in departments]

    # 2. Add Skills
    skills_data = [
        "Python", "Java", "C++", "JavaScript", "React", "Node.js", "SQL", "Machine Learning",
        "Data Analysis", "Cloud Computing", "DevOps", "Kubernetes", "Docker", "UI/UX Design", "Product Management"
    ]
    cursor.execute("SELECT skill_name FROM skills")
    existing_skills = {row['skill_name'] for row in cursor.fetchall()}
    new_skills = [(s,) for s in skills_data if s not in existing_skills]
    if new_skills:
        cursor.executemany("INSERT INTO skills (skill_name) VALUES (%s)", new_skills)
        print(f"Inserted {len(new_skills)} new skills.")
    
    cursor.execute("SELECT skill_id FROM skills")
    skill_ids = [row['skill_id'] for row in cursor.fetchall()]

    # 3. Add Companies (if not enough)
    companies_data = [
        ("Google", 8.0), ("Microsoft", 8.0), ("Amazon", 7.5), ("Meta", 8.0), ("Apple", 8.5),
        ("TCS", 6.0), ("Infosys", 6.5), ("Wipro", 6.5), ("Cognizant", 6.5), ("Accenture", 6.5),
        ("IBM", 7.0), ("Deloitte", 7.0), ("Capgemini", 6.5), ("Startup Hub", 5.5), ("SAP", 7.5)
    ]
    cursor.execute("SELECT company_name FROM companies")
    existing_comaps = {row['company_name'] for row in cursor.fetchall()}
    new_comps = [(c[0], c[1]) for c in companies_data if c[0] not in existing_comaps]
    if new_comps:
        cursor.executemany("INSERT INTO companies (company_name, min_cgpa) VALUES (%s, %s)", new_comps)
        print(f"Inserted {len(new_comps)} new companies.")

    cursor.execute("SELECT company_id FROM companies")
    company_ids = [row['company_id'] for row in cursor.fetchall()]

    # Assign random skills to companies
    print("Assigning skills to companies...")
    cursor.execute("DELETE FROM company_skills")
    company_skills_data = []
    for cid in company_ids:
        # 2 to 5 skills per company
        c_skills = random.sample(skill_ids, k=random.randint(2, 5))
        for sid in c_skills:
            company_skills_data.append((cid, sid))
    cursor.executemany("INSERT INTO company_skills (company_id, skill_id) VALUES (%s, %s)", company_skills_data)

    # 4. Add Courses
    print("Adding courses...")
    cursor.execute("SELECT course_name FROM courses")
    existing_courses = {row['course_name'] for row in cursor.fetchall()}
    all_courses = [
        ("Data Structures", 1), ("Algorithms", 1), ("Database Systems", 1), ("Operating Systems", 1),
        ("Digital Logic", 2), ("Embedded Systems", 2), ("Signals & Systems", 2),
        ("Thermodynamics", 3), ("Fluid Mechanics", 3), ("Manufacturing", 3),
        ("Structural Analysis", 4), ("Geotech", 4), ("Engineering Drawing", 4)
    ]
    new_courses = [(c[0], dept_ids[min(c[1]-1, len(dept_ids)-1)]) for c in all_courses if c[0] not in existing_courses]
    if new_courses:
        cursor.executemany("INSERT INTO courses (course_name, dept_id) VALUES (%s, %s)", new_courses)
    
    cursor.execute("SELECT course_id FROM courses")
    course_ids = [row['course_id'] for row in cursor.fetchall()]

    # 5. Add Skill Tests
    print("Adding skill tests...")
    cursor.execute("SELECT test_id FROM skill_tests")
    if not cursor.fetchall():
        test_data = [(sid, 100) for sid in skill_ids]
        cursor.executemany("INSERT INTO skill_tests (skill_id, total_marks) VALUES (%s, %s)", test_data)
    
    cursor.execute("SELECT test_id FROM skill_tests")
    test_ids = [row['test_id'] for row in cursor.fetchall()]

    # Getting total students
    cursor.execute("SELECT student_id, cgpa FROM students")
    students = cursor.fetchall()
    
    if len(students) > 1000:
        sample_students = students[:2000] 
    else:
        sample_students = students

    print(f"Generating relationships for {len(sample_students)} students...")

    # Student Skills
    cursor.execute("DELETE FROM student_skills")
    ss_batch = []
    for s in sample_students:
        s_skills = random.sample(skill_ids, k=random.randint(2, 6))
        for sid in s_skills:
            ss_batch.append((s['student_id'], sid, random.randint(2, 5)))
    for i in range(0, len(ss_batch), 5000):
        cursor.executemany("INSERT INTO student_skills (student_id, skill_id, proficiency) VALUES (%s, %s, %s)", ss_batch[i:i+5000])

    # Student Courses
    print("Mocking student courses...")
    cursor.execute("DELETE FROM student_courses")
    sc_batch = []
    grades = ['O', 'A+', 'A', 'B+', 'B', 'C']
    for s in sample_students:
        s_courses = random.sample(course_ids, k=random.randint(3, 8))
        for cid in s_courses:
            sc_batch.append((s['student_id'], cid, random.choice(grades)))
    for i in range(0, len(sc_batch), 5000):
        cursor.executemany("INSERT INTO student_courses (student_id, course_id, grade) VALUES (%s, %s, %s)", sc_batch[i:i+5000])

    # Internships
    print("Mocking internships...")
    cursor.execute("DELETE FROM internships")
    # approx 20% of sample students get internships
    in_batch = []
    for s in random.sample(sample_students, k=int(len(sample_students)*0.2)):
        cid = random.choice(company_ids)
        duration = random.choice([2, 3, 6])
        stipend = random.choice([15000, 20000, 35000, 50000, 80000])
        in_batch.append((s['student_id'], cid, duration, stipend))
    if in_batch:
        cursor.executemany("INSERT INTO internships (student_id, company_id, duration_months, stipend) VALUES (%s, %s, %s, %s)", in_batch)

    # Interviews & Placements (placement_results, placement_status)
    print("Mocking placement results & statuses...")
    cursor.execute("DELETE FROM placement_results")
    cursor.execute("DELETE FROM placement_status")
    pr_batch = []
    ps_batch = []
    status_options = ["Selected", "Rejected", "Waiting"]
    for s in random.sample(sample_students, k=int(len(sample_students)*0.4)):
        cid = random.choice(company_ids)
        status = random.choices(status_options, weights=[30, 60, 10])[0]
        rank_no = random.randint(1, 100) if status == "Selected" else None
        
        pr_batch.append((s['student_id'], cid, rank_no, status))
        ps_batch.append((s['student_id'], random.choice(["Applied", "Selected", "Rejected"]), datetime.date.today() - datetime.timedelta(days=random.randint(1, 60))))

    if pr_batch:
        cursor.executemany("INSERT INTO placement_results (student_id, company_id, rank_no, status) VALUES (%s, %s, %s, %s)", pr_batch)
    if ps_batch:
        cursor.executemany("INSERT INTO placement_status (student_id, status, updated_on) VALUES (%s, %s, %s)", ps_batch)

    # Student Test Results
    print("Mocking skill test results...")
    cursor.execute("DELETE FROM student_test_results")
    tr_batch = []
    for s in sample_students:
        s_tests = random.sample(test_ids, k=random.randint(1, 3))
        for tid in s_tests:
            tr_batch.append((s['student_id'], tid, random.randint(40, 100)))
    if tr_batch:
        for i in range(0, len(tr_batch), 5000):
            cursor.executemany("INSERT INTO student_test_results (student_id, test_id, marks_scored) VALUES (%s, %s, %s)", tr_batch[i:i+5000])

    conn.commit()
    cursor.close()
    conn.close()
    print("Mock data generation successfully completed!")

if __name__ == '__main__':
    generate_mock_data()
