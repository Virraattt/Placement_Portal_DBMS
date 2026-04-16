"""
Internships Blueprint  
Tables: internships, students (v2 schema — uses student_id FK)
"""
import logging
from flask import Blueprint, render_template, request, redirect, url_for, flash
from placement.db import Database

logger = logging.getLogger(__name__)
internships_bp = Blueprint('internships', __name__)


@internships_bp.route('/')
def internships():
    """Manage Internships — list all."""
    try:
        search_query = request.args.get('q', '').strip()
        sort_by = request.args.get('sort_by', 'internship_id')
        order = request.args.get('order', 'desc')

        where_clause = ""
        params = []
        if search_query:
            where_clause = "WHERE i.title LIKE %s OR s.name LIKE %s OR c.company_name LIKE %s"
            p = f"%{search_query}%"
            params.extend([p, p, p])

        valid_sorts = {
            'internship_id': 'i.internship_id',
            'title': 'i.title',
            'company': 'company',
            'student_name': 'student_name',
            'duration': 'i.duration_months',
            'stipend': 'i.stipend',
            'status': 'i.status'
        }
        sort_col = valid_sorts.get(sort_by, 'i.internship_id')
        order_dir = 'ASC' if order.lower() == 'asc' else 'DESC'

        internships_list = Database.execute_query(f"""
            SELECT i.internship_id, i.title,
                   COALESCE(c.company_name, 'N/A') as company,
                   i.duration_months as duration,
                   i.stipend, i.start_date, i.end_date, i.status,
                   s.name as student_name, s.email as student_email
            FROM internships i
            LEFT JOIN students s  ON i.student_id  = s.student_id
            LEFT JOIN companies c ON i.company_id   = c.company_id
            {where_clause}
            ORDER BY {sort_col} {order_dir}
        """, tuple(params) if params else None)
        return render_template('admin/internships.html', internships=internships_list, search_query=search_query, sort_by=sort_by, order=order)
    except Exception as e:
        logger.error(f"Error loading internships: {e}", exc_info=True)
        flash('Error loading internships!', 'danger')
        return render_template('admin/internships.html', internships=[])


@internships_bp.route('/create', methods=['GET', 'POST'])
def create_internship():
    """Create new internship."""
    if request.method == 'POST':
        try:
            title      = request.form.get('title', '').strip()
            company_id = request.form.get('company_id', '').strip()
            student_id = request.form.get('student_id', '').strip()
            duration   = request.form.get('duration', '').strip()
            stipend    = request.form.get('stipend', '').strip()
            start_date = request.form.get('start_date', '').strip()
            end_date   = request.form.get('end_date', '').strip()
            description = request.form.get('description', '').strip()

            if not all([title, company_id, student_id, duration]):
                flash("Title, company, student, and duration are required.", "danger")
                return redirect(url_for('internships.create_internship'))

            query = """
                INSERT INTO internships
                  (title, company_id, student_id, duration_months, stipend, start_date, end_date, description)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """
            connection = Database.get_connection()
            try:
                cursor = connection.cursor()
                cursor.execute(query, (
                    title, int(company_id) if company_id else None,
                    int(student_id), int(duration),
                    float(stipend) if stipend else None,
                    start_date or None, end_date or None,
                    description or None
                ))
                connection.commit()
                new_id = cursor.lastrowid
                cursor.close()
                logger.info(f"[DB] Inserted internship ID: {new_id} — {title}")
                print(f"[DB] Inserted internship ID: {new_id} — title={title}, student_id={student_id}")
            finally:
                if connection and connection.is_connected():
                    connection.close()

            flash(f'Internship created successfully! (ID: {new_id})', 'success')
            return redirect(url_for('internships.internships'))
        except ValueError:
            flash("Duration/Stipend must be valid numbers.", "danger")
            return redirect(url_for('internships.create_internship'))
        except Exception as e:
            logger.error(f"Error creating internship: {e}", exc_info=True)
            flash('Error creating internship!', 'danger')

    students  = Database.execute_query(
        "SELECT student_id, name, email FROM students ORDER BY name LIMIT 500"
    )
    companies = Database.execute_query(
        "SELECT company_id, company_name FROM companies ORDER BY company_name"
    )
    return render_template('admin/create_internship.html', students=students, companies=companies)


@internships_bp.route('/<int:internship_id>/edit', methods=['GET', 'POST'])
def edit_internship(internship_id):
    """Edit internship."""
    if request.method == 'POST':
        try:
            title      = request.form.get('title', '').strip()
            company_id = request.form.get('company_id', '').strip()
            student_id = request.form.get('student_id', '').strip()
            duration   = request.form.get('duration', '').strip()
            stipend    = request.form.get('stipend', '').strip()
            start_date = request.form.get('start_date', '').strip()
            end_date   = request.form.get('end_date', '').strip()
            description = request.form.get('description', '').strip()
            status     = request.form.get('status', '').strip()

            if not all([title, company_id, student_id, duration, status]):
                flash("Title, company, student, duration, and status are required.", "danger")
                return redirect(url_for('internships.edit_internship', internship_id=internship_id))

            query = """
                UPDATE internships
                SET title=%s, company_id=%s, student_id=%s, duration_months=%s,
                    stipend=%s, start_date=%s, end_date=%s, description=%s, status=%s
                WHERE internship_id=%s
            """
            Database.execute_update(query, (
                title, int(company_id) if company_id else None,
                int(student_id), int(duration),
                float(stipend) if stipend else None,
                start_date or None, end_date or None,
                description or None, status, internship_id
            ))
            logger.info(f"[DB] Updated internship ID: {internship_id}")
            print(f"[DB] Updated internship ID: {internship_id}")
            flash('Internship updated successfully!', 'success')
            return redirect(url_for('internships.internships'))
        except ValueError:
            flash("Duration/Stipend must be valid numbers.", "danger")
            return redirect(url_for('internships.edit_internship', internship_id=internship_id))
        except Exception as e:
            logger.error(f"Error updating internship {internship_id}: {e}", exc_info=True)
            flash('Error updating internship!', 'danger')

    internship = Database.execute_query(
        "SELECT i.*, s.name as student_name FROM internships i LEFT JOIN students s ON i.student_id=s.student_id WHERE i.internship_id=%s",
        (internship_id,)
    )
    if not internship:
        flash('Internship not found!', 'danger')
        return redirect(url_for('internships.internships'))
    students = Database.execute_query(
        "SELECT student_id, name, email FROM students ORDER BY name LIMIT 500"
    )
    return render_template('admin/edit_internship.html',
                           internship=internship[0], students=students)


@internships_bp.route('/<int:internship_id>/delete', methods=['POST'])
def delete_internship(internship_id):
    """Delete internship."""
    try:
        Database.execute_update("DELETE FROM internships WHERE internship_id=%s", (internship_id,))
        logger.info(f"[DB] Deleted internship ID: {internship_id}")
        print(f"[DB] Deleted internship ID: {internship_id}")
        flash('Internship deleted successfully!', 'success')
    except Exception as e:
        logger.error(f"Error deleting internship {internship_id}: {e}", exc_info=True)
        flash('Error deleting internship!', 'danger')
    return redirect(url_for('internships.internships'))
