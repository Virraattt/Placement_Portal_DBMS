from .db import get_connection

class StudentModel:
    @staticmethod
    def create_student(data):
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO students (name, email, department)
            VALUES (%s, %s, %s)
        """, (data.get('name'), data.get('email'), data.get('department')))
        cur.close()
        conn.close()

    @staticmethod
    def get_student(student_id):
        conn = get_connection()
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM students WHERE id = %s", (student_id,))
        row = cur.fetchone()
        cur.close()
        conn.close()
        return row
