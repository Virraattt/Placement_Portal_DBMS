"""
Student Placement Details Management Routes
Handles CRUD operations for student placement details
"""
import logging
from flask import Blueprint, render_template, request, redirect, url_for, flash
from placement.db import Database

logger = logging.getLogger(__name__)

placement_details_bp = Blueprint('placement_details', __name__)

@placement_details_bp.route('/placement-details')
def placement_details():
    """Manage Placement Details - List all placement records"""
    try:
        placements_list = Database.execute_query("""
            SELECT 
                sp.placement_id,
                sd.name as student_name,
                sd.email as student_email,
                sd.branch,
                c.company_name,
                sp.year,
                sp.salary
            FROM student_placement_details sp
            JOIN student_details sd ON sp.userid = sd.userid
            JOIN company c ON sp.company_id = c.company_id
            ORDER BY sp.year DESC, sp.salary DESC
        """)
        return render_template('admin/placement_details.html', placements=placements_list)
    except Exception as e:
        logger.error(f"Error loading placement details: {e}", exc_info=True)
        flash('Error loading placement details!', 'danger')
        return render_template('admin/placement_details.html', placements=[])

@placement_details_bp.route('/placement-details/create', methods=['GET', 'POST'])
def create_placement_details():
    """Create new placement record"""
    if request.method == 'POST':
        try:
            userid = request.form.get('userid', '').strip()
            company_id = request.form.get('company_id', '').strip()
            year = request.form.get('year', '').strip()
            salary = request.form.get('salary', '').strip()
            
            if not all([userid, company_id, year]):
                flash("Student, Company, and Year are required.", "danger")
                return redirect(url_for('placement_details.create_placement_details'))
            
            # Convert to appropriate types
            userid = int(userid)
            company_id = int(company_id)
            year = int(year)
            salary = int(salary) if salary else None
            
            query = """
                INSERT INTO student_placement_details (userid, company_id, year, salary) 
                VALUES (%s, %s, %s, %s)
            """
            Database.execute_update(query, (userid, company_id, year, salary))
            
            flash('Placement record created successfully!', 'success')
            return redirect(url_for('placement_details.placement_details'))
            
        except ValueError as e:
            flash("Invalid numeric values. Please check your input.", "danger")
            return redirect(url_for('placement_details.create_placement_details'))
        except Exception as e:
            logger.error(f"Error creating placement details: {e}", exc_info=True)
            flash('Error creating placement record!', 'danger')
    
    # Get lists for dropdowns
    try:
        students = Database.execute_query("""
            SELECT userid, name, email, branch 
            FROM student_details 
            ORDER BY name
        """)
        companies = Database.execute_query("""
            SELECT company_id, company_name 
            FROM company 
            ORDER BY company_name
        """)
    except:
        students = []
        companies = []
    
    return render_template('admin/create_placement_details.html', 
                         students=students, companies=companies)

@placement_details_bp.route('/placement-details/<int:placement_id>/edit', methods=['GET', 'POST'])
def edit_placement_details(placement_id):
    """Edit placement record"""
    if request.method == 'POST':
        try:
            userid = request.form.get('userid', '').strip()
            company_id = request.form.get('company_id', '').strip()
            year = request.form.get('year', '').strip()
            salary = request.form.get('salary', '').strip()
            
            if not all([userid, company_id, year]):
                flash("Student, Company, and Year are required.", "danger")
                return redirect(url_for('placement_details.edit_placement_details', placement_id=placement_id))
            
            # Convert to appropriate types
            userid = int(userid)
            company_id = int(company_id)
            year = int(year)
            salary = int(salary) if salary else None
            
            query = """
                UPDATE student_placement_details 
                SET userid=%s, company_id=%s, year=%s, salary=%s
                WHERE placement_id=%s
            """
            Database.execute_update(query, (userid, company_id, year, salary, placement_id))
            
            flash('Placement record updated successfully!', 'success')
            return redirect(url_for('placement_details.placement_details'))
            
        except ValueError as e:
            flash("Invalid numeric values. Please check your input.", "danger")
            return redirect(url_for('placement_details.edit_placement_details', placement_id=placement_id))
        except Exception as e:
            logger.error(f"Error updating placement details: {e}", exc_info=True)
            flash('Error updating placement record!', 'danger')
    
    try:
        placement_record = Database.execute_query("""
            SELECT sp.*, sd.name as student_name, c.company_name
            FROM student_placement_details sp
            JOIN student_details sd ON sp.userid = sd.userid
            JOIN company c ON sp.company_id = c.company_id
            WHERE sp.placement_id=%s
        """, (placement_id,))
        
        if not placement_record:
            flash('Placement record not found!', 'danger')
            return redirect(url_for('placement_details.placement_details'))
        
        # Get lists for dropdowns
        students = Database.execute_query("""
            SELECT userid, name, email, branch 
            FROM student_details 
            ORDER BY name
        """)
        companies = Database.execute_query("""
            SELECT company_id, company_name 
            FROM company 
            ORDER BY company_name
        """)
        
        return render_template('admin/edit_placement_details.html', 
                             placement=placement_record[0], 
                             students=students, 
                             companies=companies)
    except Exception as e:
        logger.error(f"Error loading placement record: {e}", exc_info=True)
        flash('Error loading placement record!', 'danger')
        return redirect(url_for('placement_details.placement_details'))

@placement_details_bp.route('/placement-details/<int:placement_id>/delete', methods=['POST'])
def delete_placement_details(placement_id):
    """Delete placement record"""
    try:
        Database.execute_update("DELETE FROM student_placement_details WHERE placement_id=%s", (placement_id,))
        flash('Placement record deleted successfully!', 'success')
    except Exception as e:
        logger.error(f"Error deleting placement details: {e}", exc_info=True)
        flash('Error deleting placement record!', 'danger')
    
    return redirect(url_for('placement_details.placement_details'))

@placement_details_bp.route('/placement-details/<int:placement_id>/view', methods=['POST'])
def log_faculty_view(placement_id):
    """Log faculty viewing of placement record"""
    try:
        # This would typically get the faculty ID from session
        # For now, using a placeholder
        staff_userid = 1  # This should come from session
        
        query = """
            INSERT INTO faculty_views_placement (staff_userid, placement_id, viewed_on) 
            VALUES (%s, %s, CURRENT_TIMESTAMP)
            ON DUPLICATE KEY UPDATE viewed_on = CURRENT_TIMESTAMP
        """
        Database.execute_update(query, (staff_userid, placement_id))
        
        return redirect(url_for('placement_details.placement_details'))
    except Exception as e:
        logger.error(f"Error logging faculty view: {e}", exc_info=True)
        return redirect(url_for('placement_details.placement_details'))
