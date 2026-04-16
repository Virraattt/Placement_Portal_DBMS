"""
Fixed Students Management Routes
Handles CRUD operations for students with optimized queries and robust error handling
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
    """Manage Students - List all students with optimized pagination"""
    try:
        # Get pagination parameters with validation
        page = max(1, request.args.get('page', 1, type=int))
        search_query = request.args.get('q', '').strip()[:100]  # Limit search length
        limit = min(100, max(10, request.args.get('limit', 50, type=int)))  # Dynamic limit with bounds
        offset = (page - 1) * limit
        
        # Build safe WHERE clause
        where_clause = ""
        params = []
        
        if search_query and len(search_query) >= 2:  # Minimum 2 characters for search
            # Sanitize search input
            safe_search = f"%{search_query.replace('%', '%%').replace('_', '%%')}%"
            where_clause = "WHERE (s.name LIKE %s OR s.email LIKE %s OR s.branch LIKE %s)"
            params.extend([safe_search, safe_search, safe_search])
        
        # First, get total count with optimized query
        count_query = """
            SELECT COUNT(*) as total 
            FROM student_details s
            {where_clause}
        """.format(where_clause=where_clause)
        
        try:
            count_result = Database.execute_query(count_query, tuple(params) if params else None)
            total_students = count_result[0]['total'] if count_result else 0
        except Exception as e:
            logger.error(f"Error getting student count: {e}", exc_info=True)
            total_students = 0
        
        # Calculate pagination safely
        total_pages = max(1, (total_students + limit - 1) // limit) if limit > 0 else 1
        offset = min(offset, (total_pages - 1) * limit) if total_pages > 0 else 0
        
        # Main query with LEFT JOIN instead of potential INNER JOIN issues
        list_query = """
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
        
        list_params = params + [limit, offset]
        
        try:
            students_list = Database.execute_query(list_query, tuple(list_params) if list_params else None)
            # Ensure data is serializable
            if students_list is None:
                students_list = []
        except Exception as e:
            logger.error(f"Error fetching students list: {e}", exc_info=True)
            flash("Error loading students data. Please try again.", "danger")
            students_list = []
        
        # Log the query for debugging
        logger.info(f"Students query executed: page={page}, limit={limit}, total={total_students}")
        
        return render_template('admin/students.html', 
                           students=students_list, 
                           page=page, 
                           total_pages=total_pages, 
                           search_query=search_query,
                           total_students=total_students,
                           limit=limit)
                           
    except Exception as e:
        logger.error(f"Critical error in students route: {e}", exc_info=True)
        flash("A system error occurred while loading students. Please contact support.", "danger")
        return render_template('admin/students.html', 
                           students=[], 
                           page=1, 
                           total_pages=1, 
                           search_query='',
                           total_students=0,
                           limit=50)

