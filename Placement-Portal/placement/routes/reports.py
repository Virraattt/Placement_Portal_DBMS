import logging
from flask import Blueprint, render_template, flash
from placement.db import Database

logger = logging.getLogger(__name__)
reports_bp = Blueprint('reports', __name__)

@reports_bp.route('/admin/reports')
def reports():
    """Reports and Analytics"""
    try:
        placements_per_company = Database.execute_query("""
            SELECT c.company_name, COUNT(pr.result_id) as placement_count
            FROM placement_result pr
            INNER JOIN company c ON pr.company_id = c.company_id
            WHERE pr.status IN ('Placed', 'Selected')
            GROUP BY c.company_id, c.company_name
        """)
        
        students_per_dept = Database.execute_query("""
            SELECT d.dept_name, COUNT(s.student_id) as student_count
            FROM student s
            LEFT JOIN department d ON s.dept_id = d.dept_id
            GROUP BY s.dept_id, d.dept_name
        """)
        
        total_students = Database.execute_query("SELECT COUNT(*) as total FROM student")
        placed_students = Database.execute_query("SELECT COUNT(*) as total FROM placement_result WHERE status IN ('Placed', 'Selected')")
        
        total = total_students[0]['total'] if total_students else 1
        placed = placed_students[0]['total'] if placed_students else 0
        success_rate = round(float(placed) / float(total) * 100.0, 2) if total > 0 else 0
        
        return render_template('reports/reports.html', 
                             placements_per_company=placements_per_company,
                             students_per_dept=students_per_dept,
                             success_rate=success_rate,
                             total_students=total,
                             placed_students=placed)
    except Exception as e:
        logger.error(f"Error loading reports: {e}", exc_info=True)
        flash("An unexpected error occurred while generating reports.", "danger")
        return render_template('reports/reports.html', placements_per_company=[], students_per_dept=[], success_rate=0)
