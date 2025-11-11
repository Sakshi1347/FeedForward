"""Analytics API routes for Faculty and Student dashboards"""

from flask import Blueprint, jsonify, session, request, render_template, redirect, url_for
from db_manager import load_feedbacks, load_users, get_faculty_feedbacks, get_student_feedbacks
from utils import analyze_sentiment, generate_ai_summary, detect_abusive_content, extract_strengths, extract_improvements
from datetime import datetime, timedelta
from collections import defaultdict
import json

analytics_bp = Blueprint('analytics', __name__)

@analytics_bp.route('/analytics/faculty/<faculty_email>')
def faculty_analytics(faculty_email):
    """Faculty analytics dashboard page"""
    if not session.get('logged_in') or session.get('role') != 'faculty':
        return redirect(url_for('auth.auth'))
    
    # Decode URL-encoded email
    from urllib.parse import unquote
    faculty_email = unquote(faculty_email)
    
    # Security: Only allow faculty to see their own analytics
    if session.get('email') != faculty_email:
        return redirect(url_for('auth.auth'))
    
    return render_template('faculty_analytics.html', user=session, faculty_email=faculty_email)

@analytics_bp.route('/analytics/student/<student_email>')
def student_analytics(student_email):
    """Student analytics dashboard page"""
    if not session.get('logged_in') or session.get('role') != 'student':
        return redirect(url_for('auth.auth'))
    
    # Decode URL-encoded email
    from urllib.parse import unquote
    student_email = unquote(student_email)
    
    # Security: Only allow students to see their own analytics
    if session.get('email') != student_email:
        return redirect(url_for('auth.auth'))
    
    return render_template('student_analytics.html', user=session, student_email=student_email)

@analytics_bp.route('/api/analytics/faculty/<faculty_email>')
def faculty_analytics_api(faculty_email):
    """API endpoint for faculty analytics data"""
    if not session.get('logged_in') or session.get('role') != 'faculty':
        return jsonify({'error': 'Unauthorized'}), 401
    
    # Decode URL-encoded email
    from urllib.parse import unquote
    faculty_email = unquote(faculty_email)
    
    # Security: Only allow faculty to see their own analytics
    if session.get('email') != faculty_email:
        return jsonify({'error': 'Forbidden'}), 403
    
    feedbacks = get_faculty_feedbacks(faculty_email)
    
    # Calculate average rating per subject
    subject_ratings = defaultdict(list)
    ratings = []
    sentiments = {'positive': 0, 'neutral': 0, 'negative': 0}
    abusive_count = 0
    all_feedback_texts = []
    
    for feedback in feedbacks:
        subject = feedback.get('subject', 'General')
        rating = feedback.get('rating')
        feedback_text = feedback.get('feedback', '')
        
        if rating:
            try:
                rating_value = float(rating)
                ratings.append(rating_value)
                subject_ratings[subject].append(rating_value)
            except (ValueError, TypeError):
                pass
 
        contains_abusive = feedback.get('contains_abusive')

        if feedback_text:
            all_feedback_texts.append(feedback_text)
            # Analyze sentiment
            sentiment = analyze_sentiment(feedback_text)
            sentiments[sentiment] += 1

        if contains_abusive is None and feedback_text:
            contains_abusive = detect_abusive_content(feedback_text)

        if contains_abusive:
            abusive_count += 1
    
    # Calculate average ratings per subject
    subject_avg_ratings = {}
    for subject, subject_ratings_list in subject_ratings.items():
        if subject_ratings_list:
            subject_avg_ratings[subject] = round(sum(subject_ratings_list) / len(subject_ratings_list), 1)
    
    overall_avg_rating = round(sum(ratings) / len(ratings), 1) if ratings else 0
    
    # Generate AI summary
    ai_summary = generate_ai_summary(all_feedback_texts) if all_feedback_texts else "No feedback available yet."
    
    # Extract strengths and improvements
    strengths = extract_strengths(all_feedback_texts) if all_feedback_texts else []
    improvements = extract_improvements(all_feedback_texts) if all_feedback_texts else []
    
    # Calculate performance trend (by month)
    monthly_ratings = defaultdict(list)
    for feedback in feedbacks:
        rating = feedback.get('rating')
        timestamp = feedback.get('timestamp')
        if rating and timestamp:
            try:
                rating_value = float(rating)
                # Parse timestamp and get month
                if 'T' in timestamp:
                    dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                else:
                    dt = datetime.strptime(timestamp, '%Y-%m-%d %H:%M:%S')
                month_key = dt.strftime('%Y-%m')
                monthly_ratings[month_key].append(rating_value)
            except (ValueError, TypeError, AttributeError) as e:
                pass
    
    # Calculate monthly averages
    trend_data = []
    for month in sorted(monthly_ratings.keys()):
        avg_rating = sum(monthly_ratings[month]) / len(monthly_ratings[month])
        trend_data.append({
            'month': month,
            'average_rating': round(avg_rating, 1)
        })
    
    return jsonify({
        'faculty_email': faculty_email,
        'total_feedbacks': len(feedbacks),
        'overall_avg_rating': overall_avg_rating,
        'subject_ratings': subject_avg_ratings,
        'ai_summary': ai_summary,
        'strengths': strengths,
        'improvements': improvements,
        'sentiment_distribution': sentiments,
        'abusive_feedback_count': abusive_count,
        'performance_trend': trend_data
    })

