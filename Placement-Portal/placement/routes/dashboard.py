import logging
from flask import Blueprint, render_template, flash, jsonify
from placement.db import Database

logger = logging.getLogger(__name__)
dashboard_bp = Blueprint('dashboard', __name__)

def get_dashboard_stats():
    """Fetch statistics for admin dashboard"""
    try:
        students = Database.execute_query("SELECT COUNT(*) as total FROM student")
        total_students = students[0]['total'] if students else 0
        
        companies = Database.execute_query("SELECT COUNT(*) as total FROM company")
        total_companies = companies[0]['total'] if companies else 0
        
        placements = Database.execute_query("SELECT COUNT(*) as total FROM placement_result WHERE status IN ('Placed', 'Selected')")
        total_placements = placements[0]['total'] if placements else 0
        
        avg_cgpa = Database.execute_query("""
            SELECT AVG(s.cgpa) as avg_cgpa FROM student s
            INNER JOIN placement_result pr ON s.student_id = pr.student_id
            WHERE pr.status IN ('Placed', 'Selected')
        """)
        average_cgpa = round(avg_cgpa[0]['avg_cgpa'], 2) if avg_cgpa and avg_cgpa[0]['avg_cgpa'] else 0
        
        return {
            'total_students': total_students,
            'total_companies': total_companies,
            'total_placements': total_placements,
            'average_cgpa': average_cgpa
        }
    except Exception as e:
        logger.error(f"Error fetching dashboard stats: {e}", exc_info=True)
        return {
            'total_students': 0,
            'total_companies': 0,
            'total_placements': 0,
            'average_cgpa': 0
        }

@dashboard_bp.route('/')
@dashboard_bp.route('/admin/dashboard')
def dashboard():
    """Admin Dashboard"""
    try:
        stats = get_dashboard_stats()
        
        recent_placements = Database.execute_query("""
            SELECT pr.result_id, s.name as student_name, c.company_name, pr.status, pr.rank_no
            FROM placement_result pr
            INNER JOIN student s ON pr.student_id = s.student_id
            INNER JOIN company c ON pr.company_id = c.company_id
            ORDER BY pr.result_id DESC
            LIMIT 5
        """)
        
        return render_template('admin/dashboard.html', stats=stats, recent_placements=recent_placements)
    except Exception as e:
        logger.error(f"Error loading dashboard: {e}", exc_info=True)
        flash("An unexpected error occurred while loading the dashboard.", "danger")
        return render_template('admin/dashboard.html', stats={}, recent_placements=[])

# ==================== API ROUTES FOR CHARTS ====================

@dashboard_bp.route('/api/charts/students-per-dept')
def api_students_per_dept():
    """Returns JSON data for Students Per Department chart"""
    try:
        data = Database.execute_query("""
            SELECT d.dept_name as label, COUNT(s.student_id) as value
            FROM department d
            LEFT JOIN student s ON d.dept_id = s.dept_id
            GROUP BY d.dept_id, d.dept_name
        """)
        return jsonify(data)
    except Exception as e:
        logger.error(f"API Error fetching students per dept: {e}", exc_info=True)
        return jsonify({"error": "Internal Server Error"}), 500

@dashboard_bp.route('/api/charts/placements-per-company')
def api_placements_per_company():
    """Returns JSON data for Placements Per Company chart"""
    try:
        data = Database.execute_query("""
            SELECT c.company_name as label, COUNT(pr.result_id) as value
            FROM company c
            JOIN placement_result pr ON c.company_id = pr.company_id
            WHERE pr.status IN ('Placed', 'Selected')
            GROUP BY c.company_id, c.company_name
            ORDER BY value DESC
            LIMIT 10
        """)
        return jsonify(data)
    except Exception as e:
        logger.error(f"API Error fetching placements per company: {e}", exc_info=True)
        return jsonify({"error": "Internal Server Error"}), 500

@dashboard_bp.route('/api/charts/avg-cgpa-per-dept')
def api_avg_cgpa_per_dept():
    """Returns JSON data for Average CGPA Per Department chart"""
    try:
        data = Database.execute_query("""
            SELECT d.dept_name as label, ROUND(AVG(s.cgpa), 2) as value
            FROM department d
            LEFT JOIN student s ON d.dept_id = s.dept_id
            GROUP BY d.dept_id, d.dept_name
        """)
        return jsonify([{'label': row['label'], 'value': float(row['value']) if row['value'] else 0} for row in data])
    except Exception as e:
        logger.error(f"API Error fetching average cgpa per dept: {e}", exc_info=True)
        return jsonify({"error": "Internal Server Error"}), 500
