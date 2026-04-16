"""
Verified Students Management Routes
Handles CRUD operations with comprehensive insert verification and logging
"""
import os
import re
import logging
from datetime import datetime
from werkzeug.utils import secure_filename
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from placement.db_verified import DatabaseVerified

logger = logging.getLogger(__name__)
students_bp = Blueprint('students', __name__)

@students_bp.route('/admin/students')
def students():
    """Manage Students - List all students with verification"""
    try:
        page = max(1, request.args.get('page', 1, type=int))
        search_query = request.args.get('q', '').strip()
        limit = 50
        offset = (page - 1) * limit
        
        where_clause = ""
        params = []
        
        if search_query and len(search_query) >= 2:
            safe_search = f"%{search_query.replace('%', '%%').replace('_', '%%')}%"
            where_clause = "WHERE (s.name LIKE %s OR s.email LIKE %s OR s.branch LIKE %s)"
            params.extend([safe_search, safe_search, safe_search])
        
        # Get total count
        count_query = f"""
            SELECT COUNT(*) as total 
            FROM student_details s
            {where_clause}
        """
        
        count_result = DatabaseVerified.execute_query(count_query, tuple(params) if params else None)
        total_students = count_result[0]['total'] if count_result else 0
        total_pages = max(1, (total_students + limit - 1) // limit) if limit > 0 else 1
        
        # Main query with pagination
        list_query = f"""
            SELECT 
                s.userid, s.name, s.email, s.branch, s.mobile, s.passout_yr, s.roll_no,
                sa.cgpa, sa.backlogs
            FROM student_details s
            LEFT JOIN student_academics sa ON s.userid = sa.userid
            {where_clause}
            ORDER BY s.userid DESC
            LIMIT %s OFFSET %s
        """
        
        list_params = params + [limit, offset]
        students_list = DatabaseVerified.execute_query(list_query, tuple(list_params) if list_params else None)
        
        return render_template('admin/students_verified.html', 
                           students=students_list, 
                           page=page, 
                           total_pages=total_pages, 
                           total_students=total_students,
                           search_query=search_query,
                           limit=limit)
                           
    except Exception as e:
        logger.error(f"Critical error in students route: {e}", exc_info=True)
        flash("A system error occurred while loading students. Please contact support.", "danger")
        return render_template('admin/students_verified.html', 
                           students=[], 
                           page=1, 
                           total_pages=1, 
                           search_query='',
                           total_students=0,
                           limit=50)

@students_bp.route('/admin/students/create', methods=['GET', 'POST'])
def create_student():
    """Create new student with comprehensive verification"""
    if request.method == 'POST':
        try:
            # Get and validate form data
            name = request.form.get('name', '').strip()[:100]
            email = request.form.get('email', '').strip()[:100]
            mobile = request.form.get('mobile', '').strip()[:20]
            branch = request.form.get('branch', '').strip()[:50]
            passout_yr = request.form.get('passout_yr', '').strip()
            roll_no = request.form.get('roll_no', '').strip()[:20]
            cgpa = request.form.get('cgpa', '').strip()
            
            # Enhanced validation
            if not all([name, email]):
                flash("Name and email are required.", "danger")
                return redirect(url_for('students.create_student'))
            
            # Email validation
            if not re.match(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$", email):
                flash("Invalid email format.", "danger")
                return redirect(url_for('students.create_student'))
            
            # Name validation
            if len(name) < 2 or len(name) > 100:
                flash("Name must be between 2 and 100 characters.", "danger")
                return redirect(url_for('students.create_student'))
            
            # CGPA validation
            cgpa_val = None
            if cgpa:
                try:
                    cgpa_val = float(cgpa)
                    if cgpa_val < 0 or cgpa_val > 10:
                        flash("CGPA must be between 0 and 10.", "danger")
                        return redirect(url_for('students.create_student'))
                except ValueError:
                    flash("CGPA must be a valid number.", "danger")
                    return redirect(url_for('students.create_student'))
            
            # Prepare student data
            student_data = {
                'name': name,
                'email': email,
                'branch': branch or 'CSE',
                'mobile': mobile,
                'passout_yr': int(passout_yr) if passout_yr else None,
                'roll_no': roll_no
            }
            
            # Insert student with verification
            success, inserted_student, message = DatabaseVerified.execute_insert_with_verification(
                'student_details', student_data, return_record=True
            )
            
            if success and inserted_student:
                # If CGPA provided, also insert academic record
                if cgpa_val is not None:
                    academic_data = {
                        'userid': inserted_student['userid'],
                        'cgpa': cgpa_val,
                        'backlogs': 0
                    }
                    
                    academic_success, academic_record, academic_message = DatabaseVerified.execute_insert_with_verification(
                        'student_academics', academic_data, return_record=True
                    )
                    
                    if academic_success:
                        flash(f'Student "{name}" created successfully with CGPA {cgpa_val}!', 'success')
                    else:
                        flash(f'Student created but academic record failed: {academic_message}', 'warning')
                else:
                    flash(f'Student "{name}" created successfully!', 'success')
                
                logger.info(f"Student created: {inserted_student}")
                return redirect(url_for('students.students'))
            else:
                flash(f"Failed to create student: {message}", "danger")
                
        except Exception as e:
            logger.error(f"Error creating student: {e}", exc_info=True)
            flash("An unexpected error occurred while creating student.", "danger")
    
    try:
        departments = DatabaseVerified.execute_query("SELECT dept_id, dept_name FROM department ORDER BY dept_name")
    except Exception as e:
        logger.error(f"Error loading departments: {e}", exc_info=True)
        departments = []
    
    return render_template('admin/create_student_verified.html', departments=departments)

@students_bp.route('/admin/students/<int:student_id>/edit', methods=['GET', 'POST'])
def edit_student(student_id):
    """Edit existing student with verification"""
    if request.method == 'POST':
        try:
            name = request.form.get('name', '').strip()[:100]
            email = request.form.get('email', '').strip()[:100]
            mobile = request.form.get('mobile', '').strip()[:20]
            branch = request.form.get('branch', '').strip()[:50]
            passout_yr = request.form.get('passout_yr', '').strip()
            roll_no = request.form.get('roll_no', '').strip()[:20]
            cgpa = request.form.get('cgpa', '').strip()
            
            if not all([name, email]):
                flash("Name and email are required.", "danger")
                return redirect(url_for('students.edit_student', student_id=student_id))
            
            if not re.match(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$", email):
                flash("Invalid email format.", "danger")
                return redirect(url_for('students.edit_student', student_id=student_id))
            
            # CGPA validation
            cgpa_val = None
            if cgpa:
                try:
                    cgpa_val = float(cgpa)
                    if cgpa_val < 0 or cgpa_val > 10:
                        flash("CGPA must be between 0 and 10.", "danger")
                        return redirect(url_for('students.edit_student', student_id=student_id))
                except ValueError:
                    flash("CGPA must be a valid number.", "danger")
                    return redirect(url_for('students.edit_student', student_id=student_id))
            
            # Update student data
            student_data = {
                'name': name,
                'email': email,
                'branch': branch or 'CSE',
                'mobile': mobile,
                'passout_yr': int(passout_yr) if passout_yr else None,
                'roll_no': roll_no
            }
            
            success, updated_student, message = DatabaseVerified.execute_update_with_verification(
                'student_details', student_data, 'userid = %s', (student_id,), return_record=True
            )
            
            if success:
                # Update academic record if CGPA provided
                if cgpa_val is not None:
                    academic_data = {'cgpa': cgpa_val, 'backlogs': 0}
                    
                    academic_success, academic_record, academic_message = DatabaseVerified.execute_update_with_verification(
                        'student_academics', academic_data, 'userid = %s', (student_id,), return_record=False
                    )
                    
                    if academic_success:
                        flash(f'Student "{name}" updated successfully with CGPA {cgpa_val}!', 'success')
                    else:
                        flash(f'Student updated but academic record failed: {academic_message}', 'warning')
                else:
                    flash(f'Student "{name}" updated successfully!', 'success')
                
                logger.info(f"Student updated: {updated_student}")
                return redirect(url_for('students.students'))
            else:
                flash(f"Failed to update student: {message}", "danger")
                
        except Exception as e:
            logger.error(f"Error editing student: {e}", exc_info=True)
            flash("An unexpected error occurred while saving student.", "danger")
    
    try:
        student = DatabaseVerified.execute_query("SELECT * FROM student_details WHERE userid=%s", (student_id,))
        departments = DatabaseVerified.execute_query("SELECT dept_id, dept_name FROM department ORDER BY dept_name")
        
        if not student:
            flash('Student not found!', 'danger')
            return redirect(url_for('students.students'))
        
        return render_template('admin/edit_student_verified.html', student=student[0], departments=departments)
    except Exception as e:
        logger.error(f"Error loading student for edit: {e}", exc_info=True)
        flash("Error loading student data.", "danger")
        return redirect(url_for('students.students'))

@students_bp.route('/admin/students/<int:student_id>/delete', methods=['POST'])
def delete_student(student_id):
    """Delete student with verification"""
    try:
        # First delete related records (academic records)
        academic_success, academic_affected, academic_message = DatabaseVerified.execute_delete_with_verification(
            'student_academics', 'userid = %s', (student_id,)
        )
        
        # Then delete student
        student_success, student_affected, student_message = DatabaseVerified.execute_delete_with_verification(
            'student_details', 'userid = %s', (student_id,)
        )
        
        if student_success:
            flash(f'Student deleted successfully! ({student_affected} student record, {academic_affected} academic records)', 'success')
            logger.info(f"Student deleted: ID {student_id}, affected rows: {student_affected}")
        else:
            flash(f"Failed to delete student: {student_message}", "danger")
            
    except Exception as e:
        logger.error(f"Error deleting student: {e}", exc_info=True)
        flash("An unexpected error occurred while deleting student.", "danger")
    
    return redirect(url_for('students.students'))

@students_bp.route('/admin/debug/students')
def debug_students():
    """Debug endpoint - Get latest 10 student records"""
    try:
        latest_students = DatabaseVerified.get_latest_records('student_details', 10)
        student_stats = DatabaseVerified.get_table_stats('student_details')
        integrity_report = DatabaseVerified.verify_data_integrity('student_details')
        
        return jsonify({
            'success': True,
            'latest_students': latest_students,
            'table_stats': student_stats,
            'integrity_report': integrity_report,
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Error in debug endpoint: {e}", exc_info=True)
        return jsonify({
            'success': False,
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500

@students_bp.route('/admin/debug/academics')
def debug_academics():
    """Debug endpoint - Get latest 10 academic records"""
    try:
        latest_academics = DatabaseVerified.get_latest_records('student_academics', 10)
        academic_stats = DatabaseVerified.get_table_stats('student_academics')
        integrity_report = DatabaseVerified.verify_data_integrity('student_academics')
        
        return jsonify({
            'success': True,
            'latest_academics': latest_academics,
            'table_stats': academic_stats,
            'integrity_report': integrity_report,
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Error in academics debug endpoint: {e}", exc_info=True)
        return jsonify({
            'success': False,
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500

@students_bp.route('/admin/debug/all-tables')
def debug_all_tables():
    """Debug endpoint - Get latest records from all major tables"""
    try:
        tables = ['student_details', 'student_academics', 'company', 'faculty', 'department']
        debug_data = {}
        
        for table in tables:
            debug_data[table] = {
                'latest_records': DatabaseVerified.get_latest_records(table, 5),
                'stats': DatabaseVerified.get_table_stats(table),
                'integrity': DatabaseVerified.verify_data_integrity(table)
            }
        
        return jsonify({
            'success': True,
            'debug_data': debug_data,
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Error in all-tables debug endpoint: {e}", exc_info=True)
        return jsonify({
            'success': False,
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500
