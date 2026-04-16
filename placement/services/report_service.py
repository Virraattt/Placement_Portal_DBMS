"""
Report Service Layer
All SQL queries related to analytics, dashboard stats, and reports.
"""
import logging
from placement.db import Database

logger = logging.getLogger(__name__)


def get_dashboard_stats():
    """Fetch key statistics for the admin dashboard."""
    try:
        students = Database.execute_query("SELECT COUNT(*) as total FROM students")
        total_students = students[0]['total'] if students else 0

        companies = Database.execute_query("SELECT COUNT(*) as total FROM companies")
        total_companies = companies[0]['total'] if companies else 0

        placements = Database.execute_query(
            "SELECT COUNT(*) as total FROM placement_results WHERE status IN ('accepted', 'joined', 'Selected', 'Placed')"
        )
        total_placements = placements[0]['total'] if placements else 0

        avg_cgpa_result = Database.execute_query("""
            SELECT ROUND(AVG(s.cgpa), 2) as avg_cgpa
            FROM students s
            JOIN placement_results pr ON s.student_id = pr.student_id
            WHERE pr.status IN ('accepted', 'joined', 'Selected', 'Placed')
        """)
        average_cgpa = float(avg_cgpa_result[0]['avg_cgpa']) if avg_cgpa_result and avg_cgpa_result[0]['avg_cgpa'] else 0.0

        internship_count = Database.execute_query("SELECT COUNT(*) as total FROM internships")
        total_internships = internship_count[0]['total'] if internship_count else 0

        return {
            'total_students': total_students,
            'total_companies': total_companies,
            'total_placements': total_placements,
            'average_cgpa': average_cgpa,
            'total_internships': total_internships,
        }
    except Exception as e:
        logger.error(f"Error fetching dashboard stats: {e}", exc_info=True)
        return {
            'total_students': 0,
            'total_companies': 0,
            'total_placements': 0,
            'average_cgpa': 0.0,
            'total_internships': 0,
        }


def get_placements_per_company():
    """Count of placements grouped by company."""
    return Database.execute_query("""
        SELECT c.company_name, COUNT(pr.result_id) as placement_count,
               ROUND(AVG(pr.salary), 0) as avg_salary
        FROM placement_results pr
        INNER JOIN companies c ON pr.company_id = c.company_id
        WHERE pr.status IN ('accepted', 'joined', 'Selected', 'Placed')
        GROUP BY c.company_id, c.company_name
        ORDER BY placement_count DESC
        LIMIT 15
    """)


def get_students_per_dept():
    """Count of students grouped by department."""
    return Database.execute_query("""
        SELECT d.dept_name, COUNT(s.student_id) as student_count
        FROM departments d
        LEFT JOIN students s ON d.dept_id = s.dept_id
        GROUP BY d.dept_id, d.dept_name
        ORDER BY student_count DESC
    """)


def get_placement_success_rate():
    """Returns (total_students, placed_students, success_rate%)."""
    total_result = Database.execute_query("SELECT COUNT(*) as total FROM students")
    placed_result = Database.execute_query(
        "SELECT COUNT(*) as total FROM placement_results WHERE status IN ('accepted', 'joined', 'Selected', 'Placed')"
    )
    total = total_result[0]['total'] if total_result else 1
    placed = placed_result[0]['total'] if placed_result else 0
    raw_rate = (float(placed) / float(total)) * 100.0 if total > 0 else 0.0
    rate = float(f"{raw_rate:.2f}")
    return total, placed, rate


def get_recent_placements(limit=5):
    """Fetch the most recent placement records."""
    return Database.execute_query(f"""
        SELECT pr.result_id, s.name as student_name, c.company_name,
               pr.status, pr.salary, pr.position
        FROM placement_results pr
        INNER JOIN students s ON pr.student_id = s.student_id
        INNER JOIN companies c ON pr.company_id = c.company_id
        ORDER BY pr.result_id DESC
        LIMIT {limit}
    """)


def get_dept_placement_rates():
    """Placement rate per department for reports."""
    return Database.execute_query("""
        SELECT d.dept_name,
               COUNT(DISTINCT s.student_id) as total_students,
               COUNT(DISTINCT pr.result_id) as placed_count
        FROM departments d
        LEFT JOIN students s ON d.dept_id = s.dept_id
        LEFT JOIN placement_results pr ON s.student_id = pr.student_id
            AND pr.status IN ('accepted', 'joined', 'Selected', 'Placed')
        GROUP BY d.dept_id, d.dept_name
        ORDER BY placed_count DESC
    """)


def get_top_companies_by_salary(limit=10):
    """Top companies by average offered salary."""
    return Database.execute_query(f"""
        SELECT c.company_name, c.industry,
               MAX(pr.salary) as max_salary,
               ROUND(AVG(pr.salary), 0) as avg_salary,
               COUNT(pr.result_id) as hire_count
        FROM companies c
        JOIN placement_results pr ON c.company_id = pr.company_id
        WHERE pr.salary IS NOT NULL
        GROUP BY c.company_id, c.company_name, c.industry
        ORDER BY avg_salary DESC
        LIMIT {limit}
    """)


def get_skill_demand_stats():
    """Which skills appear most in company requirements."""
    return Database.execute_query("""
        SELECT s.skill_name, s.category,
               COUNT(DISTINCT cs.company_id) as companies_requiring,
               COUNT(DISTINCT ss.student_id) as students_having
        FROM skills s
        LEFT JOIN company_skills cs ON s.skill_id = cs.skill_id
        LEFT JOIN student_skills ss ON s.skill_id = ss.skill_id
        GROUP BY s.skill_id, s.skill_name, s.category
        ORDER BY companies_requiring DESC
    """)


def get_charts_students_per_dept():
    """Chart data: students per department."""
    return Database.execute_query("""
        SELECT d.dept_name as label, COUNT(s.student_id) as value
        FROM departments d
        LEFT JOIN students s ON d.dept_id = s.dept_id
        GROUP BY d.dept_id, d.dept_name
    """)


def get_charts_placements_per_company(limit=10):
    """Chart data: placements per company."""
    return Database.execute_query(f"""
        SELECT c.company_name as label, COUNT(pr.result_id) as value
        FROM companies c
        JOIN placement_results pr ON c.company_id = pr.company_id
        WHERE pr.status IN ('accepted', 'joined', 'Selected', 'Placed')
        GROUP BY c.company_id, c.company_name
        ORDER BY value DESC
        LIMIT {limit}
    """)


def get_charts_avg_cgpa_per_dept():
    """Chart data: average CGPA per department."""
    return Database.execute_query("""
        SELECT d.dept_name as label, ROUND(AVG(s.cgpa), 2) as value
        FROM departments d
        LEFT JOIN students s ON d.dept_id = s.dept_id
        GROUP BY d.dept_id, d.dept_name
    """)
