"""
Authentication Routes
Handles user login, registration, and session management
"""
import logging
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from placement.db import Database
import hashlib

logger = logging.getLogger(__name__)

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """User login"""
    if request.method == 'POST':
        try:
            email = request.form.get('email', '').strip()
            password = request.form.get('password', '').strip()
            
            if not all([email, password]):
                flash("Email and password are required.", "danger")
                return redirect(url_for('auth.login'))
            
            # Hash password for security
            password_hash = hashlib.md5(password.encode()).hexdigest()
            
            # Check user credentials
            user = Database.execute_query("""
                SELECT user_id, name, email, role 
                FROM users 
                WHERE email=%s AND password=%s
            """, (email, password_hash))
            
            if user:
                session['user_id'] = user[0]['user_id']
                session['user_name'] = user[0]['name']
                session['user_email'] = user[0]['email']
                session['user_role'] = user[0]['role']
                
                # Log login
                Database.execute_update("""
                    INSERT INTO login_logs (user_id, login_time, ip_address) 
                    VALUES (%s, NOW(), %s)
                """, (user[0]['user_id'], request.remote_addr))
                
                flash(f"Welcome back, {user[0]['name']}!", 'success')
                return redirect(url_for('dashboard.dashboard'))
            else:
                flash("Invalid email or password.", "danger")
                
        except Exception as e:
            logger.error(f"Error during login: {e}", exc_info=True)
            flash("Login failed. Please try again.", "danger")
    
    return render_template('auth/login.html')

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """User registration"""
    if request.method == 'POST':
        try:
            name = request.form.get('name', '').strip()
            email = request.form.get('email', '').strip()
            password = request.form.get('password', '').strip()
            role = request.form.get('role', 'student')
            
            if not all([name, email, password]):
                flash("All fields are required.", "danger")
                return redirect(url_for('auth.register'))
            
            # Hash password
            password_hash = hashlib.md5(password.encode()).hexdigest()
            
            # Create user
            query = """
                INSERT INTO users (name, email, password, role) 
                VALUES (%s, %s, %s, %s)
            """
            Database.execute_update(query, (name, email, password_hash, role))
            
            flash("Registration successful! Please login.", 'success')
            return redirect(url_for('auth.login'))
            
        except Exception as e:
            logger.error(f"Error during registration: {e}", exc_info=True)
            flash("Registration failed. Please try again.", "danger")
    
    return render_template('auth/register.html')

@auth_bp.route('/logout')
def logout():
    """User logout"""
    try:
        if 'user_id' in session:
            # Log logout
            Database.execute_update("""
                INSERT INTO login_logs (user_id, logout_time, ip_address) 
                VALUES (%s, NOW(), %s)
            """, (session['user_id'], request.remote_addr))
        
        # Clear session
        session.clear()
        flash("You have been logged out.", 'success')
        
    except Exception as e:
        logger.error(f"Error during logout: {e}", exc_info=True)
    
    return redirect(url_for('auth.login'))

@auth_bp.route('/profile')
def profile():
    """User profile"""
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    
    try:
        user = Database.execute_query("""
            SELECT u.*, 
                   COUNT(ll.login_time) as login_count
            FROM users u
            LEFT JOIN login_logs ll ON u.user_id = ll.user_id
            WHERE u.user_id=%s
            GROUP BY u.user_id
        """, (session['user_id'],))
        
        recent_logins = Database.execute_query("""
            SELECT login_time, logout_time, ip_address
            FROM login_logs
            WHERE user_id=%s
            ORDER BY login_time DESC
            LIMIT 10
        """, (session['user_id'],))
        
        return render_template('auth/profile.html', 
                             user=user[0] if user else None, 
                             recent_logins=recent_logins)
    except Exception as e:
        logger.error(f"Error loading profile: {e}", exc_info=True)
        flash("Error loading profile.", "danger")
        return redirect(url_for('dashboard.dashboard'))
