import random
from placement.db import Database

def patch_mock_data():
    conn = Database.get_connection()
    cursor = conn.cursor(dictionary=True)

    # 1. Update skills with categories
    print("Patching skills...")
    cursor.execute("SELECT skill_id, skill_name FROM skills")
    skills = cursor.fetchall()
    
    cat_mapping = {
        "Python": "Technical", "Java": "Technical", "C++": "Technical", "JavaScript": "Technical",
        "React": "Technical", "Node.js": "Technical", "SQL": "Technical", "Machine Learning": "Specialization",
        "Data Analysis": "Specialization", "Cloud Computing": "Specialization", "DevOps": "Specialization",
        "Kubernetes": "Specialization", "Docker": "Specialization", "UI/UX Design": "Design",
        "Product Management": "Management"
    }

    for s in skills:
        cat = cat_mapping.get(s['skill_name'], 'Other')
        cursor.execute("UPDATE skills SET category=%s WHERE skill_id=%s", (cat, s['skill_id']))


    # 2. Update internships with titles, dates, descriptions
    print("Patching internships...")
    cursor.execute("SELECT internship_id, duration_months FROM internships WHERE title IS NULL")
    internships = cursor.fetchall()
    
    titles = ["Software Engineering Intern", "Data Science Intern", "Cloud Associate", "Frontend Developer", "Product Intern"]
    for i in internships:
        t = random.choice(titles)
        start_date = f"2023-0{random.randint(1,9)}-01"
        end_date = f"2023-10-01"
        desc = "Worked on scalable architectures and internal tools."
        status = random.choice(["Completed", "Ongoing", "Terminated"])
        
        cursor.execute("""
            UPDATE internships 
            SET title=%s, start_date=%s, end_date=%s, status=%s, description=%s 
            WHERE internship_id=%s
        """, (t, start_date, end_date, status, desc, i['internship_id']))


    # 3. Update placement_status with interview_round etc
    print("Patching placement_status...")
    cursor.execute("SELECT status_id FROM placement_status WHERE interview_round IS NULL")
    statuses = cursor.fetchall()
    
    rounds = ["Aptitude Test", "Technical Round 1", "Technical Round 2", "HR Round", "Final Selection"]
    feedbacks = ["Good problem solving.", "Needs to improve communication.", "Excellent fit, strong technicals.", "Average performance."]
    
    for ps in statuses:
        r = random.choice(rounds)
        f = random.choice(feedbacks)
        date = f"2023-{random.randint(10,12)}-0{random.randint(1,9)}"
        c_status = random.choice(["Selected", "Rejected", "In Progress"])
        
        cursor.execute("""
            UPDATE placement_status 
            SET interview_round=%s, interview_date=%s, current_status=%s, feedback=%s 
            WHERE status_id=%s
        """, (r, date, c_status, f, ps['status_id']))

    conn.commit()
    cursor.close()
    conn.close()
    print("Patch complete!")

if __name__ == '__main__':
    patch_mock_data()
