"""
Courses Blueprint
Tables: courses, student_courses, students
"""
import logging
from flask import Blueprint, render_template, request, redirect, url_for, flash
from placement.db import Database

logger = logging.getLogger(__name__)
courses_bp = Blueprint('courses', __name__)


@courses_bp.route('/')
def courses():
    """List all courses."""
    try:
        search_query = request.args.get('q', '').strip()
        sort_by = request.args.get('sort_by', 'course_id')
        order = request.args.get('order', 'asc')
        
        where_clause = ""
        params = []
        if search_query:
            where_clause = "WHERE c.course_name LIKE %s OR c.course_code LIKE %s"
            p = f"%{search_query}%"
            params.extend([p, p])

        valid_sorts = {
            'course_id': 'c.course_id',
            'course_name': 'c.course_name',
            'course_code': 'c.course_code',
            'credits': 'c.credits',
            'duration': 'c.duration',
            'enrolled_students': 'enrolled_students'
        }
        sort_col = valid_sorts.get(sort_by, 'c.course_id')
        order_dir = 'ASC' if order.lower() == 'asc' else 'DESC'

        courses_list = Database.execute_query(f"""
            SELECT c.course_id, c.course_name, c.course_code, c.credits, c.duration,
                   c.description,
                   COUNT(sc.student_id) as enrolled_students
            FROM courses c
            LEFT JOIN student_courses sc ON c.course_id = sc.course_id
            {where_clause}
            GROUP BY c.course_id, c.course_name, c.course_code, c.credits, c.duration, c.description
            ORDER BY {sort_col} {order_dir}
        """, tuple(params) if params else None)
        return render_template('admin/courses.html', courses=courses_list, search_query=search_query, sort_by=sort_by, order=order)
    except Exception as e:
        logger.error(f"Error loading courses: {e}", exc_info=True)
        flash('Error loading courses!', 'danger')
        return render_template('admin/courses.html', courses=[])


@courses_bp.route('/create', methods=['GET', 'POST'])
def create_course():
    """Create new course."""
    if request.method == 'POST':
        try:
            course_name = request.form.get('course_name', '').strip()
            course_code = request.form.get('course_code', '').strip()
            credits     = request.form.get('credits', '').strip()
            duration    = request.form.get('duration', '').strip()
            description = request.form.get('description', '').strip()

            if not course_name or not credits:
                flash("Course name and credits are required.", "danger")
                return redirect(url_for('courses.create_course'))

            query = """
                INSERT INTO courses (course_name, course_code, credits, duration, description)
                VALUES (%s, %s, %s, %s, %s)
            """
            connection = Database.get_connection()
            try:
                cursor = connection.cursor()
                cursor.execute(query, (
                    course_name, course_code or None,
                    int(credits), int(duration) if duration else None,
                    description or None
                ))
                connection.commit()
                new_id = cursor.lastrowid
                cursor.close()
                logger.info(f"[DB] Inserted course ID: {new_id} — {course_name}")
                print(f"[DB] Inserted course ID: {new_id} — {course_name}")
            finally:
                if connection and connection.is_connected():
                    connection.close()

            flash(f'Course created! (ID: {new_id})', 'success')
            return redirect(url_for('courses.courses'))
        except ValueError:
            flash("Credits and duration must be valid numbers.", "danger")
            return redirect(url_for('courses.create_course'))
        except Exception as e:
            logger.error(f"Error creating course: {e}", exc_info=True)
            flash('Error creating course!', 'danger')

    return render_template('admin/create_course.html')


