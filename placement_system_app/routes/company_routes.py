from flask import Blueprint, render_template

bp = Blueprint('company', __name__, template_folder='../templates')

@bp.route('/')
def dashboard():
    return render_template('company/dashboard.html')

@bp.route('/requirements')
def requirements():
    return render_template('company/requirements.html')
