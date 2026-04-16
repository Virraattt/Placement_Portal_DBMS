import os
import logging
from flask import Flask, render_template


def create_app(config_name='default'):
    """Application factory for the Campus Placement System."""
    app = Flask(__name__)

    # ── Configuration ─────────────────────────────────────────────────────────
    from config import config
    app.config.from_object(config[config_name])

    # ── Logging ───────────────────────────────────────────────────────────────
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s %(levelname)s [%(name)s]: %(message)s',
        handlers=[
            logging.StreamHandler(),                        # console (visible in terminal)
            logging.FileHandler('app.log', encoding='utf-8'),
        ]
    )

    # ── Database pool ─────────────────────────────────────────────────────────
    from placement.db import Database
    try:
        Database.initialize_pool()
    except Exception as e:
        app.logger.error(f"Error initialising DB pool: {e}")

    # ── Upload directory ──────────────────────────────────────────────────────
    os.makedirs(os.path.join(app.static_folder, 'uploads', 'resumes'), exist_ok=True)

    # ── Blueprint registration ────────────────────────────────────────────────
    from .routes.dashboard        import dashboard_bp
    from .routes.students         import students_bp
    from .routes.companies        import companies_bp
    from .routes.placements       import placements_bp
    from .routes.reports          import reports_bp
    from .routes.skills           import skills_bp
    from .routes.interview_rounds import interview_rounds_bp
    from .routes.faculty          import faculty_bp
    from .routes.student_academics import student_academics_bp
    from .routes.placement_details import placement_details_bp
    from .routes.internships      import internships_bp
    from .routes.skill_tests      import skill_tests_bp
    from .routes.courses          import courses_bp
    from .routes.debug            import debug_bp

    app.register_blueprint(dashboard_bp,        url_prefix='/admin')
    app.register_blueprint(students_bp,         url_prefix='/admin/students')
    app.register_blueprint(companies_bp,        url_prefix='/admin/companies')
    app.register_blueprint(placements_bp,       url_prefix='/admin/placements')
    app.register_blueprint(reports_bp,          url_prefix='/admin/reports')
    app.register_blueprint(skills_bp,           url_prefix='/admin/skills')
    app.register_blueprint(interview_rounds_bp, url_prefix='/admin/interview-rounds')
    app.register_blueprint(faculty_bp,          url_prefix='/admin/faculty')
    app.register_blueprint(student_academics_bp,url_prefix='/admin/student-academics')
    app.register_blueprint(placement_details_bp,url_prefix='/admin/placement-details')
    app.register_blueprint(internships_bp,      url_prefix='/admin/internships')
    app.register_blueprint(skill_tests_bp,      url_prefix='/admin/skill-tests')
    app.register_blueprint(courses_bp,          url_prefix='/admin/courses')
    app.register_blueprint(debug_bp,            url_prefix='/debug')

    # ── Teardown ──────────────────────────────────────────────────────────────
    @app.teardown_appcontext
    def close_db(_exc):
        Database.close_connection()

    # ── Global routes ─────────────────────────────────────────────────────────
    @app.route('/')
    def index():
        return render_template('index.html')

    # ── Error handlers ────────────────────────────────────────────────────────
    @app.errorhandler(404)
    def not_found(_e):
        return render_template('404.html'), 404

    @app.errorhandler(500)
    def internal_error(error):
        app.logger.error(f"500 error: {error}", exc_info=True)
        return render_template('500.html'), 500

    return app
