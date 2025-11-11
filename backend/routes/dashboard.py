"""Dashboard routes for the Student Feedback System"""

from flask import Blueprint, render_template, redirect, url_for, session
from utils import get_faculties, get_faculty_feedbacks, get_student_feedbacks, get_replies_for_feedback

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route('/faculty-dashboard')
def faculty_dashboard():
    if not session.get('logged_in') or session.get('role') != 'faculty':
        return redirect(url_for('auth.auth'))
    
    faculty_email = session.get('email')
    faculty_feedbacks = get_faculty_feedbacks(faculty_email)
   
    for feedback in faculty_feedbacks:
        feedback['replies'] = get_replies_for_feedback(feedback.get('id'))
    
    total_feedbacks = len(faculty_feedbacks)
    pending_count = sum(1 for f in faculty_feedbacks if not f.get('replies') or len(f.get('replies', [])) == 0)
    replied_count = sum(1 for f in faculty_feedbacks if f.get('replies') and len(f.get('replies', [])) > 0)
    
    return render_template('faculty_dashboard.html', 
                         user=session, 
                         feedbacks=faculty_feedbacks,
                         total_feedbacks=total_feedbacks,
                         pending_count=pending_count,
                         replied_count=replied_count)

@dashboard_bp.route('/student-dashboard')
def student_dashboard():
    if not session.get('logged_in') or session.get('role') != 'student':
        return redirect(url_for('auth.auth'))
    
    faculties = get_faculties()
    return render_template('student_dashboard.html', user=session, faculties=faculties)

@dashboard_bp.route('/student-feedback-history')
def student_feedback_history():
    if not session.get('logged_in') or session.get('role') != 'student':
        return redirect(url_for('auth.auth'))
    
    student_email = session.get('email')
    student_feedbacks = get_student_feedbacks(student_email)
    
    for feedback in student_feedbacks:
        feedback['replies'] = get_replies_for_feedback(feedback.get('id'))
    
    total_feedbacks = len(student_feedbacks)
    with_replies = sum(1 for f in student_feedbacks if f.get('replies'))
    pending_count = total_feedbacks - with_replies
    
    return render_template('student_feedback_history.html', 
                         user=session, 
                         feedbacks=student_feedbacks,
                         total_feedbacks=total_feedbacks,
                         with_replies=with_replies,
                         pending_count=pending_count)
