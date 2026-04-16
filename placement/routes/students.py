"""
Students Blueprint — uses student_service and the canonical v2 schema tables.
Tables: students, departments, student_skills, resumes
"""
import os
import re
import logging
from datetime import datetime
from werkzeug.utils import secure_filename
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from placement.db import Database
from placement.services import student_service

logger = logging.getLogger(__name__)
students_bp = Blueprint('students', __name__)

ALLOWED_EXTENSIONS = {'pdf', 'doc', 'docx'}


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


# ─────────────────────────────────────────────
#  LIST  (paginated + searchable)
# ─────────────────────────────────────────────
@students_bp.route('/')
def students():
    """Manage Students — paginated list with search."""
    try:
        page = request.args.get('page', 1, type=int)
        search_query = request.args.get('q', '').strip()
        sort_by = request.args.get('sort_by', 'student_id')
        order = request.args.get('order', 'desc')
        students_list, total, total_pages = student_service.get_students_paginated(
            search_query=search_query, page=page, sort_by=sort_by, order=order
        )
        return render_template(
            'admin/students.html',
            students=students_list,
            page=page,
            total_pages=total_pages,
            total=total,
            search_query=search_query,
            sort_by=sort_by,
            order=order,
        )
    except Exception as e:
        logger.error(f"Error loading students: {e}", exc_info=True)
        flash("Error loading students list.", "danger")
        return render_template('admin/students.html', students=[], page=1, total_pages=1, total=0, search_query='')


# ─────────────────────────────────────────────
#  CREATE
# ─────────────────────────────────────────────
@students_bp.route('/create', methods=['GET', 'POST'])
def create_student():
    """Create a new student."""
    try:
        if request.method == 'POST':
            name     = request.form.get('name', '').strip()
            email    = request.form.get('email', '').strip()
            phone    = request.form.get('phone', '').strip()
            dept_id  = request.form.get('dept_id')
            roll_no  = request.form.get('roll_number', '').strip()
            passout  = request.form.get('passout_year', '').strip()

            # --- Validation ---
            errors = []
            if not name:
                errors.append("Name is required.")
            if not email or not re.match(r"[^@]+@[^@]+\.[^@]+", email):
                errors.append("Valid email is required.")
            if not dept_id:
                errors.append("Department is required.")
            if errors:
                for e in errors:
                    flash(e, "danger")
                departments = student_service.get_all_departments()
                return render_template('admin/create_student.html', departments=departments)

            new_id = student_service.create_student(
                name, email, phone or None,
                dept_id, roll_no or None,
                int(passout) if passout else None
            )
            flash(f'Student created successfully! (ID: {new_id})', 'success')
            return redirect(url_for('students.students'))

        departments = student_service.get_all_departments()
        return render_template('admin/create_student.html', departments=departments)
    except Exception as e:
        logger.error(f"Error creating student: {e}", exc_info=True)
        flash("An error occurred while creating the student.", "danger")
        return redirect(url_for('students.students'))


# ─────────────────────────────────────────────
#  EDIT
# ─────────────────────────────────────────────
@students_bp.route('/<int:student_id>/edit', methods=['GET', 'POST'])
def edit_student(student_id):
    """Edit existing student."""
    try:
        if request.method == 'POST':
            name    = request.form.get('name', '').strip()
            email   = request.form.get('email', '').strip()
            phone   = request.form.get('phone', '').strip()
            dept_id = request.form.get('dept_id')
            roll_no = request.form.get('roll_number', '').strip()
            passout = request.form.get('passout_year', '').strip()

            errors = []
            if not name:
                errors.append("Name is required.")
            if not email or not re.match(r"[^@]+@[^@]+\.[^@]+", email):
                errors.append("Valid email is required.")
            if not dept_id:
                errors.append("Department is required.")
            if errors:
                for err in errors:
                    flash(err, "danger")
                return redirect(url_for('students.edit_student', student_id=student_id))

            student_service.update_student(
                student_id, name, email, phone or None,
                dept_id, roll_no or None,
                int(passout) if passout else None
            )
            flash('Student updated successfully!', 'success')
            return redirect(url_for('students.students'))

        student = student_service.get_student_by_id(student_id)
        if not student:
            flash('Student not found!', 'danger')
            return redirect(url_for('students.students'))

        departments = student_service.get_all_departments()
        return render_template('admin/edit_student.html', student=student, departments=departments)
    except Exception as e:
        logger.error(f"Error editing student {student_id}: {e}", exc_info=True)
        flash("An error occurred while saving the student.", "danger")
        return redirect(url_for('students.students'))


