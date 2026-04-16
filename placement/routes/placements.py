"""
Placements Blueprint
Tables: placement_results, students, companies
"""
import logging
from flask import Blueprint, render_template, request, redirect, url_for, flash
from placement.db import Database
from placement.services import report_service

logger = logging.getLogger(__name__)
placements_bp = Blueprint('placements', __name__)


# ─────────────────────────────────────────────
#  LIST (paginated + searchable)
# ─────────────────────────────────────────────
@placements_bp.route('/')
def placements():
    """Manage Placements — paginated list."""
    try:
        page = request.args.get('page', 1, type=int)
        search_query = request.args.get('q', '').strip()
        sort_by = request.args.get('sort_by', 'result_id')
        order = request.args.get('order', 'desc')
        limit = 50
        offset = (page - 1) * limit

        where_clause = ""
        params = []
        if search_query:
            where_clause = "WHERE s.name LIKE %s OR c.company_name LIKE %s"
            p = f"%{search_query}%"
            params.extend([p, p])

        count_query = f"""
            SELECT COUNT(*) as total
            FROM placement_results pr
            INNER JOIN students s ON pr.student_id = s.student_id
            INNER JOIN companies c ON pr.company_id = c.company_id
            {where_clause}
        """
        count_result = Database.execute_query(count_query, tuple(params) if params else None)
        total = count_result[0]['total'] if count_result else 0
        total_pages = max(1, (total + limit - 1) // limit)

        valid_sorts = {
            'result_id': 'pr.result_id',
            'student_name': 's.name',
            'company_name': 'c.company_name',
            'salary': 'pr.salary',
            'offer_date': 'pr.offer_date'
        }
        sort_col = valid_sorts.get(sort_by, 'pr.result_id')
        order_dir = 'ASC' if order.lower() == 'asc' else 'DESC'

        list_query = f"""
            SELECT pr.result_id, s.name as student_name, c.company_name,
                   pr.position, pr.salary, pr.status, pr.offer_date
            FROM placement_results pr
            INNER JOIN students s ON pr.student_id = s.student_id
            INNER JOIN companies c ON pr.company_id = c.company_id
            {where_clause}
            ORDER BY {sort_col} {order_dir}
            LIMIT %s OFFSET %s
        """
        list_params = params + [limit, offset]
        placements_list = Database.execute_query(list_query, tuple(list_params))

        return render_template(
            'admin/placements.html',
            placements=placements_list,
            page=page,
            total_pages=total_pages,
            total=total,
            search_query=search_query,
            sort_by=sort_by,
            order=order,
        )
    except Exception as e:
        logger.error(f"Error loading placements: {e}", exc_info=True)
        flash("Error loading placements.", "danger")
        return render_template('admin/placements.html', placements=[], page=1, total_pages=1, total=0, search_query='')


# ─────────────────────────────────────────────
#  CREATE
# ─────────────────────────────────────────────
@placements_bp.route('/create', methods=['GET', 'POST'])
def create_placement():
    """Create new placement record."""
    try:
        if request.method == 'POST':
            student_id = request.form.get('student_id')
            company_id = request.form.get('company_id')
            position   = request.form.get('position', '').strip()
            salary     = request.form.get('salary', '').strip()
            status     = request.form.get('status', '').strip()
            offer_date = request.form.get('offer_date', '').strip()

            if not student_id or not company_id or not status:
                flash("Student, Company, and Status are required.", "danger")
                return redirect(url_for('placements.create_placement'))

            query = """
                INSERT INTO placement_results (student_id, company_id, position, salary, status, offer_date)
                VALUES (%s, %s, %s, %s, %s, %s)
            """
            connection = Database.get_connection()
            try:
                cursor = connection.cursor()
                cursor.execute(query, (
                    student_id, company_id,
                    position or None,
                    float(salary) if salary else None,
                    status,
                    offer_date or None
                ))
                connection.commit()
                new_id = cursor.lastrowid
                cursor.close()
                logger.info(f"[DB] Placement record added — result_id={new_id}, student={student_id}, company={company_id}")
                print(f"[DB] Placement record added — result_id={new_id}, student={student_id}, company={company_id}")
                # Verification query
                verify = Database.execute_query(
                    "SELECT result_id, student_id, company_id, status FROM placement_results ORDER BY result_id DESC LIMIT 1"
                )
                if verify:
                    print(f"[DB] Verification — latest placement: {verify[0]}")
            finally:
                if connection and connection.is_connected():
                    connection.close()

            flash(f'Placement created successfully! (ID: {new_id})', 'success')
            return redirect(url_for('placements.placements'))

        students  = Database.execute_query("SELECT student_id, name FROM students ORDER BY name")
        companies = Database.execute_query("SELECT company_id, company_name FROM companies ORDER BY company_name")
        return render_template('admin/create_placement.html', students=students, companies=companies)
    except Exception as e:
        logger.error(f"Error creating placement: {e}", exc_info=True)
        flash("Error creating placement.", "danger")
        return redirect(url_for('placements.create_placement'))


# ─────────────────────────────────────────────
#  DELETE
# ─────────────────────────────────────────────
@placements_bp.route('/<int:result_id>/delete', methods=['POST'])
def delete_placement(result_id):
    """Delete a placement record."""
    try:
        Database.execute_update(
            "DELETE FROM placement_results WHERE result_id=%s", (result_id,)
        )
        logger.info(f"[DB] Deleted placement result_id={result_id}")
        print(f"[DB] Deleted placement result_id={result_id}")
        flash('Placement deleted successfully!', 'success')
    except Exception as e:
        logger.error(f"Error deleting placement {result_id}: {e}", exc_info=True)
        flash("Error deleting placement.", "danger")
    return redirect(url_for('placements.placements'))
