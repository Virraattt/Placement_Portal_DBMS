import os
import re
import logging
from datetime import datetime
from werkzeug.utils import secure_filename
from flask import Blueprint, render_template, request, redirect, url_for, flash
from placement.db import Database

logger = logging.getLogger(__name__)
students_bp = Blueprint('students', __name__)

@students_bp.route('/admin/students')
def students():
    """Manage Students - List all students"""
    try:
        page = request.args.get('page', 1, type=int)
        search_query = request.args.get('q', '').strip()
        limit = 50
        offset = (page - 1) * limit
        
        where_clause = ""
        params = []
        
        if search_query:
            where_clause = "WHERE s.name LIKE %s OR s.email LIKE %s OR d.dept_name LIKE %s"
            search_param = f"%{search_query}%"
            params.extend([search_param, search_param, search_param])
            
        count_query = f"""
            SELECT COUNT(*) as total 
            FROM student s
            LEFT JOIN department d ON s.dept_id = d.dept_id
            {where_clause}
        """
        count_result = Database.execute_query(count_query, tuple(params) if params else None)
        total_students = count_result[0]['total'] if count_result else 0
        total_pages = (total_students + limit - 1) // limit if limit > 0 else 1
        
        list_query = f"""
            SELECT s.student_id, s.name, s.email, s.cgpa, d.dept_name
            FROM student s
            LEFT JOIN department d ON s.dept_id = d.dept_id
            {where_clause}
            LIMIT %s OFFSET %s
        """
        list_params = params + [limit, offset]
        
        students_list = Database.execute_query(list_query, tuple(list_params))
        
        return render_template('admin/students.html', students=students_list, page=page, total_pages=total_pages, search_query=search_query)
    except Exception as e:
        logger.error(f"Error loading students: {e}", exc_info=True)
        flash("An unexpected error occurred while loading the students list.", "danger")
        return render_template('admin/students.html', students=[], page=1, total_pages=1, search_query='')

@students_bp.route('/admin/students/create', methods=['GET', 'POST'])
def create_student():
    """Create new student"""
    try:
        if request.method == 'POST':
            name = request.form.get('name', '').strip()
            email = request.form.get('email', '').strip()
            cgpa = request.form.get('cgpa', '').strip()
            dept_id = request.form.get('dept_id')
            
            if not name or not email or not cgpa or not dept_id:
                flash("All fields are required.", "danger")
                return redirect(url_for('students.create_student'))
                
            if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
                flash("Invalid email format.", "danger")
                return redirect(url_for('students.create_student'))
                
            try:
                cgpa_val = float(cgpa)
                if cgpa_val < 0 or cgpa_val > 10:
                    flash("CGPA must be between 0 and 10.", "danger")
                    return redirect(url_for('students.create_student'))
            except ValueError:
                flash("CGPA must be a valid number.", "danger")
                return redirect(url_for('students.create_student'))
            
            query = "INSERT INTO student (name, email, cgpa, dept_id) VALUES (%s, %s, %s, %s)"
            Database.execute_update(query, (name, email, cgpa_val, dept_id))
            
            flash('Student created successfully!', 'success')
            return redirect(url_for('students.students'))
        
        departments = Database.execute_query("SELECT dept_id, dept_name FROM department")
        return render_template('admin/create_student.html', departments=departments)
    except Exception as e:
        logger.error(f"Error creating student: {e}", exc_info=True)
        flash("An unexpected error occurred while creating the student.", "danger")
        return redirect(url_for('students.students'))

