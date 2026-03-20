import logging
from flask import Blueprint, render_template, request, redirect, url_for, flash
from placement.db import Database

logger = logging.getLogger(__name__)
interview_rounds_bp = Blueprint('interview_rounds', __name__)

@interview_rounds_bp.route('/')
def interview_rounds():
    """Manage Interview Rounds"""
    try:
        rounds = Database.execute_query("""
            SELECT ir.round_id, ir.round_name, c.company_name, ir.company_id
            FROM interview_round ir
            INNER JOIN company c ON ir.company_id = c.company_id
        """)
        return render_template('admin/interview_rounds.html', rounds=rounds)
    except Exception as e:
        logger.error(f"Error loading interview rounds: {e}", exc_info=True)
        flash("An unexpected error occurred while loading interview rounds.", "danger")
        return render_template('admin/interview_rounds.html', rounds=[])

@interview_rounds_bp.route('/create', methods=['GET', 'POST'])
def create_interview_round():
    """Create new interview round"""
    try:
        if request.method == 'POST':
            round_name = request.form.get('round_name', '').strip()
            company_id = request.form.get('company_id')
            
            if not round_name or not company_id:
                flash("Round name and associated company are required.", "danger")
                return redirect(url_for('interview_rounds.create_interview_round'))
                
            query = "INSERT INTO interview_round (round_name, company_id) VALUES (%s, %s)"
            Database.execute_update(query, (round_name, company_id))
            
            flash('Interview round created successfully!', 'success')
            return redirect(url_for('interview_rounds.interview_rounds'))
        
        companies = Database.execute_query("SELECT company_id, company_name FROM company")
        return render_template('admin/create_interview_round.html', companies=companies)
    except Exception as e:
        logger.error(f"Error creating interview round: {e}", exc_info=True)
        flash("An unexpected error occurred while creating the interview round.", "danger")
        return redirect(url_for('interview_rounds.interview_rounds'))

@interview_rounds_bp.route('/<int:round_id>/delete', methods=['POST'])
def delete_interview_round(round_id):
    """Delete interview round"""
    try:
        Database.execute_update("DELETE FROM interview_round WHERE round_id=%s", (round_id,))
        flash('Interview round deleted successfully!', 'success')
    except Exception as e:
        logger.error(f"Error deleting interview round: {e}", exc_info=True)
        flash("An unexpected error occurred while deleting the interview round.", "danger")
    
    return redirect(url_for('interview_rounds.interview_rounds'))
