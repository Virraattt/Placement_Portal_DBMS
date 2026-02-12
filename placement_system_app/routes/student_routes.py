from flask import Blueprint, render_template

bp = Blueprint('student', __name__, template_folder='../templates')

@bp.route('/')
def dashboard():
    return render_template('student/dashboard.html')

@bp.route('/profile')
def profile():
    return render_template('student/profile.html')

@bp.route('/eligible')
def eligible_companies():
    return render_template('student/eligible_companies.html')
