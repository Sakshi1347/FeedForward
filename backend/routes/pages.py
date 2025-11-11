"""General page routes for the Student Feedback System"""

from flask import Blueprint, render_template, redirect, url_for, session
from db_manager import load_feedbacks, load_users

pages_bp = Blueprint('pages', __name__)

@pages_bp.route('/')
def index():
    if session.get('logged_in'):
        if session.get('role') == 'faculty':
            return redirect(url_for('dashboard.faculty_dashboard'))
        else:
            return redirect(url_for('dashboard.student_dashboard'))
    return redirect(url_for('auth.auth'))

@pages_bp.route('/home')
def home():
    if not session.get('logged_in'):
        return redirect(url_for('auth.auth'))
    if session.get('role') == 'faculty':
        return redirect(url_for('dashboard.faculty_dashboard'))
    return redirect(url_for('dashboard.student_dashboard'))

@pages_bp.route('/feedback')
def feedback():
    if not session.get('logged_in'):
        return redirect(url_for('auth.auth'))
    if session.get('role') == 'student':
        return redirect(url_for('dashboard.student_dashboard'))
    return render_template('feedback.html', user=session)

@pages_bp.route('/analytics', strict_slashes=False)
@pages_bp.route('/analytics/', strict_slashes=False)
def analytics():
    """Route to analytics - redirects based on user role"""
    if not session.get('logged_in'):
        return redirect(url_for('auth.auth'))
    
    # Redirect to role-specific analytics
    from urllib.parse import quote
    user_email = session.get('email')
    if session.get('role') == 'faculty':
        return redirect(url_for('analytics.faculty_analytics', faculty_email=quote(user_email, safe='')))
    else:
        return redirect(url_for('analytics.student_analytics', student_email=quote(user_email, safe='')))

@pages_bp.route('/contact')
def contact():
    if not session.get('logged_in'):
        return redirect(url_for('auth.auth'))
    return render_template('contact.html', user=session)