@students_bp.route('/admin/students/api')
def students_api():
    """API endpoint for students with JSON response"""
    try:
        page = max(1, request.args.get('page', 1, type=int))
        limit = min(100, max(10, request.args.get('limit', 50, type=int)))
        search = request.args.get('q', '').strip()[:100]
        
        offset = (page - 1) * limit
        
        where_clause = ""
        params = []
        
        if search and len(search) >= 2:
            safe_search = f"%{search.replace('%', '%%').replace('_', '%%')}%"
            where_clause = "WHERE (s.name LIKE %s OR s.email LIKE %s OR s.branch LIKE %s)"
            params.extend([safe_search, safe_search, safe_search])
        
        query = """
            SELECT s.userid, s.name, s.email, s.branch, s.mobile, s.passout_yr, s.roll_no
            FROM student_details s
            {where_clause}
            ORDER BY s.name ASC
            LIMIT %s OFFSET %s
        """.format(where_clause=where_clause)
        
        students_list = Database.execute_query(query, tuple(params + [limit, offset]) if params else (limit, offset))
        
        # Get total count
        count_query = """
            SELECT COUNT(*) as total FROM student_details s {where_clause}
        """.format(where_clause=where_clause)
        count_result = Database.execute_query(count_query, tuple(params) if params else None)
        total = count_result[0]['total'] if count_result else 0
        
        return jsonify({
            'success': True,
            'data': students_list,
            'pagination': {
                'page': page,
                'limit': limit,
                'total': total,
                'pages': max(1, (total + limit - 1) // limit)
            }
        })
        
    except Exception as e:
        logger.error(f"API error: {e}", exc_info=True)
        return jsonify({
            'success': False,
            'error': str(e),
            'data': []
        }), 500

@students_bp.route('/admin/students/create', methods=['GET', 'POST'])
def create_student():
    """Create new student with enhanced validation"""
    if request.method == 'POST':
        try:
            # Get and validate form data
            name = request.form.get('name', '').strip()[:100]
            email = request.form.get('email', '').strip()[:100]
            cgpa = request.form.get('cgpa', '').strip()
            dept_id = request.form.get('dept_id', '').strip()
            
            # Enhanced validation
            if not all([name, email, cgpa, dept_id]):
                flash("All fields are required.", "danger")
                return redirect(url_for('students.create_student'))
            
            # Email validation
            if not re.match(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$", email):
                flash("Invalid email format.", "danger")
                return redirect(url_for('students.create_student'))
            
            # Name validation
            if len(name) < 2 or len(name) > 100:
                flash("Name must be between 2 and 100 characters.", "danger")
                return redirect(url_for('students.create_student'))
            
            try:
                cgpa_val = float(cgpa)
                if cgpa_val < 0 or cgpa_val > 10:
                    flash("CGPA must be between 0 and 10.", "danger")
                    return redirect(url_for('students.create_student'))
            except ValueError:
                flash("CGPA must be a valid number.", "danger")
                return redirect(url_for('students.create_student'))
            
            try:
                dept_id_val = int(dept_id)
            except ValueError:
                flash("Invalid department selected.", "danger")
                return redirect(url_for('students.create_student'))
            
            # Use correct table name based on your schema
            query = """
                INSERT INTO student_details (name, email, branch, mobile, passout_yr, roll_no) 
                VALUES (%s, %s, %s, %s, %s, %s)
            """
            
            # Add basic placeholder values for missing fields
            mobile = request.form.get('mobile', '').strip()[:20]
            passout_yr = request.form.get('passout_yr', '').strip()
            roll_no = request.form.get('roll_no', '').strip()[:20]
            
            Database.execute_update(query, (name, email, 'CSE', mobile, passout_yr, roll_no))
            
            # If you have student_academics table, also add academic record
            academics_query = """
                INSERT INTO student_academics (userid, cgpa, backlogs) 
                VALUES (%s, %s, 0)
            """
            
            try:
                # Get the newly inserted student ID
                result = Database.execute_query("SELECT LAST_INSERT_ID() as student_id")
                if result:
                    new_student_id = result[0]['student_id']
                    Database.execute_update(academics_query, (new_student_id, cgpa_val))
            except Exception as e:
                logger.warning(f"Could not add academic record: {e}")
            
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
    """Edit existing student with enhanced validation"""
    if request.method == 'POST':
        try:
            name = request.form.get('name', '').strip()[:100]
            email = request.form.get('email', '').strip()[:100]
            cgpa = request.form.get('cgpa', '').strip()
            dept_id = request.form.get('dept_id', '').strip()
            
            if not all([name, email, cgpa, dept_id]):
                flash("All fields are required.", "danger")
                return redirect(url_for('students.edit_student', student_id=student_id))
            
            if not re.match(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$", email):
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
            
            # Update student_details table
            query = """
                UPDATE student_details 
                SET name=%s, email=%s, branch=%s, mobile=%s, passout_yr=%s, roll_no=%s 
                WHERE userid=%s
            """
            
            mobile = request.form.get('mobile', '').strip()[:20]
            passout_yr = request.form.get('passout_yr', '').strip()
            roll_no = request.form.get('roll_no', '').strip()[:20]
            
            Database.execute_update(query, (name, email, 'CSE', mobile, passout_yr, roll_no, student_id))
            
            # Update academic record if exists
            academics_update = """
                UPDATE student_academics 
                SET cgpa=%s, backlogs=0 
                WHERE userid=%s
            """
            try:
                Database.execute_update(academics_update, (cgpa_val, student_id))
            except Exception as e:
                logger.warning(f"Could not update academic record: {e}")
            
            flash('Student updated successfully!', 'success')
            return redirect(url_for('students.students'))
            
        except Exception as e:
            logger.error(f"Error editing student: {e}", exc_info=True)
            flash("An unexpected error occurred while saving the student.", "danger")
    
    try:
        # Get student data with LEFT JOIN
        student = Database.execute_query("""
            SELECT s.*, sa.cgpa as academic_cgpa, sa.backlogs as academic_backlogs
            FROM student_details s
            LEFT JOIN student_academics sa ON s.userid = sa.userid
            WHERE s.userid=%s
        """, (student_id,))
        
        departments = Database.execute_query("SELECT dept_id, dept_name FROM department ORDER BY dept_name")
        
        if not student:
            flash('Student not found!', 'danger')
            return redirect(url_for('students.students'))
        
        return render_template('admin/edit_student.html', student=student[0], departments=departments)
    except Exception as e:
        logger.error(f"Error loading student for edit: {e}", exc_info=True)
        flash("Error loading student data.", "danger")
        return redirect(url_for('students.students'))

@students_bp.route('/admin/students/<int:student_id>/delete', methods=['POST'])
def delete_student(student_id):
    """Delete student with cascade handling"""
    try:
        # First delete related records (if foreign keys don't have CASCADE)
        Database.execute_update("DELETE FROM student_academics WHERE userid=%s", (student_id,))
        Database.execute_update("DELETE FROM student_skill WHERE student_id=%s", (student_id,))
        Database.execute_update("DELETE FROM student_courses WHERE student_id=%s", (student_id,))
        
        # Then delete the student
        Database.execute_update("DELETE FROM student_details WHERE userid=%s", (student_id,))
        
        flash('Student deleted successfully!', 'success')
    except Exception as e:
        logger.error(f"Error deleting student: {e}", exc_info=True)
        flash("An unexpected error occurred while deleting the student.", "danger")
    
    return redirect(url_for('students.students'))

@students_bp.route('/admin/students/stats')
def students_stats():
    """Get students statistics for dashboard"""
    try:
        stats = {}
        
        # Total students
        total_result = Database.execute_query("SELECT COUNT(*) as total FROM student_details")
        stats['total'] = total_result[0]['total'] if total_result else 0
        
        # Students by branch
        branch_result = Database.execute_query("""
            SELECT branch, COUNT(*) as count 
            FROM student_details 
            WHERE branch IS NOT NULL 
            GROUP BY branch 
            ORDER BY count DESC
        """)
        stats['by_branch'] = branch_result if branch_result else []
        
        # Average CGPA
        cgpa_result = Database.execute_query("""
            SELECT AVG(cgpa) as avg_cgpa 
            FROM student_academics 
            WHERE cgpa IS NOT NULL
        """)
        stats['avg_cgpa'] = round(cgpa_result[0]['avg_cgpa'], 2) if cgpa_result and cgpa_result[0]['avg_cgpa'] else 0
        
        return jsonify({'success': True, 'data': stats})
        
    except Exception as e:
        logger.error(f"Error getting student stats: {e}", exc_info=True)
        return jsonify({'success': False, 'error': str(e)}), 500
