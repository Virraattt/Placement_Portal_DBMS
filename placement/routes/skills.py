"""
Skills Blueprint — uses canonical v2 schema tables: skills, student_skills, company_skills
"""
import logging
from flask import Blueprint, render_template, request, redirect, url_for, flash
from placement.db import Database

logger = logging.getLogger(__name__)
skills_bp = Blueprint('skills', __name__)


@skills_bp.route('/')
def skills():
    """Manage Skills — list all skills with usage stats."""
    try:
        search_query = request.args.get('q', '').strip()
        sort_by = request.args.get('sort_by', 'skill_name')
        order = request.args.get('order', 'asc')

        where_clause = ""
        params = []
        if search_query:
            where_clause = "WHERE s.skill_name LIKE %s OR s.category LIKE %s"
            p = f"%{search_query}%"
            params.extend([p, p])

        valid_sorts = {
            'skill_id': 's.skill_id',
            'skill_name': 's.skill_name',
            'category': 's.category',
            'student_count': 'student_count',
            'company_count': 'company_count'
        }
        sort_col = valid_sorts.get(sort_by, 's.skill_name')
        order_dir = 'ASC' if order.lower() == 'asc' else 'DESC'

        skills_list = Database.execute_query(f"""
            SELECT s.skill_id, s.skill_name, s.category,
                   COUNT(DISTINCT ss.student_id) as student_count,
                   COUNT(DISTINCT cs.company_id) as company_count
            FROM skills s
            LEFT JOIN student_skills ss ON s.skill_id = ss.skill_id
            LEFT JOIN company_skills cs ON s.skill_id = cs.skill_id
            {where_clause}
            GROUP BY s.skill_id, s.skill_name, s.category
            ORDER BY {sort_col} {order_dir}
        """, tuple(params) if params else None)
        return render_template('admin/skills.html', skills=skills_list, search_query=search_query, sort_by=sort_by, order=order)
    except Exception as e:
        logger.error(f"Error loading skills: {e}", exc_info=True)
        flash("Error loading skills.", "danger")
        return render_template('admin/skills.html', skills=[])


@skills_bp.route('/create', methods=['GET', 'POST'])
def create_skill():
    """Create new skill."""
    try:
        if request.method == 'POST':
            skill_name = request.form.get('skill_name', '').strip()
            category   = request.form.get('category', '').strip()
            if not skill_name:
                flash("Skill name is required.", "danger")
                return redirect(url_for('skills.create_skill'))

            connection = Database.get_connection()
            try:
                cursor = connection.cursor()
                cursor.execute(
                    "INSERT INTO skills (skill_name, category) VALUES (%s, %s)",
                    (skill_name, category or None)
                )
                connection.commit()
                new_id = cursor.lastrowid
                cursor.close()
                logger.info(f"[DB] Inserted skill ID: {new_id} — {skill_name}")
                print(f"[DB] Inserted skill ID: {new_id} — {skill_name}")
            finally:
                if connection and connection.is_connected():
                    connection.close()

            flash(f'Skill created successfully! (ID: {new_id})', 'success')
            return redirect(url_for('skills.skills'))

        return render_template('admin/create_skill.html')
    except Exception as e:
        logger.error(f"Error creating skill: {e}", exc_info=True)
        flash("Error creating skill.", "danger")
        return redirect(url_for('skills.skills'))


@skills_bp.route('/<int:skill_id>/edit', methods=['GET', 'POST'])
def edit_skill(skill_id):
    """Edit existing skill."""
    try:
        if request.method == 'POST':
            skill_name = request.form.get('skill_name', '').strip()
            category   = request.form.get('category', '').strip()
            if not skill_name:
                flash("Skill name is required.", "danger")
                return redirect(url_for('skills.edit_skill', skill_id=skill_id))

            Database.execute_update(
                "UPDATE skills SET skill_name=%s, category=%s WHERE skill_id=%s",
                (skill_name, category or None, skill_id)
            )
            logger.info(f"[DB] Updated skill ID: {skill_id}")
            print(f"[DB] Updated skill ID: {skill_id}")
            flash('Skill updated successfully!', 'success')
            return redirect(url_for('skills.skills'))

        skill = Database.execute_query("SELECT * FROM skills WHERE skill_id=%s", (skill_id,))
        if not skill:
            flash('Skill not found!', 'danger')
            return redirect(url_for('skills.skills'))
        return render_template('admin/edit_skill.html', skill=skill[0])
    except Exception as e:
        logger.error(f"Error editing skill {skill_id}: {e}", exc_info=True)
        flash("Error updating skill.", "danger")
        return redirect(url_for('skills.skills'))


@skills_bp.route('/<int:skill_id>/delete', methods=['POST'])
def delete_skill(skill_id):
    """Delete skill."""
    try:
        Database.execute_update("DELETE FROM skills WHERE skill_id=%s", (skill_id,))
        logger.info(f"[DB] Deleted skill ID: {skill_id}")
        print(f"[DB] Deleted skill ID: {skill_id}")
        flash('Skill deleted successfully!', 'success')
    except Exception as e:
        logger.error(f"Error deleting skill {skill_id}: {e}", exc_info=True)
        flash("Error deleting skill.", "danger")
    return redirect(url_for('skills.skills'))
