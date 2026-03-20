import os
import logging
from flask import Flask, render_template

def create_app(config_name='default'):
    """Application factory for Placement System"""
    app = Flask(__name__)
    
    # Load configuration
    from config import config
    app.config.from_object(config[config_name])
    
    # Ensure template and static paths refer to the app root correctly
    # Flask does this automatically if initialized in this folder, but since it's inside `placement` 
    # and called from outside, it knows its template_folder is `placement/templates` statically.
    
    # Configure logging
    logging.basicConfig(
        filename='app.log',
        level=logging.ERROR,
        format='%(asctime)s %(levelname)s [%(name)s]: %(message)s'
    )
    
    # DB initialization
    from placement.db import Database
    try:
        Database.initialize_pool()
    except Exception as e:
        app.logger.error(f"Error initializing DB pool: {e}")

    # Ensure uploads directory exists
    os.makedirs(os.path.join(app.static_folder, 'uploads', 'resumes'), exist_ok=True)
    
    # Register blueprints safely
    try:
        from .routes.dashboard import dashboard_bp
        from .routes.students import students_bp
        from .routes.companies import companies_bp
        from .routes.placements import placements_bp
        from .routes.reports import reports_bp
        from .routes.skills import skills_bp
        from .routes.interview_rounds import interview_rounds_bp
        
        app.register_blueprint(dashboard_bp, url_prefix='/admin')
        app.register_blueprint(students_bp, url_prefix='/admin/students')
        app.register_blueprint(companies_bp, url_prefix='/admin/companies')
        app.register_blueprint(placements_bp, url_prefix='/admin/placements')
        app.register_blueprint(reports_bp, url_prefix='/admin/reports')
        app.register_blueprint(skills_bp, url_prefix='/admin/skills')
        app.register_blueprint(interview_rounds_bp, url_prefix='/admin/interview-rounds')
    except Exception as e:
        app.logger.error(f"Failed to register blueprints: {e}")
        
    # App context tearing down
    @app.teardown_appcontext
    def close_db_connection(exception):
        Database.close_connection()
        
    # Global index route
    @app.route('/')
    def index():
        return render_template('index.html')
        
    # Error handlers
    @app.errorhandler(404)
    def not_found(error):
        return render_template('404.html'), 404

    @app.errorhandler(500)
    def internal_error(error):
        app.logger.error(f"Internal Server Error: {error}", exc_info=True)
        return render_template('500.html'), 500
        
    return app
