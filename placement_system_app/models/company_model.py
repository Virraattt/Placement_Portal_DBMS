from .db import get_connection

class CompanyModel:
    @staticmethod
    def list_companies():
        conn = get_connection()
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM companies")
        rows = cur.fetchall()
        cur.close()
        conn.close()
        return rows
