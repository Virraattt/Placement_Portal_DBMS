from .db import get_connection

class AuthModel:
    @staticmethod
    def find_user_by_email(email):
        conn = get_connection()
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM users WHERE email = %s", (email,))
        row = cur.fetchone()
        cur.close()
        conn.close()
        return row

    @staticmethod
    def create_user(data):
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("INSERT INTO users (name, email, password, role) VALUES (%s, %s, %s, %s)",
                    (data.get('name'), data.get('email'), data.get('password'), data.get('role', 'student')))
        cur.close()
        conn.close()