@students_bp.route('/admin/students/<int:student_id>/edit', methods=['GET', 'POST'])
def edit_student(student_id):
    """Edit existing student"""
    try:
        if request.method == 'POST':
            name = request.form.get('name', '').strip()
            email = request.form.get('email', '').strip()
            cgpa = request.form.get('cgpa', '').strip()
            dept_id = request.form.get('dept_id')
            
            if not name or not email or not cgpa or not dept_id:
                flash("All fields are required.", "danger")
                return redirect(url_for('students.edit_student', student_id=student_id))
                
            if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
                flash("Invalid email format.", "danger")
                return redirect(url_for('students.edit_student', student_id=student_id))
                
            try:
                cgpa_val = float(cgpa)
                if cgpa_val < 0 or cgpa_val > 10:
                    flash("CGPA must be between 0 and 10.", "danger")
                    return redirect(url_for('students.edit_student', student_id=student_id))
            except ValueError:
                flash("CGPA must be a valid number.", "danger")
                return redirect(url_for('students.edit_student', student_id=student_id))
            
            query = "UPDATE student SET name=%s, email=%s, cgpa=%s, dept_id=%s WHERE student_id=%s"
            Database.execute_update(query, (name, email, cgpa_val, dept_id, student_id))
            
            flash('Student updated successfully!', 'success')
            return redirect(url_for('students.students'))
        
        student = Database.execute_query("SELECT * FROM student WHERE student_id=%s", (student_id,))
        departments = Database.execute_query("SELECT dept_id, dept_name FROM department")
        
        if not student:
            flash('Student not found!', 'danger')
            return redirect(url_for('students.students'))
        
        return render_template('admin/edit_student.html', student=student[0], departments=departments)
    except Exception as e:
        logger.error(f"Error editing student: {e}", exc_info=True)
        flash("An unexpected error occurred while saving the student.", "danger")
        return redirect(url_for('students.students'))

@students_bp.route('/admin/students/<int:student_id>/delete', methods=['POST'])
def delete_student(student_id):
    """Delete student"""
    try:
        Database.execute_update("DELETE FROM student WHERE student_id=%s", (student_id,))
        flash('Student deleted successfully!', 'success')
    except Exception as e:
        logger.error(f"Error deleting student: {e}", exc_info=True)
        flash("An unexpected error occurred while deleting the student.", "danger")
    
    return redirect(url_for('students.students'))

@students_bp.route('/admin/students/<int:student_id>/eligible-companies')
def eligible_companies(student_id):
    """View eligible companies for a specific student"""
    try:
        student = Database.execute_query("SELECT student_id, name, cgpa FROM student WHERE student_id=%s", (student_id,))
        if not student:
            flash('Student not found!', 'danger')
            return redirect(url_for('students.students'))
            
        student_data = student[0]
        
        eligible = Database.execute_query("""
            SELECT DISTINCT c.company_id, c.company_name, c.min_cgpa 
            FROM company c
            JOIN company_skill cs ON c.company_id = cs.company_id
            JOIN student_skill ss ON cs.skill_id = ss.skill_id
            WHERE ss.student_id = %s AND c.min_cgpa <= %s
            ORDER BY c.min_cgpa ASC
        """, (student_id, student_data['cgpa']))
        
        return render_template('student/eligible_companies.html', student=student_data, companies=eligible)
    except Exception as e:
        logger.error(f"Error fetching eligible companies: {e}", exc_info=True)
        flash("An unexpected error occurred while fetching eligible companies.", "danger")
        return redirect(url_for('students.students'))

@students_bp.route('/admin/students/<int:student_id>/resume', methods=['POST'])
def upload_resume(student_id):
    """Upload resume for student"""
    try:
        if 'resume' not in request.files:
            flash('No resume file part', 'danger')
            return redirect(url_for('students.edit_student', student_id=student_id))
            
        file = request.files['resume']
        if file.filename == '':
            flash('No selected file', 'danger')
            return redirect(url_for('students.edit_student', student_id=student_id))
            
        if file:
            filename = secure_filename(f"{student_id}_{file.filename}")
            save_path = os.path.join('uploads', 'resumes', filename)
            file.save(save_path)
            
            upload_date = datetime.now()
            
            existing = Database.execute_query("SELECT resume_id FROM resume WHERE student_id=%s", (student_id,))
            if existing:
                Database.execute_update(
                    "UPDATE resume SET filename=%s, upload_date=%s WHERE student_id=%s", 
                    (filename, upload_date, student_id)
                )
            else:
                Database.execute_update(
                    "INSERT INTO resume (student_id, filename, upload_date) VALUES (%s, %s, %s)", 
                    (student_id, filename, upload_date)
                )
                
            flash('Resume uploaded successfully!', 'success')
            
    except Exception as e:
        logger.error(f"Error uploading resume: {e}", exc_info=True)
        flash("An unexpected error occurred while uploading the resume.", "danger")
        
    return redirect(url_for('students.edit_student', student_id=student_id))
