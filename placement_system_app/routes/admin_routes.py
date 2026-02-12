from flask import Blueprint, render_template

bp = Blueprint('admin', __name__, template_folder='../templates')

@bp.route('/')
def dashboard():
    return render_template('admin/dashboard.html')

@bp.route('/departments')
def departments():
    return render_template('admin/departments.html')

@bp.route('/reports')
def reports():
    return render_template('admin/reports.html')
