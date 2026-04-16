"""
Fixed Interview Rounds Management Routes
Handles CRUD operations for interview rounds using correct table
"""
import logging
from flask import Blueprint, render_template, request, redirect, url_for, flash
from placement.db import Database

logger = logging.getLogger(__name__)

interview_rounds_fixed_bp = Blueprint('interview_rounds_fixed', __name__)

@interview_rounds_fixed_bp.route('/interview-rounds-fixed')
def interview_rounds_fixed():
    """Manage Interview Rounds - List all interview rounds"""
    try:
        rounds_list = Database.execute_query("""
            SELECT ir.round_id, ir.round_name, ir.company_id, ir.created_at,
                   c.company_name
            FROM interview_round ir
            JOIN company c ON ir.company_id = c.company_id
            ORDER BY ir.created_at DESC
        """)
        return render_template('admin/interview_rounds_fixed.html', rounds=rounds_list)
    except Exception as e:
        logger.error(f"Error loading interview rounds: {e}", exc_info=True)
        flash('Error loading interview rounds!', 'danger')
        return render_template('admin/interview_rounds_fixed.html', rounds=[])

@interview_rounds_fixed_bp.route('/interview-rounds-fixed/create', methods=['GET', 'POST'])
def create_interview_round_fixed():
    """Create new interview round"""
    if request.method == 'POST':
        try:
            round_name = request.form.get('round_name', '').strip()
            company_id = request.form.get('company_id', '').strip()
            
            if not all([round_name, company_id]):
                flash("Round name and company are required.", "danger")
                return redirect(url_for('interview_rounds_fixed.create_interview_round_fixed'))
            
            query = """
                INSERT INTO interview_round (round_name, company_id) 
                VALUES (%s, %s)
            """
            Database.execute_update(query, (round_name, company_id))
            
            flash('Interview round created successfully!', 'success')
            return redirect(url_for('interview_rounds_fixed.interview_rounds_fixed'))
            
        except Exception as e:
            logger.error(f"Error creating interview round: {e}", exc_info=True)
            flash('Error creating interview round!', 'danger')
    
    try:
        companies = Database.execute_query("SELECT company_id, company_name FROM company ORDER BY company_name")
    except:
        companies = []
    
    return render_template('admin/create_interview_round_fixed.html', companies=companies)

@interview_rounds_fixed_bp.route('/interview-rounds-fixed/<int:round_id>/edit', methods=['GET', 'POST'])
def edit_interview_round_fixed(round_id):
    """Edit interview round"""
    if request.method == 'POST':
        try:
            round_name = request.form.get('round_name', '').strip()
            company_id = request.form.get('company_id', '').strip()
            
            if not all([round_name, company_id]):
                flash("Round name and company are required.", "danger")
                return redirect(url_for('interview_rounds_fixed.edit_interview_round_fixed', round_id=round_id))
            
            query = """
                UPDATE interview_round 
                SET round_name=%s, company_id=%s 
                WHERE round_id=%s
            """
            Database.execute_update(query, (round_name, company_id, round_id))
            
            flash('Interview round updated successfully!', 'success')
            return redirect(url_for('interview_rounds_fixed.interview_rounds_fixed'))
            
        except Exception as e:
            logger.error(f"Error updating interview round: {e}", exc_info=True)
            flash('Error updating interview round!', 'danger')
    
    try:
        round_record = Database.execute_query("""
            SELECT ir.*, c.company_name
            FROM interview_round ir
            JOIN company c ON ir.company_id = c.company_id
            WHERE ir.round_id=%s
        """, (round_id,))
        
        if not round_record:
            flash('Interview round not found!', 'danger')
            return redirect(url_for('interview_rounds_fixed.interview_rounds_fixed'))
        
        companies = Database.execute_query("SELECT company_id, company_name FROM company ORDER BY company_name")
        return render_template('admin/edit_interview_round_fixed.html', 
                             round_data=round_record[0], companies=companies)
    except Exception as e:
        logger.error(f"Error loading interview round: {e}", exc_info=True)
        flash('Error loading interview round!', 'danger')
        return redirect(url_for('interview_rounds_fixed.interview_rounds_fixed'))

@interview_rounds_fixed_bp.route('/interview-rounds-fixed/<int:round_id>/delete', methods=['POST'])
def delete_interview_round_fixed(round_id):
    """Delete interview round"""
    try:
        Database.execute_update("DELETE FROM interview_round WHERE round_id=%s", (round_id,))
        flash('Interview round deleted successfully!', 'success')
    except Exception as e:
        logger.error(f"Error deleting interview round: {e}", exc_info=True)
        flash('Error deleting interview round!', 'danger')
    
    return redirect(url_for('interview_rounds_fixed.interview_rounds_fixed'))
