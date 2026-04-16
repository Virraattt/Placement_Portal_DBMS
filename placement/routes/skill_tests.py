"""
Skill Tests Blueprint
Tables: skill_tests, student_test_results, skills, students
"""
import logging
from flask import Blueprint, render_template, request, redirect, url_for, flash
from placement.db import Database

logger = logging.getLogger(__name__)
skill_tests_bp = Blueprint('skill_tests', __name__)


@skill_tests_bp.route('/')
def skill_tests():
    """List all skill tests with stats."""
    try:
        search_query = request.args.get('q', '').strip()
        sort_by = request.args.get('sort_by', 'test_id')
        order = request.args.get('order', 'desc')

        where_clause = ""
        params = []
        if search_query:
            where_clause = "WHERE sk.skill_name LIKE %s OR sk.category LIKE %s"
            p = f"%{search_query}%"
            params.extend([p, p])

        valid_sorts = {
            'test_id': 'st.test_id',
            'test_name': 'test_name',
            'total_marks': 'st.total_marks',
            'duration': 'st.duration',
            'attempts_count': 'attempts_count',
            'avg_score': 'avg_score'
        }
        sort_col = valid_sorts.get(sort_by, 'st.test_id')
        order_dir = 'ASC' if order.lower() == 'asc' else 'DESC'

        tests_list = Database.execute_query(f"""
            SELECT st.test_id, sk.skill_name as test_name, st.total_marks, st.duration,
                   sk.skill_name, sk.category,
                   COUNT(str.student_id) as attempts_count,
                   ROUND(AVG(str.score), 1) as avg_score
            FROM skill_tests st
            JOIN skills sk ON st.skill_id = sk.skill_id
            LEFT JOIN student_test_results str ON st.test_id = str.test_id
            {where_clause}
            GROUP BY st.test_id, sk.skill_name, st.total_marks, st.duration,
                     sk.category
            ORDER BY {sort_col} {order_dir}
        """, tuple(params) if params else None)
        return render_template('admin/skill_tests.html', tests=tests_list, search_query=search_query, sort_by=sort_by, order=order)
    except Exception as e:
        logger.error(f"Error loading skill tests: {e}", exc_info=True)
        flash('Error loading skill tests!', 'danger')
        return render_template('admin/skill_tests.html', tests=[])


@skill_tests_bp.route('/create', methods=['GET', 'POST'])
def create_skill_test():
    """Create new skill test."""
    if request.method == 'POST':
        try:
            skill_id    = request.form.get('skill_id', '').strip()
            total_marks = request.form.get('total_marks', '').strip()
            duration    = request.form.get('duration', '').strip()
            description = request.form.get('description', '').strip()

            if not all([skill_id, total_marks, duration]):
                flash("Skill, total marks, and duration are required.", "danger")
                return redirect(url_for('skill_tests.create_skill_test'))

            query = """
                INSERT INTO skill_tests (skill_id, total_marks, duration, description)
                VALUES (%s, %s, %s, %s)
            """
            connection = Database.get_connection()
            try:
                cursor = connection.cursor()
                cursor.execute(query, (int(skill_id), int(total_marks), int(duration), description or None))
                connection.commit()
                new_id = cursor.lastrowid
                cursor.close()
                logger.info(f"[DB] Inserted skill_test ID: {new_id}")
                print(f"[DB] Inserted skill_test ID: {new_id}")
            finally:
                if connection and connection.is_connected():
                    connection.close()

            flash(f'Skill test created! (ID: {new_id})', 'success')
            return redirect(url_for('skill_tests.skill_tests'))
        except ValueError:
            flash("Total marks and duration must be valid numbers.", "danger")
            return redirect(url_for('skill_tests.create_skill_test'))
        except Exception as e:
            logger.error(f"Error creating skill test: {e}", exc_info=True)
            flash('Error creating skill test!', 'danger')

    skills = Database.execute_query("SELECT skill_id, skill_name, category FROM skills ORDER BY skill_name")
    return render_template('admin/create_skill_test.html', skills=skills)