# ─────────────────────────────────────────────
#  DELETE
# ─────────────────────────────────────────────
@students_bp.route('/<int:student_id>/delete', methods=['POST'])
def delete_student(student_id):
    """Delete student."""
    try:
        student_service.delete_student(student_id)
        flash('Student deleted successfully!', 'success')
    except Exception as e:
        logger.error(f"Error deleting student {student_id}: {e}", exc_info=True)
        flash("Error deleting student.", "danger")
    return redirect(url_for('students.students'))


# ─────────────────────────────────────────────
#  VIEW (detail page)
# ─────────────────────────────────────────────
@students_bp.route('/<int:student_id>')
def view_student(student_id):
    """View student profile with skills and placement info."""
    try:
        student = student_service.get_student_by_id(student_id)
        if not student:
            flash('Student not found!', 'danger')
            return redirect(url_for('students.students'))

        skills = Database.execute_query("""
            SELECT s.skill_name, ss.proficiency
            FROM student_skills ss
            JOIN skills s ON ss.skill_id = s.skill_id
            WHERE ss.student_id = %s
        """, (student_id,))

        placement = Database.execute_query("""
            SELECT pr.*, c.company_name
            FROM placement_results pr
            JOIN companies c ON pr.company_id = c.company_id
            WHERE pr.student_id = %s
            ORDER BY pr.result_id DESC LIMIT 1
        """, (student_id,))

        academics = [student] if student else None
        resume = student_service.get_student_resume(student_id)

        return render_template('admin/view_student.html',
                               student=student,
                               skills=skills,
                               placement=placement[0] if placement else None,
                               academics=academics[0] if academics else None,
                               resume=resume)
    except Exception as e:
        logger.error(f"Error viewing student {student_id}: {e}", exc_info=True)
        flash("Error loading student profile.", "danger")
        return redirect(url_for('students.students'))


# ─────────────────────────────────────────────
#  ELIGIBLE COMPANIES
# ─────────────────────────────────────────────
@students_bp.route('/<int:student_id>/eligible-companies')
def eligible_companies(student_id):
    """View eligible companies for a specific student."""
    try:
        student = student_service.get_student_by_id(student_id)
        if not student:
            flash('Student not found!', 'danger')
            return redirect(url_for('students.students'))

        # Get CGPA from student model directly
        cgpa = float(student['cgpa']) if student and student.get('cgpa') else 0.0
        eligible = student_service.get_eligible_companies(student_id, cgpa)
        return render_template('student/eligible_companies.html',
                               student=student, companies=eligible, cgpa=cgpa)
    except Exception as e:
        logger.error(f"Error fetching eligible companies for {student_id}: {e}", exc_info=True)
        flash("Error fetching eligible companies.", "danger")
        return redirect(url_for('students.students'))


# ─────────────────────────────────────────────
#  UPLOAD RESUME
# ─────────────────────────────────────────────
@students_bp.route('/<int:student_id>/resume', methods=['POST'])
def upload_resume(student_id):
    """Upload/replace resume for student."""
    try:
        if 'resume' not in request.files:
            flash('No file selected', 'danger')
            return redirect(url_for('students.edit_student', student_id=student_id))

        file = request.files['resume']
        if file.filename == '' or not allowed_file(file.filename):
            flash('Please upload a PDF, DOC, or DOCX file.', 'danger')
            return redirect(url_for('students.edit_student', student_id=student_id))

        from flask import current_app
        filename = secure_filename(f"{student_id}_{file.filename}")
        save_path = os.path.join(current_app.static_folder, 'uploads', 'resumes', filename)
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        file.save(save_path)

        student_service.upsert_resume(student_id, filename, datetime.now())
        flash('Resume uploaded successfully!', 'success')
    except Exception as e:
        logger.error(f"Error uploading resume for {student_id}: {e}", exc_info=True)
        flash("Error uploading resume.", "danger")
    return redirect(url_for('students.edit_student', student_id=student_id))
