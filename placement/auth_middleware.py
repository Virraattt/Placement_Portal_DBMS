from functools import wraps
from flask import abort, flash, redirect, url_for
from flask_login import current_user

def requires_role(required_role):
    """
    Decorator to ensure the current_user has a specific role.
    Example: 
        @requires_role('Admin')
        def create_student(): ...
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            # Check if user is authenticated via Flask-Login
            if not current_user.is_authenticated:
                return redirect(url_for('auth.login'))
            
            # Direct role check (Admin overrides everything)
            if current_user.role != required_role and current_user.role != 'Admin':
                flash("You do not have permission to access that resource.", "danger")
                return abort(403)
                
            return f(*args, **kwargs)
        return decorated_function
    return decorator

def requires_permission(required_permission):
    """
    Decorator to strictly check against the unified Permissions schema.
    Requires linking current_user.id against the `role_permissions` join.
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated:
                return redirect(url_for('auth.login'))
                
            if current_user.role == 'Admin':
                return f(*args, **kwargs) # Admin implicit access
                
            if not current_user.has_permission(required_permission):
                flash(f"Missing required permission: {required_permission}", "danger")
                return abort(403)
                
            return f(*args, **kwargs)
        return decorated_function
    return decorator
