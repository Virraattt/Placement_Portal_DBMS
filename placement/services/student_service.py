"""
Student Service Layer
All SQL queries related to students extracted from routes.
"""
import logging
from placement.db import Database

logger = logging.getLogger(__name__)


def get_students_paginated(search_query='', page=1, limit=50, sort_by='student_id', order='desc'):
    """Fetch students with optional search, sorting, and pagination."""
    offset = (page - 1) * limit
    where_clause = ""
    params = []

    if search_query:
        where_clause = "WHERE s.name LIKE %s OR s.email LIKE %s OR d.dept_name LIKE %s"
        p = f"%{search_query}%"
        params.extend([p, p, p])

    count_query = f"""
        SELECT COUNT(*) as total
        FROM students s
        LEFT JOIN departments d ON s.dept_id = d.dept_id
        {where_clause}
    """
    count_result = Database.execute_query(count_query, tuple(params) if params else None)
    total = count_result[0]['total'] if count_result else 0
    total_pages = max(1, (total + limit - 1) // limit)

    # Determine sorting column to prevent SQL injection
    valid_sorts = {
        'student_id': 's.student_id',
        'name': 's.name',
        'email': 's.email',
        'dept_name': 'd.dept_name',
        'passout_year': 's.passout_year'
    }
    sort_col = valid_sorts.get(sort_by, 's.student_id')
    order_dir = 'ASC' if order.lower() == 'asc' else 'DESC'

    list_query = f"""
        SELECT s.student_id, s.name, s.email, s.phone, s.roll_number,
               s.passout_year, d.dept_name
        FROM students s
        LEFT JOIN departments d ON s.dept_id = d.dept_id
        {where_clause}
        ORDER BY {sort_col} {order_dir}
        LIMIT %s OFFSET %s
    """
    list_params = params + [limit, offset]
    students = Database.execute_query(list_query, tuple(list_params))
    return students, total, total_pages


def get_student_by_id(student_id):
    """Fetch a single student by ID."""
    result = Database.execute_query(
        "SELECT * FROM students WHERE student_id = %s", (student_id,)
    )
    return result[0] if result else None


def create_student(name, email, phone, dept_id, roll_number, passout_year):
    """Insert a new student; return new student_id."""
    query = """
        INSERT INTO students (name, email, phone, dept_id, roll_number, passout_year)
        VALUES (%s, %s, %s, %s, %s, %s)
    """
    connection = Database.get_connection()
    try:
        cursor = connection.cursor()
        cursor.execute(query, (name, email, phone, dept_id, roll_number, passout_year))
        connection.commit()
        new_id = cursor.lastrowid
        cursor.close()
        logger.info(f"[DB] Inserted student ID: {new_id} — name={name}, email={email}")
        print(f"[DB] Inserted student ID: {new_id} — name={name}, email={email}")
        # Verification
        verify = Database.execute_query(
            "SELECT student_id, name, email FROM students ORDER BY student_id DESC LIMIT 1"
        )
        if verify:
            print(f"[DB] Verification — latest student: {verify[0]}")
        return new_id
    finally:
        if connection and connection.is_connected():
            connection.close()


def update_student(student_id, name, email, phone, dept_id, roll_number, passout_year):
    """Update existing student."""
    query = """
        UPDATE students SET name=%s, email=%s, phone=%s, dept_id=%s,
               roll_number=%s, passout_year=%s
        WHERE student_id=%s
    """
    Database.execute_update(
        query, (name, email, phone, dept_id, roll_number, passout_year, student_id)
    )
    logger.info(f"[DB] Updated student ID: {student_id}")
    print(f"[DB] Updated student ID: {student_id}")


def delete_student(student_id):
    """Delete a student."""
    Database.execute_update("DELETE FROM students WHERE student_id=%s", (student_id,))
    logger.info(f"[DB] Deleted student ID: {student_id}")
    print(f"[DB] Deleted student ID: {student_id}")


def get_all_departments():
    """Return all departments for dropdown."""
    return Database.execute_query("SELECT dept_id, dept_name FROM departments ORDER BY dept_name")


def get_eligible_companies(student_id, cgpa):
    """Get companies a student is eligible for based on skills + CGPA."""
    return Database.execute_query("""
        SELECT DISTINCT c.company_id, c.company_name, c.min_cgpa, c.location
        FROM companies c
        JOIN company_skills cs ON c.company_id = cs.company_id
        JOIN student_skills ss ON cs.skill_id = ss.skill_id
        WHERE ss.student_id = %s AND c.min_cgpa <= %s
        ORDER BY c.min_cgpa ASC
    """, (student_id, cgpa))


def get_student_resume(student_id):
    """Get resume record for a student."""
    result = Database.execute_query(
        "SELECT * FROM resumes WHERE student_id=%s", (student_id,)
    )
    return result[0] if result else None


def upsert_resume(student_id, filename, upload_date):
    """Insert or update resume for student."""
    existing = Database.execute_query(
        "SELECT resume_id FROM resumes WHERE student_id=%s", (student_id,)
    )
    if existing:
        Database.execute_update(
            "UPDATE resumes SET filename=%s, upload_date=%s WHERE student_id=%s",
            (filename, upload_date, student_id)
        )
        logger.info(f"[DB] Updated resume for student ID: {student_id}")
        print(f"[DB] Updated resume for student ID: {student_id}")
    else:
        query = "INSERT INTO resumes (student_id, filename, upload_date) VALUES (%s, %s, %s)"
        Database.execute_update(query, (student_id, filename, upload_date))
        logger.info(f"[DB] Inserted resume for student ID: {student_id}")
        print(f"[DB] Inserted resume for student ID: {student_id}")
