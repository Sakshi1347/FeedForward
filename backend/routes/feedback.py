"""Feedback routes for the Student Feedback System"""

from flask import Blueprint, render_template, request, redirect, url_for, session
from db_manager import get_user_by_email, add_feedback, add_reply
from datetime import datetime
import uuid
from utils import filter_abusive_content

feedback_bp = Blueprint('feedback', __name__)

@feedback_bp.route('/submit-feedback', methods=['POST'])
def submit_feedback():
    if not session.get('logged_in') or session.get('role') != 'student':
        return redirect(url_for('auth.auth'))
    
    student_email = session.get('email')
    student_name = session.get('name')
    faculty_email = request.form.get('faculty_email')
    
    faculty = get_user_by_email(faculty_email, 'faculty')
    faculty_name = faculty['name'] if faculty else request.form.get('faculty_name', 'Unknown Faculty')
    
    subject = request.form.get('subject', 'General')
    feedback_text = request.form.get('feedback', '')
    rating = request.form.get('rating', '')
    anonymous_flag = request.form.get('anonymous') in ('1', 'true', 'on')
    display_student_name = 'Anonymous User' if anonymous_flag else student_name
    sanitized_feedback, contains_abusive = filter_abusive_content(feedback_text)
    
    feedback_id = str(uuid.uuid4())
    feedback = {
        'id': feedback_id,
        'student_email': student_email,
        'student_name': display_student_name,
        'faculty_email': faculty_email,
        'faculty_name': faculty_name,
        'subject': subject,
        'feedback': sanitized_feedback,
        'rating': rating,
        'timestamp': datetime.now().isoformat(),
        'replies': [],
        'is_anonymous': anonymous_flag,
        'contains_abusive': contains_abusive
    }
    
    add_feedback(feedback)
    return redirect(url_for('dashboard.student_feedback_history'))

@feedback_bp.route('/reply', methods=['POST'])
def reply():
    if not session.get('logged_in') or session.get('role') != 'faculty':
        return redirect(url_for('auth.auth'))
    
    feedback_id = request.form.get('feedback_id')
    reply_text = request.form.get('reply_text', '')
    faculty_email = session.get('email')
    faculty_name = session.get('name')
    
    reply_id = str(uuid.uuid4())
    reply_data = {
        'id': reply_id,
        'feedback_id': feedback_id,
        'faculty_email': faculty_email,
        'faculty_name': faculty_name,
        'reply_text': reply_text,
        'timestamp': datetime.now().isoformat()
    }
    
    add_reply(reply_data)
    return redirect(url_for('dashboard.faculty_dashboard'))
