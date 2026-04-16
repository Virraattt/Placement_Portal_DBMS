"""
Faculty Management Routes
Handles CRUD operations for faculty/staff management
"""
import logging
from flask import Blueprint, render_template, request, redirect, url_for, flash
from placement.db import Database

logger = logging.getLogger(__name__)

faculty_bp = Blueprint('faculty', __name__)

@faculty_bp.route('/')
def faculty():
    """Manage Faculty - List all faculty members"""
    try:
        faculty_list = Database.execute_query("""
            SELECT staff_userid, name, email, branch, phone_no, role 
            FROM faculty 
            ORDER BY name
        """)
        return render_template('admin/faculty.html', faculty=faculty_list)
    except Exception as e:
        logger.error(f"Error loading faculty: {e}", exc_info=True)
        flash('Error loading faculty data!', 'danger')
        return render_template('admin/faculty.html', faculty=[])

@faculty_bp.route('/create', methods=['GET', 'POST'])
def create_faculty():
    """Create new faculty member"""
    if request.method == 'POST':
        try:
            name = request.form.get('name', '').strip()
            email = request.form.get('email', '').strip()
            password = request.form.get('password', '').strip()
            branch = request.form.get('branch', '').strip()
            phone_no = request.form.get('phone_no', '').strip()
            role = request.form.get('role', '').strip()
            
            if not all([name, email, password, role]):
                flash("Name, email, password, and role are required.", "danger")
                return redirect(url_for('faculty.create_faculty'))
            
            query = """
                INSERT INTO faculty (name, email, password, branch, phone_no, role) 
                VALUES (%s, %s, %s, %s, %s, %s)
            """
            Database.execute_update(query, (name, email, password, branch, phone_no, role))
            
            flash('Faculty member created successfully!', 'success')
            return redirect(url_for('faculty.faculty'))
            
        except Exception as e:
            logger.error(f"Error creating faculty: {e}", exc_info=True)
            flash('Error creating faculty member!', 'danger')
    
    return render_template('admin/create_faculty.html')

@faculty_bp.route('/<int:faculty_id>/edit', methods=['GET', 'POST'])
def edit_faculty(faculty_id):
    """Edit faculty member"""
    if request.method == 'POST':
        try:
            name = request.form.get('name', '').strip()
            email = request.form.get('email', '').strip()
            password = request.form.get('password', '').strip()
            branch = request.form.get('branch', '').strip()
            phone_no = request.form.get('phone_no', '').strip()
            role = request.form.get('role', '').strip()
            
            if not all([name, email, role]):
                flash("Name, email, and role are required.", "danger")
                return redirect(url_for('faculty.edit_faculty', faculty_id=faculty_id))
            
            if password:
                query = """
                    UPDATE faculty 
                    SET name=%s, email=%s, password=%s, branch=%s, phone_no=%s, role=%s 
                    WHERE staff_userid=%s
                """
                Database.execute_update(query, (name, email, password, branch, phone_no, role, faculty_id))
            else:
                query = """
                    UPDATE faculty 
                    SET name=%s, email=%s, branch=%s, phone_no=%s, role=%s 
                    WHERE staff_userid=%s
                """
                Database.execute_update(query, (name, email, branch, phone_no, role, faculty_id))
            
            flash('Faculty member updated successfully!', 'success')
            return redirect(url_for('faculty.faculty'))
            
        except Exception as e:
            logger.error(f"Error updating faculty: {e}", exc_info=True)
            flash('Error updating faculty member!', 'danger')
    
    try:
        faculty_member = Database.execute_query(
            "SELECT * FROM faculty WHERE staff_userid=%s", 
            (faculty_id,)
        )
        
        if not faculty_member:
            flash('Faculty member not found!', 'danger')
            return redirect(url_for('faculty.faculty'))
        
        return render_template('admin/edit_faculty.html', faculty=faculty_member[0])
    except Exception as e:
        logger.error(f"Error loading faculty member: {e}", exc_info=True)
        flash('Error loading faculty member!', 'danger')
        return redirect(url_for('faculty.faculty'))

@faculty_bp.route('/<int:faculty_id>/delete', methods=['POST'])
def delete_faculty(faculty_id):
    """Delete faculty member"""
    try:
        Database.execute_update("DELETE FROM faculty WHERE staff_userid=%s", (faculty_id,))
        flash('Faculty member deleted successfully!', 'success')
    except Exception as e:
        logger.error(f"Error deleting faculty: {e}", exc_info=True)
        flash('Error deleting faculty member!', 'danger')
    
    return redirect(url_for('faculty.faculty'))

@faculty_bp.route('/views')
def faculty_views():
    """View faculty placement access logs"""
    try:
        views_data = Database.execute_query("""
            SELECT 
                f.name as faculty_name,
                f.email as faculty_email,
                f.role,
                sd.name as student_name,
                sd.email as student_email,
                c.company_name,
                sp.year,
                sp.salary,
                fvp.viewed_on
            FROM faculty_views_placement fvp
            JOIN faculty f ON fvp.staff_userid = f.staff_userid
            JOIN student_placement_details sp ON fvp.placement_id = sp.placement_id
            JOIN student_details sd ON sp.userid = sd.userid
            JOIN company c ON sp.company_id = c.company_id
            ORDER BY fvp.viewed_on DESC
        """)
        return render_template('admin/faculty_views.html', views=views_data)
    except Exception as e:
        logger.error(f"Error loading faculty views: {e}", exc_info=True)
        flash('Error loading faculty view data!', 'danger')
        return render_template('admin/faculty_views.html', views=[])
