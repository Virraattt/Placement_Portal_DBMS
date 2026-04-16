"""
Interview Rounds Blueprint
Maps to: placement_status table (tracks student's interview/application pipeline)
Tables: placement_status, students, companies
"""
import logging
from flask import Blueprint, render_template, request, redirect, url_for, flash
from placement.db import Database

logger = logging.getLogger(__name__)
interview_rounds_bp = Blueprint('interview_rounds', __name__)


@interview_rounds_bp.route('/')
def interview_rounds():
    """List all placement status / interview round records."""
    try:
        search_query = request.args.get('q', '').strip()
        sort_by = request.args.get('sort_by', 'status_id')
        order = request.args.get('order', 'desc')

        where_clause = ""
        params = []
        if search_query:
            where_clause = "WHERE s.name LIKE %s OR ps.interview_round LIKE %s"
            p = f"%{search_query}%"
            params.extend([p, p])

        valid_sorts = {
            'status_id': 'ps.status_id',
            'student_name': 'student_name',
            'round_name': 'round_name',
            'interview_date': 'ps.interview_date',
            'status': 'status'
        }
        sort_col = valid_sorts.get(sort_by, 'ps.status_id')
        order_dir = 'ASC' if order.lower() == 'asc' else 'DESC'

        records = Database.execute_query(f"""
            SELECT ps.status_id AS round_id,
                   s.name       AS student_name,
                   ps.interview_round AS round_name,
                   ps.interview_date,
                   ps.current_status  AS status,
                   ps.feedback,
                   'N/A'        AS company_name
            FROM placement_status ps
            LEFT JOIN students s ON ps.student_id = s.student_id
            {where_clause}
            ORDER BY {sort_col} {order_dir}
            LIMIT 300
        """, tuple(params) if params else None)
        return render_template('admin/interview_rounds.html', rounds=records, search_query=search_query, sort_by=sort_by, order=order)
    except Exception as e:
        logger.error(f"Error loading interview rounds: {e}", exc_info=True)
        print(f"!!! EXCEPTION IN INTERVIEW ROUNDS: {e} !!!")
        flash("Error loading interview rounds.", "danger")
        return render_template('admin/interview_rounds.html', rounds=[])


@interview_rounds_bp.route('/create', methods=['GET', 'POST'])
def create_interview_round():
    """Add a placement status record."""
    try:
        if request.method == 'POST':
            student_id      = request.form.get('student_id')
            interview_round = request.form.get('interview_round', '').strip()
            interview_date  = request.form.get('interview_date', '').strip()
            current_status  = request.form.get('current_status', 'applied').strip()
            feedback        = request.form.get('feedback', '').strip()

            if not student_id:
                flash("Student is required.", "danger")
                return redirect(url_for('interview_rounds.create_interview_round'))

            query = """
                INSERT INTO placement_status
                  (student_id, interview_round, interview_date, current_status, feedback, updated_on)
                VALUES (%s, %s, %s, %s, %s, CURDATE())
            """
            connection = Database.get_connection()
            try:
                cursor = connection.cursor()
                cursor.execute(query, (
                    student_id,
                    interview_round or None,
                    interview_date or None,
                    current_status,
                    feedback or None
                ))
                connection.commit()
                new_id = cursor.lastrowid
                cursor.close()
                logger.info(f"[DB] Added placement_status record ID: {new_id}")
            finally:
                if connection and connection.is_connected():
                    connection.close()

            flash(f'Interview round record created! (ID: {new_id})', 'success')
            return redirect(url_for('interview_rounds.interview_rounds'))

        students = Database.execute_query("SELECT student_id, name FROM students ORDER BY name LIMIT 500")
        companies = Database.execute_query("SELECT company_id, company_name FROM companies ORDER BY company_name")
        return render_template('admin/create_interview_round.html', students=students, companies=companies)
    except Exception as e:
        logger.error(f"Error creating interview round: {e}", exc_info=True)
        flash("Error creating interview round record.", "danger")
        return redirect(url_for('interview_rounds.interview_rounds'))


@interview_rounds_bp.route('/<int:status_id>/delete', methods=['POST'])
def delete_interview_round(status_id):
    """Delete a placement status record."""
    try:
        Database.execute_update(
            "DELETE FROM placement_status WHERE status_id=%s", (status_id,)
        )
        logger.info(f"[DB] Deleted placement_status ID: {status_id}")
        print(f"[DB] Deleted placement_status ID: {status_id}")
        flash('Record deleted successfully!', 'success')
    except Exception as e:
        logger.error(f"Error deleting interview round {status_id}: {e}", exc_info=True)
        flash("Error deleting record.", "danger")
    return redirect(url_for('interview_rounds.interview_rounds'))
