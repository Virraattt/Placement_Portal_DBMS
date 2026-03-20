import logging
from flask import Blueprint, render_template, request, redirect, url_for, flash
from placement.db import Database

logger = logging.getLogger(__name__)
placements_bp = Blueprint('placements', __name__)

@placements_bp.route('/admin/placements')
def placements():
    """Manage Placements"""
    try:
        placements_list = Database.execute_query("""
            SELECT pr.result_id, s.name as student_name, c.company_name, pr.rank_no, pr.status
            FROM placement_result pr
            INNER JOIN student s ON pr.student_id = s.student_id
            INNER JOIN company c ON pr.company_id = c.company_id
            ORDER BY pr.result_id DESC
        """)
        return render_template('admin/placements.html', placements=placements_list)
    except Exception as e:
        logger.error(f"Error loading placements: {e}", exc_info=True)
        flash("An unexpected error occurred while loading placements.", "danger")
        return render_template('admin/placements.html', placements=[])

@placements_bp.route('/admin/placements/create', methods=['GET', 'POST'])
def create_placement():
    """Create new placement"""
    try:
        if request.method == 'POST':
            student_id = request.form.get('student_id')
            company_id = request.form.get('company_id')
            rank_no = request.form.get('rank_no', '').strip()
            status = request.form.get('status', '').strip()
            
            if not student_id or not company_id or not status:
                flash("Student, Company, and Status are required fields.", "danger")
                return redirect(url_for('placements.create_placement'))
                
            query = "INSERT INTO placement_result (student_id, company_id, rank_no, status) VALUES (%s, %s, %s, %s)"
            Database.execute_update(query, (student_id, company_id, rank_no if rank_no else None, status))
            
            flash('Placement created successfully!', 'success')
            return redirect(url_for('placements.placements'))
        
        students = Database.execute_query("SELECT student_id, name FROM student")
        companies = Database.execute_query("SELECT company_id, company_name FROM company")
        return render_template('admin/create_placement.html', students=students, companies=companies)
    except Exception as e:
        logger.error(f"Error creating placement: {e}", exc_info=True)
        flash("An unexpected error occurred while creating the placement.", "danger")
        return redirect(url_for('placements.create_placement'))

@placements_bp.route('/admin/placements/<int:result_id>/delete', methods=['POST'])
def delete_placement(result_id):
    """Delete placement"""
    try:
        Database.execute_update("DELETE FROM placement_result WHERE result_id=%s", (result_id,))
        flash('Placement deleted successfully!', 'success')
    except Exception as e:
        logger.error(f"Error deleting placement: {e}", exc_info=True)
        flash("An unexpected error occurred while deleting the placement.", "danger")
    
    return redirect(url_for('placements.placements'))
