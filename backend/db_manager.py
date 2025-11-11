

import json
import os
from pathlib import Path
from datetime import datetime
import uuid

BASE_DIR = Path(__file__).parent
DB_DIR = BASE_DIR / 'database'
USERS_FILE = DB_DIR / 'users.json'
FEEDBACKS_FILE = DB_DIR / 'feedbacks.json'
REPLIES_FILE = DB_DIR / 'replies.json'
DOUBTS_FILE = DB_DIR / 'doubts.json'
DOUBT_REPLIES_FILE = DB_DIR / 'doubt_replies.json'
AI_KNOWLEDGE_BASE_FILE = DB_DIR / 'ai_knowledge_base.json'

DB_DIR.mkdir(exist_ok=True)

def init_database():
    if not USERS_FILE.exists():
        with open(USERS_FILE, 'w') as f:
            json.dump({'students': [], 'teachers': []}, f, indent=2)
    
    if not FEEDBACKS_FILE.exists():
        with open(FEEDBACKS_FILE, 'w') as f:
            json.dump([], f, indent=2)
    
    if not REPLIES_FILE.exists():
        with open(REPLIES_FILE, 'w') as f:
            json.dump([], f, indent=2)
    
    if not DOUBTS_FILE.exists():
        with open(DOUBTS_FILE, 'w') as f:
            json.dump([], f, indent=2)
    
    if not DOUBT_REPLIES_FILE.exists():
        with open(DOUBT_REPLIES_FILE, 'w') as f:
            json.dump([], f, indent=2)
    
    if not AI_KNOWLEDGE_BASE_FILE.exists():
        with open(AI_KNOWLEDGE_BASE_FILE, 'w') as f:
            json.dump({
                "verified_answers": [],
                "subject_knowledge": {
                    "dbms": {"concepts": {}, "common_questions": []},
                    "programming": {"concepts": {}, "common_questions": []},
                    "mathematics": {"concepts": {}, "common_questions": []}
                },
                "feedback_data": {"helpful_responses": [], "incorrect_responses": []}
            }, f, indent=2)

def load_users():
    init_database()
    try:
        with open(USERS_FILE, 'r') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {'students': [], 'teachers': []}

def load_feedbacks():
    init_database()
    try:
        with open(FEEDBACKS_FILE, 'r') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []

def load_replies():
    init_database()
    try:
        with open(REPLIES_FILE, 'r') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []

def save_users(users):
    with open(USERS_FILE, 'w') as f:
        json.dump(users, f, indent=2)

def save_feedbacks(feedbacks):
    with open(FEEDBACKS_FILE, 'w') as f:
        json.dump(feedbacks, f, indent=2)

def save_replies(replies):
    with open(REPLIES_FILE, 'w') as f:
        json.dump(replies, f, indent=2)

def get_user_by_email(email, role):
    users = load_users()
    user_list = users['students'] if role == 'student' else users['teachers']
    
    for user in user_list:
        if user['email'] == email:
            return user
    return None

def add_user(user_id, role, name, email, password):
    users = load_users()
    
    all_users = users['students'] + users['teachers']
    if any(u['email'] == email and u.get('role') == role for u in all_users):
        raise ValueError(f'User with email {email} and role {role} already exists')
    
    user = {
        'id': user_id,
        'name': name,
        'email': email,
        'password': password,
        'role': role,
        'created_at': datetime.now().isoformat(),
        'updated_at': datetime.now().isoformat()
    }
    
    if role == 'student':
        users['students'].append(user)
    elif role == 'faculty':
        users['teachers'].append(user)
    else:
        raise ValueError(f'Invalid role: {role}')
    
    save_users(users)
    return user

def get_faculties():
    users = load_users()
    return [{'id': f['id'], 'name': f['name'], 'email': f['email']} for f in users['teachers']]

def get_faculty_feedbacks(faculty_email):
    feedbacks = load_feedbacks()
    return [f for f in feedbacks if f.get('faculty_email') == faculty_email]

