from flask import Blueprint, render_template, request, redirect, url_for
from models.auth_model import AuthModel

bp = Blueprint('auth', __name__, template_folder='../templates')

@bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        # Placeholder: validate and set session
        return redirect(url_for('student.dashboard'))
    return render_template('auth/login.html')

@bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        # Placeholder: create user
        return redirect(url_for('auth.login'))
    return render_template('auth/register.html')
