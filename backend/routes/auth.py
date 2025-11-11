from flask import Blueprint, render_template, request, redirect, url_for, session
from db_manager import get_user_by_email, add_user
from utils import get_user_id
import uuid

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/auth')
def auth():
    return render_template('auth.html')

@auth_bp.route('/register', methods=['POST'])
def register():
    role = request.form['role']
    name = request.form['name']
    email = request.form['email']
    password = request.form['password']
    
    
    existing_user = get_user_by_email(email, role)
    if existing_user:
        return render_template('auth.html', error='User with this email already exists!')
    
   
    try:
        user_id = str(uuid.uuid4())
        user = add_user(user_id, role, name, email, password)
    except ValueError as e:
        return render_template('auth.html', error=str(e))
   
    session['logged_in'] = True
    session['role'] = role
    session['name'] = name
    session['email'] = email
    session['user_id'] = user_id
   
    if role == 'faculty':
        return redirect(url_for('dashboard.faculty_dashboard'))
    else:
        return redirect(url_for('dashboard.student_dashboard'))

@auth_bp.route('/login', methods=['POST'])
def login():
    """Handle user login"""
    role = request.form['role']
    email = request.form['email']
    password = request.form['password']
    
    user = get_user_by_email(email, role)
    if user and user['password'] == password:
       
        session['logged_in'] = True
        session['role'] = role
        session['name'] = user['name']
        session['email'] = email
        session['user_id'] = user['id']
        
        if role == 'faculty':
            return redirect(url_for('dashboard.faculty_dashboard'))
        else:
            return redirect(url_for('dashboard.student_dashboard'))
    
    return render_template('auth.html', error='Invalid credentials!')

@auth_bp.route('/logout')
def logout():
    """Handle user logout"""
    session.clear()
    return redirect(url_for('auth.auth'))
