import logging
from flask import Blueprint, render_template, request, redirect, url_for, flash
from placement.db import Database

logger = logging.getLogger(__name__)
skills_bp = Blueprint('skills', __name__)

@skills_bp.route('/')
def skills():
    """Manage Skills - List all skills"""
    try:
        skills_list = Database.execute_query("SELECT skill_id, skill_name FROM skill")
        return render_template('admin/skills.html', skills=skills_list)
    except Exception as e:
        logger.error(f"Error loading skills: {e}", exc_info=True)
        flash("An unexpected error occurred while loading skills. Please try again later.", "danger")
        return render_template('admin/skills.html', skills=[])

@skills_bp.route('/create', methods=['GET', 'POST'])
def create_skill():
    """Create new skill"""
    try:
        if request.method == 'POST':
            skill_name = request.form.get('skill_name', '').strip()
            if not skill_name:
                flash("Skill name is required.", "danger")
                return redirect(url_for('skills.create_skill'))
                
            query = "INSERT INTO skill (skill_name) VALUES (%s)"
            Database.execute_update(query, (skill_name,))
            
            flash('Skill created successfully!', 'success')
            return redirect(url_for('skills.skills'))
        
        return render_template('admin/create_skill.html')
    except Exception as e:
        logger.error(f"Error creating skill: {e}", exc_info=True)
        flash("An unexpected error occurred while creating the skill.", "danger")
        return redirect(url_for('skills.skills'))

@skills_bp.route('/<int:skill_id>/edit', methods=['GET', 'POST'])
def edit_skill(skill_id):
    """Edit existing skill"""
    try:
        if request.method == 'POST':
            skill_name = request.form.get('skill_name', '').strip()
            if not skill_name:
                flash("Skill name is required.", "danger")
                return redirect(url_for('skills.edit_skill', skill_id=skill_id))
                
            query = "UPDATE skill SET skill_name=%s WHERE skill_id=%s"
            Database.execute_update(query, (skill_name, skill_id))
            
            flash('Skill updated successfully!', 'success')
            return redirect(url_for('skills.skills'))
        
        skill = Database.execute_query("SELECT * FROM skill WHERE skill_id=%s", (skill_id,))
        if not skill:
            flash('Skill not found!', 'danger')
            return redirect(url_for('skills.skills'))
        
        return render_template('admin/edit_skill.html', skill=skill[0])
    except Exception as e:
        logger.error(f"Error editing skill: {e}", exc_info=True)
        flash("An unexpected error occurred while updating the skill.", "danger")
        return redirect(url_for('skills.skills'))

@skills_bp.route('/<int:skill_id>/delete', methods=['POST'])
def delete_skill(skill_id):
    """Delete skill"""
    try:
        Database.execute_update("DELETE FROM skill WHERE skill_id=%s", (skill_id,))
        flash('Skill deleted successfully!', 'success')
    except Exception as e:
        logger.error(f"Error deleting skill: {e}", exc_info=True)
        flash("An unexpected error occurred while deleting the skill.", "danger")
    
    return redirect(url_for('skills.skills'))