@analytics_bp.route('/api/analytics/student/<student_email>')
def student_analytics_api(student_email):
    """API endpoint for student analytics data"""
    if not session.get('logged_in') or session.get('role') != 'student':
        return jsonify({'error': 'Unauthorized'}), 401
    
    # Decode URL-encoded email
    from urllib.parse import unquote
    student_email = unquote(student_email)
    
    # Security: Only allow students to see their own analytics
    if session.get('email') != student_email:
        return jsonify({'error': 'Forbidden'}), 403
    
    feedbacks = get_student_feedbacks(student_email)
    users = load_users()
    
    # Get all available subjects/faculties
    all_faculties = users.get('teachers', [])
    all_subjects = set()
    for feedback in feedbacks:
        all_subjects.add(feedback.get('subject', 'General'))
    
    # Subjects given feedback for
    subjects_feedback = {}
    for feedback in feedbacks:
        subject = feedback.get('subject', 'General')
        faculty_name = feedback.get('faculty_name', 'Unknown')
        if subject not in subjects_feedback:
            subjects_feedback[subject] = []
        subjects_feedback[subject].append({
            'faculty_name': faculty_name,
            'rating': feedback.get('rating'),
            'timestamp': feedback.get('timestamp')
        })
    
    # Feedback submission history (by date)
    submission_history = defaultdict(int)
    for feedback in feedbacks:
        timestamp = feedback.get('timestamp')
        if timestamp:
            try:
                if 'T' in timestamp:
                    dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                else:
                    dt = datetime.strptime(timestamp, '%Y-%m-%d %H:%M:%S')
                date_key = dt.strftime('%Y-%m-%d')
                submission_history[date_key] += 1
            except (ValueError, TypeError, AttributeError) as e:
                pass
    
    # Convert to list for chart
    history_data = []
    for date in sorted(submission_history.keys()):
        history_data.append({
            'date': date,
            'count': submission_history[date]
        })
    
    # Calculate participation rate
    total_faculties = len(all_faculties)
    unique_faculties_feedback = len(set(f.get('faculty_email') for f in feedbacks))
    participation_rate = round((unique_faculties_feedback / total_faculties * 100), 1) if total_faculties > 0 else 0
    
    return jsonify({
        'student_email': student_email,
        'total_feedbacks': len(feedbacks),
        'subjects_feedback': subjects_feedback,
        'submission_history': history_data,
        'participation_rate': participation_rate,
        'total_faculties': total_faculties,
        'faculties_feedback_given': unique_faculties_feedback
    })

