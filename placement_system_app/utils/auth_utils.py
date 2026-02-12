from flask import session, redirect, url_for

def login_user(user):
    session['user_id'] = user.get('id')
    session['role'] = user.get('role')

def logout_user():
    session.clear()

def current_user():
    uid = session.get('user_id')
    if not uid:
        return None
    return {'id': uid, 'role': session.get('role')}

def require_role(role):
    def decorator(fn):
        def wrapper(*args, **kwargs):
            if session.get('role') != role:
                return redirect(url_for('auth.login'))
            return fn(*args, **kwargs)
        wrapper.__name__ = fn.__name__
        return wrapper
    return decorator
