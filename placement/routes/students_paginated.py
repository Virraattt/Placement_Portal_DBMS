"""
Students Management Routes with Efficient Pagination
Handles CRUD operations for students with optimized pagination and API support
"""
import os
import re
import logging
from datetime import datetime
from werkzeug.utils import secure_filename
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from placement.db import Database

logger = logging.getLogger(__name__)
students_bp = Blueprint('students', __name__)

@students_bp.route('/admin/students')
def students():
    """Manage Students - List all students with efficient pagination"""
    try:
        # Get pagination parameters with validation
        page = max(1, request.args.get('page', 1, type=int))
        search_query = request.args.get('q', '').strip()
        limit = 50  # Fixed limit as requested
        
        # Calculate offset safely
        offset = (page - 1) * limit
        
        # Build safe WHERE clause
        where_clause = ""
        params = []
        
        if search_query and len(search_query) >= 2:
            # Sanitize search input to prevent SQL injection
            safe_search = f"%{search_query.replace('%', '%%').replace('_', '%%')}%"
            where_clause = "WHERE (s.name LIKE %s OR s.email LIKE %s OR s.branch LIKE %s)"
            params.extend([safe_search, safe_search, safe_search])
        
        # Get total count first
        count_query = f"""
            SELECT COUNT(*) as total 
            FROM student_details s
            {where_clause}
        """
        
        try:
            count_result = Database.execute_query(count_query, tuple(params) if params else None)
            total_students = count_result[0]['total'] if count_result else 0
        except Exception as e:
            logger.error(f"Error getting student count: {e}", exc_info=True)
            total_students = 0
        
        # Calculate total pages
        total_pages = max(1, (total_students + limit - 1) // limit) if limit > 0 else 1
        
        # Main query with pagination
        list_query = f"""
            SELECT 
                s.userid, 
                s.name, 
                s.email, 
                s.branch, 
                s.mobile, 
                s.passout_yr, 
                s.roll_no,
                sa.cgpa,
                sa.backlogs
            FROM student_details s
            LEFT JOIN student_academics sa ON s.userid = sa.userid
            {where_clause}
            ORDER BY s.name ASC
            LIMIT %s OFFSET %s
        """
        
        list_params = params + [limit, offset]
        
        try:
            students_list = Database.execute_query(list_query, tuple(list_params) if list_params else None)
            if students_list is None:
                students_list = []
        except Exception as e:
            logger.error(f"Error fetching students list: {e}", exc_info=True)
            flash("Error loading students data. Please try again.", "danger")
            students_list = []
        
        return render_template('admin/students_paginated.html', 
                           students=students_list, 
                           page=page, 
                           total_pages=total_pages, 
                           total_students=total_students,
                           search_query=search_query,
                           limit=limit,
                           has_prev=page > 1,
                           has_next=page < total_pages,
                           start_record=offset + 1,
                           end_record=min(offset + limit, total_students))
                           
    except Exception as e:
        logger.error(f"Critical error in students route: {e}", exc_info=True)
        flash("A system error occurred while loading students. Please contact support.", "danger")
        return render_template('admin/students_paginated.html', 
                           students=[], 
                           page=1, 
                           total_pages=1, 
                           search_query='',
                           total_students=0,
                           limit=50,
                           has_prev=False,
                           has_next=False,
                           start_record=0,
                           end_record=0)

@students_bp.route('/admin/students/api')
def students_api():
    """API endpoint for students with JSON response and pagination"""
    try:
        # Get and validate parameters
        page = max(1, request.args.get('page', 1, type=int))
        search = request.args.get('q', '').strip()
        limit = 50
        
        offset = (page - 1) * limit
        
        # Build WHERE clause
        where_clause = ""
        params = []
        
        if search and len(search) >= 2:
            safe_search = f"%{search.replace('%', '%%').replace('_', '%%')}%"
            where_clause = "WHERE (s.name LIKE %s OR s.email LIKE %s OR s.branch LIKE %s)"
            params.extend([safe_search, safe_search, safe_search])
        
        # Get paginated data
        query = f"""
            SELECT 
                s.userid, 
                s.name, 
                s.email, 
                s.branch, 
                s.mobile, 
                s.passout_yr, 
                s.roll_no,
                sa.cgpa,
                sa.backlogs
            FROM student_details s
            LEFT JOIN student_academics sa ON s.userid = sa.userid
            {where_clause}
            ORDER BY s.name ASC
            LIMIT %s OFFSET %s
        """.format(where_clause=where_clause)
        
        # Execute query
        students_list = Database.execute_query(query, tuple(params + [limit, offset]) if params else (limit, offset))
        
        # Get total count
        count_query = f"""
            SELECT COUNT(*) as total FROM student_details s {where_clause}
        """.format(where_clause=where_clause)
        count_result = Database.execute_query(count_query, tuple(params) if params else None)
        total = count_result[0]['total'] if count_result else 0
        
        # Calculate pagination info
        total_pages = max(1, (total + limit - 1) // limit)
        
        return jsonify({
            'success': True,
            'data': students_list,
            'pagination': {
                'current_page': page,
                'per_page': limit,
                'total': total,
                'total_pages': total_pages,
                'has_next': page < total_pages,
                'has_prev': page > 1,
                'next_page': page + 1 if page < total_pages else None,
                'prev_page': page - 1 if page > 1 else None,
                'start_record': (page - 1) * limit + 1,
                'end_record': min(page * limit, total)
            },
            'filters': {
                'search': search,
                'has_search': bool(search)
            }
        })
        
    except Exception as e:
        logger.error(f"API error: {e}", exc_info=True)
        return jsonify({
            'success': False,
            'error': str(e),
            'message': 'Failed to load students data'
        }), 500

@students_bp.route('/admin/students/search')
def search_students():
    """Live search endpoint for autocomplete"""
    try:
        query = request.args.get('q', '').strip()
        
        if not query or len(query) < 2:
            return jsonify({'success': True, 'data': []})
        
        safe_query = f"%{query.replace('%', '%%').replace('_', '%%')}%"
        
        search_query = """
            SELECT userid, name, email, branch 
            FROM student_details 
            WHERE (name LIKE %s OR email LIKE %s OR branch LIKE %s)
            ORDER BY name ASC
            LIMIT 10
        """
        
        results = Database.execute_query(search_query, (safe_query, safe_query, safe_query))
        
        return jsonify({
            'success': True,
            'data': results if results else []
        })
        
    except Exception as e:
        logger.error(f"Search error: {e}", exc_info=True)
        return jsonify({
            'success': False,
            'error': str(e),
            'data': []
        })

# Keep existing CRUD operations
@students_bp.route('/admin/students/create', methods=['GET', 'POST'])
def create_student():
    """Create new student"""
    if request.method == 'POST':
        try:
            name = request.form.get('name', '').strip()
            email = request.form.get('email', '').strip()
            cgpa = request.form.get('cgpa', '').strip()
            dept_id = request.form.get('dept_id')
            
            if not all([name, email, cgpa, dept_id]):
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
            
            query = "INSERT INTO student_details (name, email, branch, mobile, passout_yr, roll_no) VALUES (%s, %s, %s, %s, %s, %s)"
            mobile = request.form.get('mobile', '').strip()
            passout_yr = request.form.get('passout_yr', '').strip()
            roll_no = request.form.get('roll_no', '').strip()
            
            Database.execute_update(query, (name, email, 'CSE', mobile, passout_yr, roll_no))
            
            flash('Student created successfully!', 'success')
            return redirect(url_for('students.students'))
            
        except Exception as e:
            logger.error(f"Error creating student: {e}", exc_info=True)
            flash("An unexpected error occurred while creating the student.", "danger")
    
    try:
        departments = Database.execute_query("SELECT dept_id, dept_name FROM department ORDER BY dept_name")
    except Exception as e:
        logger.error(f"Error loading departments: {e}", exc_info=True)
        departments = []
    
    return render_template('admin/create_student.html', departments=departments)

@students_bp.route('/admin/students/<int:student_id>/edit', methods=['GET', 'POST'])
def edit_student(student_id):
    """Edit existing student"""
    if request.method == 'POST':
        try:
            name = request.form.get('name', '').strip()
            email = request.form.get('email', '').strip()
            cgpa = request.form.get('cgpa', '').strip()
            dept_id = request.form.get('dept_id')
            
            if not all([name, email, cgpa, dept_id]):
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
            
            query = "UPDATE student_details SET name=%s, email=%s, branch=%s, mobile=%s, passout_yr=%s, roll_no=%s WHERE userid=%s"
            mobile = request.form.get('mobile', '').strip()
            passout_yr = request.form.get('passout_yr', '').strip()
            roll_no = request.form.get('roll_no', '').strip()
            
            Database.execute_update(query, (name, email, 'CSE', mobile, passout_yr, roll_no, student_id))
            
            flash('Student updated successfully!', 'success')
            return redirect(url_for('students.students'))
            
        except Exception as e:
            logger.error(f"Error editing student: {e}", exc_info=True)
            flash("An unexpected error occurred while saving the student.", "danger")
    
    try:
        student = Database.execute_query("SELECT * FROM student_details WHERE userid=%s", (student_id,))
        departments = Database.execute_query("SELECT dept_id, dept_name FROM department ORDER BY dept_name")
        
        if not student:
            flash('Student not found!', 'danger')
            return redirect(url_for('students.students'))
        
        return render_template('admin/edit_student.html', student=student[0], departments=departments)
    except Exception as e:
        logger.error(f"Error loading student: {e}", exc_info=True)
        flash("Error loading student data.", "danger")
        return redirect(url_for('students.students'))

@students_bp.route('/admin/students/<int:student_id>/delete', methods=['POST'])
def delete_student(student_id):
    """Delete student"""
    try:
        Database.execute_update("DELETE FROM student_details WHERE userid=%s", (student_id,))
        flash('Student deleted successfully!', 'success')
    except Exception as e:
        logger.error(f"Error deleting student: {e}", exc_info=True)
        flash("An unexpected error occurred while deleting the student.", "danger")
    
    return redirect(url_for('students.students'))
