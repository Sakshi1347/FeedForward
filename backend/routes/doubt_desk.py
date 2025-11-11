"""Doubt Desk routes for the Student Feedback System"""

from flask import Blueprint, render_template, request, redirect, url_for, session, jsonify
from db_manager import (
    get_faculties, add_doubt, get_student_doubts, get_faculty_doubts,
    get_replies_for_doubt, add_doubt_reply, get_doubt_by_id, get_user_by_email
)
from utils import generate_ai_response, analyze_question_context
from datetime import datetime
import uuid

doubt_bp = Blueprint('doubt', __name__)

@doubt_bp.route('/student-doubt-desk')
def student_doubt_desk():
    if not session.get('logged_in') or session.get('role') != 'student':
        return redirect(url_for('auth.auth'))
    
    faculties = get_faculties()
    student_email = session.get('email')
    student_doubts = get_student_doubts(student_email)
    
    for doubt in student_doubts:
        doubt['replies'] = get_replies_for_doubt(doubt.get('id'))
    
    total_doubts = len(student_doubts)
    answered_count = sum(1 for d in student_doubts if d.get('replies') and len(d.get('replies', [])) > 0)
    pending_count = total_doubts - answered_count
    
    return render_template('student_doubt_desk.html',
                         user=session,
                         faculties=faculties,
                         doubts=student_doubts,
                         total_doubts=total_doubts,
                         answered_count=answered_count,
                         pending_count=pending_count)

@doubt_bp.route('/submit-doubt', methods=['POST'])
def submit_doubt():
    if not session.get('logged_in') or session.get('role') != 'student':
        return redirect(url_for('auth.auth'))
    
    student_email = session.get('email')
    student_name = session.get('name')
    faculty_email = request.form.get('faculty_email')
    question = request.form.get('question', '').strip()
    
    if not question:
        return redirect(url_for('doubt.student_doubt_desk'))
    
    faculty = get_user_by_email(faculty_email, 'faculty')
    faculty_name = faculty['name'] if faculty else request.form.get('faculty_name', 'Unknown Faculty')
    
    doubt_id = str(uuid.uuid4())
    doubt = {
        'id': doubt_id,
        'student_email': student_email,
        'student_name': student_name,
        'faculty_email': faculty_email,
        'faculty_name': faculty_name,
        'question': question,
        'subject': request.form.get('subject', 'General Query'),
        'status': 'pending',
        'timestamp': datetime.now().isoformat(),
        'replies': []
    }
    
    add_doubt(doubt)
    return redirect(url_for('doubt.student_doubt_desk'))

@doubt_bp.route('/faculty-doubt-desk')
def faculty_doubt_desk():
    """Faculty doubt desk page"""
    if not session.get('logged_in') or session.get('role') != 'faculty':
        return redirect(url_for('auth.auth'))
    
    faculty_email = session.get('email')
    faculty_doubts = get_faculty_doubts(faculty_email)
    
    faculty_doubts.sort(key=lambda x: x.get('timestamp', ''), reverse=True)
    
    for doubt in faculty_doubts:
        doubt['replies'] = get_replies_for_doubt(doubt.get('id'))
       
        if doubt.get('replies') and len(doubt.get('replies', [])) > 0:
            doubt['status'] = 'answered'
        else:
            doubt['status'] = 'pending'
    
    total_doubts = len(faculty_doubts)
    pending_count = sum(1 for d in faculty_doubts if d.get('status') == 'pending')
    answered_count = sum(1 for d in faculty_doubts if d.get('status') == 'answered')
    
    # Get AI mode status from session
    ai_mode_enabled = session.get('ai_mode_enabled', False)
    
    return render_template('faculty_doubt_desk.html',
                         user=session,
                         doubts=faculty_doubts,
                         total_doubts=total_doubts,
                         pending_count=pending_count,
                         answered_count=answered_count,
                         ai_mode_enabled=ai_mode_enabled)