@courses_bp.route('/<int:course_id>/edit', methods=['GET', 'POST'])
def edit_course(course_id):
    """Edit course."""
    if request.method == 'POST':
        try:
            course_name = request.form.get('course_name', '').strip()
            course_code = request.form.get('course_code', '').strip()
            credits     = request.form.get('credits', '').strip()
            duration    = request.form.get('duration', '').strip()
            description = request.form.get('description', '').strip()

            if not course_name or not credits:
                flash("Course name and credits are required.", "danger")
                return redirect(url_for('courses.edit_course', course_id=course_id))

            Database.execute_update("""
                UPDATE courses SET course_name=%s, course_code=%s, credits=%s,
                    duration=%s, description=%s WHERE course_id=%s
            """, (course_name, course_code or None, int(credits),
                  int(duration) if duration else None, description or None, course_id))
            logger.info(f"[DB] Updated course ID: {course_id}")
            print(f"[DB] Updated course ID: {course_id}")
            flash('Course updated!', 'success')
            return redirect(url_for('courses.courses'))
        except ValueError:
            flash("Credits and duration must be valid numbers.", "danger")
            return redirect(url_for('courses.edit_course', course_id=course_id))
        except Exception as e:
            logger.error(f"Error updating course {course_id}: {e}", exc_info=True)
            flash('Error updating course!', 'danger')

    course = Database.execute_query("SELECT * FROM courses WHERE course_id=%s", (course_id,))
    if not course:
        flash('Course not found!', 'danger')
        return redirect(url_for('courses.courses'))
    return render_template('admin/edit_course.html', course=course[0])


@courses_bp.route('/<int:course_id>/delete', methods=['POST'])
def delete_course(course_id):
    """Delete course."""
    try:
        Database.execute_update("DELETE FROM courses WHERE course_id=%s", (course_id,))
        logger.info(f"[DB] Deleted course ID: {course_id}")
        print(f"[DB] Deleted course ID: {course_id}")
        flash('Course deleted!', 'success')
    except Exception as e:
        logger.error(f"Error deleting course {course_id}: {e}", exc_info=True)
        flash('Error deleting course!', 'danger')
    return redirect(url_for('courses.courses'))


# ── Student Enrollments (student_courses) ────────────────────────────────────

@courses_bp.route('/enrollments')
def student_courses():
    """List student-course enrollments."""
    try:
        enrollments = Database.execute_query("""
            SELECT sc.enrollment_id, sc.enrollment_date, sc.grade, sc.status,
                   s.name as student_name,
                   c.course_name, c.credits
            FROM student_courses sc
            JOIN students s ON sc.student_id = s.student_id
            JOIN courses c ON sc.course_id = c.course_id
            ORDER BY sc.enrollment_id DESC
            LIMIT 500
        """)
        return render_template('admin/student_courses.html', enrollments=enrollments)
    except Exception as e:
        logger.error(f"Error loading student courses: {e}", exc_info=True)
        flash('Error loading student courses!', 'danger')
        return render_template('admin/student_courses.html', enrollments=[])


@courses_bp.route('/enrollments/add', methods=['GET', 'POST'])
def enroll_student():
    """Enroll a student in a course."""
    if request.method == 'POST':
        try:
            student_id = request.form.get('student_id', '').strip()
            course_id  = request.form.get('course_id', '').strip()

            if not student_id or not course_id:
                flash("Student and course are required.", "danger")
                return redirect(url_for('courses.enroll_student'))

            query = """
                INSERT INTO student_courses (student_id, course_id, enrollment_date, status)
                VALUES (%s, %s, CURDATE(), 'enrolled')
                ON DUPLICATE KEY UPDATE status='enrolled'
            """
            connection = Database.get_connection()
            try:
                cursor = connection.cursor()
                cursor.execute(query, (int(student_id), int(course_id)))
                connection.commit()
                new_id = cursor.lastrowid
                cursor.close()
                logger.info(f"[DB] Enrolled student {student_id} in course {course_id}, enrollment_id={new_id}")
                print(f"[DB] Enrolled student {student_id} in course {course_id}")
            finally:
                if connection and connection.is_connected():
                    connection.close()

            flash('Student enrolled successfully!', 'success')
            return redirect(url_for('courses.student_courses'))
        except Exception as e:
            logger.error(f"Error enrolling student: {e}", exc_info=True)
            flash('Error enrolling student!', 'danger')

    students = Database.execute_query("SELECT student_id, name, email FROM students ORDER BY name LIMIT 500")
    course_list = Database.execute_query("SELECT course_id, course_name, credits FROM courses ORDER BY course_name")
    return render_template('admin/enroll_student.html', students=students, courses=course_list)