@skill_tests_bp.route('/<int:test_id>/results')
def test_results(test_id):
    """View results for a specific skill test."""
    try:
        test_info = Database.execute_query("""
            SELECT sk.skill_name as test_name, st.total_marks, sk.skill_name
            FROM skill_tests st
            JOIN skills sk ON st.skill_id = sk.skill_id
            WHERE st.test_id=%s
        """, (test_id,))

        results = Database.execute_query("""
            SELECT str.student_id as result_id, str.score, str.test_date,
                   str.attempt_number, str.status,
                   s.name as student_name, s.email as student_email
            FROM student_test_results str
            JOIN students s ON str.student_id = s.student_id
            WHERE str.test_id=%s
            ORDER BY str.test_date DESC
        """, (test_id,))

        return render_template('admin/test_results.html',
                               test_info=test_info[0] if test_info else None,
                               results=results)
    except Exception as e:
        logger.error(f"Error loading test results for test {test_id}: {e}", exc_info=True)
        flash('Error loading test results!', 'danger')
        return redirect(url_for('skill_tests.skill_tests'))


@skill_tests_bp.route('/results')
def student_test_results():
    """List all student test results."""
    try:
        results_list = Database.execute_query("""
            SELECT str.student_id as result_id, str.score, str.test_date,
                   str.attempt_number, str.status,
                   s.name as student_name,
                   sk.skill_name as test_name, sk.skill_name
            FROM student_test_results str
            JOIN students s ON str.student_id = s.student_id
            JOIN skill_tests st ON str.test_id = st.test_id
            JOIN skills sk ON st.skill_id = sk.skill_id
            ORDER BY str.test_date DESC
            LIMIT 500
        """)
        return render_template('admin/student_test_results.html', results=results_list)
    except Exception as e:
        logger.error(f"Error loading student test results: {e}", exc_info=True)
        flash('Error loading student test results!', 'danger')
        return render_template('admin/student_test_results.html', results=[])


@skill_tests_bp.route('/results/add', methods=['GET', 'POST'])
def add_test_result():
    """Add a student test result."""
    if request.method == 'POST':
        try:
            student_id     = request.form.get('student_id', '').strip()
            test_id        = request.form.get('test_id', '').strip()
            score          = request.form.get('score', '').strip()
            attempt_number = request.form.get('attempt_number', '1').strip()
            status         = request.form.get('status', 'completed').strip()

            if not all([student_id, test_id, score]):
                flash("Student, test, and score are required.", "danger")
                return redirect(url_for('skill_tests.add_test_result'))

            query = """
                INSERT INTO student_test_results
                  (student_id, test_id, score, attempt_number, status)
                VALUES (%s, %s, %s, %s, %s)
            """
            connection = Database.get_connection()
            try:
                cursor = connection.cursor()
                cursor.execute(query, (
                    int(student_id), int(test_id),
                    float(score), int(attempt_number) if attempt_number else 1,
                    status
                ))
                connection.commit()
                new_id = cursor.lastrowid
                cursor.close()
                logger.info(f"[DB] Inserted student_test_result ID: {new_id}")
                print(f"[DB] Inserted student_test_result ID: {new_id} — student={student_id}, test={test_id}, score={score}")
            finally:
                if connection and connection.is_connected():
                    connection.close()

            flash(f'Test result added! (ID: {new_id})', 'success')
            return redirect(url_for('skill_tests.student_test_results'))
        except ValueError:
            flash("Score and attempt number must be valid numbers.", "danger")
            return redirect(url_for('skill_tests.add_test_result'))
        except Exception as e:
            logger.error(f"Error adding test result: {e}", exc_info=True)
            flash('Error adding test result!', 'danger')

    students = Database.execute_query("SELECT student_id, name, email FROM students ORDER BY name LIMIT 500")
    tests    = Database.execute_query("""
        SELECT st.test_id, sk.skill_name as test_name, sk.skill_name
        FROM skill_tests st JOIN skills sk ON st.skill_id = sk.skill_id
        ORDER BY sk.skill_name
    """)
    return render_template('admin/add_test_result.html', students=students, tests=tests)
