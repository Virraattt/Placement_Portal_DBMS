import os, pathlib, sys
sys.path.append('.')
from placement.db import Database

from flask import Flask
app = Flask(__name__)

with app.app_context():
    try:
        tests_list = Database.execute_query("""
            SELECT st.test_id, sk.skill_name as test_name, st.total_marks, st.duration,
                   sk.skill_name, sk.category,
                   COUNT(DISTINCT str.result_id) as attempts_count,
                   ROUND(AVG(str.score), 1) as avg_score
            FROM skill_tests st
            JOIN skills sk ON st.skill_id = sk.skill_id
            LEFT JOIN student_test_results str ON st.test_id = str.test_id
            GROUP BY st.test_id, sk.skill_name, st.total_marks, st.duration,
                     sk.category
            ORDER BY st.test_id DESC
        """)
        print("🟢 Skill tests query success:", len(tests_list))
    except Exception as e:
        print("🔴 Skill tests query error:", str(e))

    try:
        records = Database.execute_query("""
            SELECT ps.status_id AS round_id,
                   s.name       AS student_name,
                   ps.interview_round AS round_name,
                   ps.interview_date,
                   ps.current_status  AS status,
                   ps.feedback,
                   'N/A'        AS company_name
            FROM placement_status ps
            LEFT JOIN students s ON ps.student_id = s.student_id
            ORDER BY ps.status_id DESC
            LIMIT 300
        """)
        print("🟢 Interview rounds query success:", len(records))
    except Exception as e:
        print("🔴 Interview rounds query error:", str(e))
