from flask import Flask
from routes import auth_routes, student_routes, company_routes, admin_routes


def create_app():
    app = Flask(__name__, template_folder='templates', static_folder='static')
    app.config.from_object('config.Config')

    app.register_blueprint(auth_routes.bp)
    app.register_blueprint(student_routes.bp, url_prefix='/student')
    app.register_blueprint(company_routes.bp, url_prefix='/company')
    app.register_blueprint(admin_routes.bp, url_prefix='/admin')

    return app


if __name__ == '__main__':
    create_app().run(debug=True)