@doubt_bp.route('/reply-to-doubt', methods=['POST'])
def reply_to_doubt():
    """Handle faculty reply to doubt"""
    if not session.get('logged_in') or session.get('role') != 'faculty':
        return redirect(url_for('auth.auth'))
    
    doubt_id = request.form.get('doubt_id')
    reply_text = request.form.get('reply_text', '').strip()
    faculty_email = session.get('email')
    faculty_name = session.get('name')
    
    doubt = get_doubt_by_id(doubt_id)
    if not doubt or doubt.get('faculty_email') != faculty_email:
        return redirect(url_for('doubt.faculty_doubt_desk'))
    
    # Check if AI mode is enabled and no manual reply provided
    ai_mode_enabled = session.get('ai_mode_enabled', False)
    is_ai_reply = request.form.get('is_ai_reply', 'false') == 'true'
    
    if ai_mode_enabled and not reply_text and not is_ai_reply:
        # Auto-generate AI response
        question = doubt.get('question', '')
        subject = doubt.get('subject', 'General Query')
        context = analyze_question_context(question)
        reply_text = generate_ai_response(question, subject=subject, context=context)
        is_ai_reply = True
    
    if not reply_text:
        return redirect(url_for('doubt.faculty_doubt_desk'))
    
    reply_id = str(uuid.uuid4())
    reply = {
        'id': reply_id,
        'doubt_id': doubt_id,
        'faculty_email': faculty_email,
        'faculty_name': faculty_name if not is_ai_reply else f"{faculty_name} (AI Assistant)",
        'reply_text': reply_text,
        'timestamp': datetime.now().isoformat(),
        'is_ai_reply': is_ai_reply
    }
    
    add_doubt_reply(reply)
    return redirect(url_for('doubt.faculty_doubt_desk'))

@doubt_bp.route('/api/toggle-ai-mode', methods=['POST'])
def toggle_ai_mode():
    """Toggle AI mode on/off for faculty"""
    if not session.get('logged_in') or session.get('role') != 'faculty':
        return jsonify({'error': 'Unauthorized'}), 401
    
    data = request.get_json()
    ai_mode_enabled = data.get('enabled', False)
    session['ai_mode_enabled'] = ai_mode_enabled
    
    return jsonify({
        'success': True,
        'ai_mode_enabled': ai_mode_enabled,
        'message': 'AI Mode ' + ('enabled' if ai_mode_enabled else 'disabled')
    })

@doubt_bp.route('/api/generate-ai-response', methods=['POST'])
def generate_ai_response_api():
    """Generate AI response for a doubt question"""
    if not session.get('logged_in') or session.get('role') != 'faculty':
        return jsonify({'error': 'Unauthorized'}), 401
    
    data = request.get_json()
    doubt_id = data.get('doubt_id')
    question = data.get('question', '')
    subject = data.get('subject', 'General Query')
    
    if not question:
        return jsonify({'error': 'Question is required'}), 400
    
    doubt = get_doubt_by_id(doubt_id)
    if not doubt or doubt.get('faculty_email') != session.get('email'):
        return jsonify({'error': 'Invalid doubt'}), 400
    
    context = analyze_question_context(question)
    ai_response = generate_ai_response(question, subject=subject, context=context)
    
    return jsonify({
        'success': True,
        'response': ai_response,
        'context': context
    })

@doubt_bp.route('/api/ai-feedback', methods=['POST'])
def ai_feedback():
    """Record faculty feedback on AI responses"""
    if not session.get('logged_in') or session.get('role') != 'faculty':
        return jsonify({'error': 'Unauthorized'}), 401
    
    from utils import record_ai_feedback
    
    data = request.get_json()
    reply_id = data.get('reply_id')
    is_helpful = data.get('is_helpful', True)
    faculty_email = session.get('email')
    
    if not reply_id:
        return jsonify({'error': 'Reply ID is required'}), 400
    
    success = record_ai_feedback(reply_id, is_helpful, faculty_email)
    
    if success:
        return jsonify({
            'success': True,
            'message': 'Feedback recorded. The AI will learn from this!'
        })
    else:
        return jsonify({'error': 'Failed to record feedback'}), 400
