from .db import get_connection

class PlacementModel:
    @staticmethod
    def get_results_for_student(student_id):
        conn = get_connection()
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM placement_results WHERE student_id = %s", (student_id,))
        rows = cur.fetchall()
        cur.close()
        conn.close()
        return rows
