"""
Debug Blueprint — dev/demo utility routes for live DB verification.
Route: /debug/latest/<table_name>  → returns the latest row as JSON
Route: /debug/stats               → DB health summary
Route: /debug/live/<table_name>   → HTML "live view" of latest record
"""
import logging
from flask import Blueprint, jsonify, render_template
from placement.db import Database

logger = logging.getLogger(__name__)
debug_bp = Blueprint('debug', __name__)

# Whitelist of tables allowed to be queried via /debug
ALLOWED_TABLES = {
    'students':             ('student_id',    'students'),
    'companies':            ('company_id',    'companies'),
    'placement_results':    ('result_id',     'placement_results'),
    'skills':               ('skill_id',      'skills'),
    'departments':          ('dept_id',       'departments'),
    'student_skills':       ('id',            'student_skills'),
    'company_skills':       ('id',            'company_skills'),
    'courses':              ('course_id',     'courses'),
    'student_courses':      ('enrollment_id', 'student_courses'),
    'internships':          ('internship_id', 'internships'),
    'skill_tests':          ('test_id',       'skill_tests'),
    'student_test_results': ('result_id',     'student_test_results'),
    'placement_status':     ('status_id',     'placement_status'),
    'student_academics':    ('academic_id',   'student_academics'),
    'resumes':              ('resume_id',     'resumes'),
}


@debug_bp.route('/latest/<table_name>')
def latest_record(table_name):
    """Return the latest inserted row from a whitelisted table as JSON."""
    if table_name not in ALLOWED_TABLES:
        return jsonify({
            "error": f"Table '{table_name}' not allowed. Use one of: " + ", ".join(ALLOWED_TABLES)
        }), 400
    try:
        id_col, tbl = ALLOWED_TABLES[table_name]
        result = Database.execute_query(
            f"SELECT * FROM `{tbl}` ORDER BY `{id_col}` DESC LIMIT 1"
        )
        if result:
            # Convert non-serialisable types
            row = {}
            for k, v in result[0].items():
                if hasattr(v, 'isoformat'):
                    row[k] = v.isoformat()
                else:
                    row[k] = v
            return jsonify({"table": tbl, "latest_record": row})
        else:
            return jsonify({"table": tbl, "latest_record": None, "message": "Table is empty"})
    except Exception as e:
        logger.error(f"Debug route error for table {table_name}: {e}", exc_info=True)
        return jsonify({"error": str(e)}), 500


@debug_bp.route('/live/<table_name>')
def live_view(table_name):
    """HTML live view of the latest inserted record (for demo)."""
    if table_name not in ALLOWED_TABLES:
        return render_template('admin/debug_live.html',
                               table_name=table_name,
                               record=None,
                               error=f"Table '{table_name}' is not in the allowed list.")
    try:
        id_col, tbl = ALLOWED_TABLES[table_name]
        result = Database.execute_query(
            f"SELECT * FROM `{tbl}` ORDER BY `{id_col}` DESC LIMIT 1"
        )
        record = result[0] if result else None
        return render_template('admin/debug_live.html',
                               table_name=tbl,
                               id_col=id_col,
                               record=record,
                               error=None)
    except Exception as e:
        logger.error(f"Debug live view error: {e}", exc_info=True)
        return render_template('admin/debug_live.html',
                               table_name=table_name,
                               record=None,
                               error=str(e))


@debug_bp.route('/stats')
def db_stats():
    """Return row counts for all major tables as JSON."""
    stats = {}
    for tbl_key, (id_col, tbl) in ALLOWED_TABLES.items():
        try:
            result = Database.execute_query(f"SELECT COUNT(*) as cnt FROM `{tbl}`")
            stats[tbl] = result[0]['cnt'] if result else 0
        except Exception as e:
            stats[tbl] = f"error: {e}"
    return jsonify({"db_table_stats": stats})
