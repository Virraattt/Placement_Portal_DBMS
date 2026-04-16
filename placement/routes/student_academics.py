"""
Student Academics Management Routes
Handles CRUD operations for student academic records
"""
import logging
from flask import Blueprint, render_template, request, redirect, url_for, flash
from placement.db import Database

logger = logging.getLogger(__name__)

student_academics_bp = Blueprint('student_academics', __name__)

@student_academics_bp.route('/student-academics')
def student_academics():
    """Manage Student Academics - List all student academic records"""
    try:
        academics_list = Database.execute_query("""
            SELECT 
                sa.userid,
                sd.name,
                sd.email,
                sd.branch,
                sa.tenth_board,
                sa.tenth_mark,
                sa.twelfth_board,
                sa.twelfth_mark,
                sa.diploma_cgpa,
                sa.backlogs,
                sa.cgpa
            FROM student_academics sa
            JOIN student_details sd ON sa.userid = sd.userid
            ORDER BY sa.cgpa DESC
        """)
        return render_template('admin/student_academics.html', academics=academics_list)
    except Exception as e:
        logger.error(f"Error loading student academics: {e}", exc_info=True)
        flash('Error loading student academic data!', 'danger')
        return render_template('admin/student_academics.html', academics=[])

@student_academics_bp.route('/student-academics/create', methods=['GET', 'POST'])
def create_student_academics():
    """Create new student academic record"""
    if request.method == 'POST':
        try:
            userid = request.form.get('userid', '').strip()
            tenth_board = request.form.get('tenth_board', '').strip()
            tenth_mark = request.form.get('tenth_mark', '').strip()
            twelfth_board = request.form.get('twelfth_board', '').strip()
            twelfth_mark = request.form.get('twelfth_mark', '').strip()
            diploma_cgpa = request.form.get('diploma_cgpa', '').strip()
            backlogs = request.form.get('backlogs', '').strip()
            cgpa = request.form.get('cgpa', '').strip()
            
            if not all([userid, cgpa]):
                flash("Student ID and CGPA are required.", "danger")
                return redirect(url_for('student_academics.create_student_academics'))
            
            # Convert to appropriate types
            tenth_mark = float(tenth_mark) if tenth_mark else None
            twelfth_mark = float(twelfth_mark) if twelfth_mark else None
            diploma_cgpa = float(diploma_cgpa) if diploma_cgpa else None
            backlogs = int(backlogs) if backlogs else 0
            cgpa = float(cgpa)
            
            query = """
                INSERT INTO student_academics 
                (userid, tenth_board, tenth_mark, twelfth_board, twelfth_mark, 
                 diploma_cgpa, backlogs, cgpa) 
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """
            Database.execute_update(query, (
                userid, tenth_board, tenth_mark, twelfth_board, twelfth_mark,
                diploma_cgpa, backlogs, cgpa
            ))
            
            flash('Student academic record created successfully!', 'success')
            return redirect(url_for('student_academics.student_academics'))
            
        except ValueError as e:
            flash("Invalid numeric values. Please check your input.", "danger")
            return redirect(url_for('student_academics.create_student_academics'))
        except Exception as e:
            logger.error(f"Error creating student academics: {e}", exc_info=True)
            flash('Error creating student academic record!', 'danger')
    
    # Get list of students for dropdown
    try:
        students = Database.execute_query("""
            SELECT userid, name, email 
            FROM student_details 
            WHERE userid NOT IN (SELECT userid FROM student_academics)
            ORDER BY name
        """)
    except:
        students = []
    
    return render_template('admin/create_student_academics.html', students=students)

@student_academics_bp.route('/student-academics/<int:userid>/edit', methods=['GET', 'POST'])
def edit_student_academics(userid):
    """Edit student academic record"""
    if request.method == 'POST':
        try:
            tenth_board = request.form.get('tenth_board', '').strip()
            tenth_mark = request.form.get('tenth_mark', '').strip()
            twelfth_board = request.form.get('twelfth_board', '').strip()
            twelfth_mark = request.form.get('twelfth_mark', '').strip()
            diploma_cgpa = request.form.get('diploma_cgpa', '').strip()
            backlogs = request.form.get('backlogs', '').strip()
            cgpa = request.form.get('cgpa', '').strip()
            
            if not cgpa:
                flash("CGPA is required.", "danger")
                return redirect(url_for('student_academics.edit_student_academics', userid=userid))
            
            # Convert to appropriate types
            tenth_mark = float(tenth_mark) if tenth_mark else None
            twelfth_mark = float(twelfth_mark) if twelfth_mark else None
            diploma_cgpa = float(diploma_cgpa) if diploma_cgpa else None
            backlogs = int(backlogs) if backlogs else 0
            cgpa = float(cgpa)
            
            query = """
                UPDATE student_academics 
                SET tenth_board=%s, tenth_mark=%s, twelfth_board=%s, twelfth_mark=%s,
                    diploma_cgpa=%s, backlogs=%s, cgpa=%s
                WHERE userid=%s
            """
            Database.execute_update(query, (
                tenth_board, tenth_mark, twelfth_board, twelfth_mark,
                diploma_cgpa, backlogs, cgpa, userid
            ))
            
            flash('Student academic record updated successfully!', 'success')
            return redirect(url_for('student_academics.student_academics'))
            
        except ValueError as e:
            flash("Invalid numeric values. Please check your input.", "danger")
            return redirect(url_for('student_academics.edit_student_academics', userid=userid))
        except Exception as e:
            logger.error(f"Error updating student academics: {e}", exc_info=True)
            flash('Error updating student academic record!', 'danger')
    
    try:
        academic_record = Database.execute_query("""
            SELECT sa.*, sd.name, sd.email 
            FROM student_academics sa
            JOIN student_details sd ON sa.userid = sd.userid
            WHERE sa.userid=%s
        """, (userid,))
        
        if not academic_record:
            flash('Student academic record not found!', 'danger')
            return redirect(url_for('student_academics.student_academics'))
        
        return render_template('admin/edit_student_academics.html', academic=academic_record[0])
    except Exception as e:
        logger.error(f"Error loading student academic record: {e}", exc_info=True)
        flash('Error loading student academic record!', 'danger')
        return redirect(url_for('student_academics.student_academics'))

@student_academics_bp.route('/student-academics/<int:userid>/delete', methods=['POST'])
def delete_student_academics(userid):
    """Delete student academic record"""
    try:
        Database.execute_update("DELETE FROM student_academics WHERE userid=%s", (userid,))
        flash('Student academic record deleted successfully!', 'success')
    except Exception as e:
        logger.error(f"Error deleting student academics: {e}", exc_info=True)
        flash('Error deleting student academic record!', 'danger')
    
    return redirect(url_for('student_academics.student_academics'))