def get_student_feedbacks(student_email):
    feedbacks = load_feedbacks()
    return [f for f in feedbacks if f.get('student_email') == student_email]

def get_replies_for_feedback(feedback_id):
    replies = load_replies()
    return [r for r in replies if r.get('feedback_id') == feedback_id]

def add_feedback(feedback):
    feedbacks = load_feedbacks()
    feedbacks.append(feedback)
    save_feedbacks(feedbacks)
    return feedback

def add_reply(reply):
    replies = load_replies()
    replies.append(reply)
    save_replies(replies)
    return reply

def update_user(email, role, updates):
    users = load_users()
    user_list = users['students'] if role == 'student' else users['teachers']
    
    for user in user_list:
        if user['email'] == email:
            if 'name' in updates:
                user['name'] = updates['name']
            if 'newEmail' in updates:
                all_users = users['students'] + users['teachers']
                if any(u['email'] == updates['newEmail'] for u in all_users):
                    raise ValueError(f'Email {updates["newEmail"]} already exists')
                user['email'] = updates['newEmail']
            if 'password' in updates:
                user['password'] = updates['password']
            user['updated_at'] = datetime.now().isoformat()
            
            save_users(users)
            return user
    
    raise ValueError(f'User with email {email} and role {role} not found')

def delete_user(email, role):
    users = load_users()
    user_list = users['students'] if role == 'student' else users['teachers']
    
    deleted_user = None
    for idx, user in enumerate(user_list):
        if user['email'] == email:
            deleted_user = user
            user_list.pop(idx)
            break
    
    if not deleted_user:
        raise ValueError(f'User with email {email} and role {role} not found')
    
    save_users(users)
    
    feedbacks = load_feedbacks()
    filtered_feedbacks = [f for f in feedbacks if 
                          (role == 'student' and f.get('student_email') != email) or
                          (role == 'faculty' and f.get('faculty_email') != email)]
    save_feedbacks(filtered_feedbacks)
    
    if role == 'faculty':
        replies = load_replies()
        filtered_replies = [r for r in replies if r.get('faculty_email') != email]
        save_replies(filtered_replies)
    
    return deleted_user

def load_doubts():
    init_database()
    try:
        with open(DOUBTS_FILE, 'r') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []

def load_doubt_replies():
    init_database()
    try:
        with open(DOUBT_REPLIES_FILE, 'r') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []

def save_doubts(doubts):
    with open(DOUBTS_FILE, 'w') as f:
        json.dump(doubts, f, indent=2)

def save_doubt_replies(replies):
    with open(DOUBT_REPLIES_FILE, 'w') as f:
        json.dump(replies, f, indent=2)

def add_doubt(doubt):
    doubts = load_doubts()
    doubts.append(doubt)
    save_doubts(doubts)
    return doubt

def get_student_doubts(student_email):
    doubts = load_doubts()
    return [d for d in doubts if d.get('student_email') == student_email]

def get_faculty_doubts(faculty_email):
    doubts = load_doubts()
    return [d for d in doubts if d.get('faculty_email') == faculty_email]

def get_doubt_by_id(doubt_id):
    doubts = load_doubts()
    for doubt in doubts:
        if doubt.get('id') == doubt_id:
            return doubt
    return None

def get_replies_for_doubt(doubt_id):
    replies = load_doubt_replies()
    return [r for r in replies if r.get('doubt_id') == doubt_id]

def add_doubt_reply(reply):
    replies = load_doubt_replies()
    replies.append(reply)
    save_doubt_replies(replies)
    return reply

def load_ai_knowledge_base():
    """Load AI knowledge base"""
    init_database()
    try:
        with open(AI_KNOWLEDGE_BASE_FILE, 'r') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {
            "verified_answers": [],
            "subject_knowledge": {},
            "feedback_data": {"helpful_responses": [], "incorrect_responses": []}
        }

def save_ai_knowledge_base(knowledge_base):
    """Save AI knowledge base"""
    with open(AI_KNOWLEDGE_BASE_FILE, 'w') as f:
        json.dump(knowledge_base, f, indent=2)
