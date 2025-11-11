"""Database models for the Student Feedback System"""

from db import db
from datetime import datetime
import uuid

class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # 'student' or 'faculty'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    feedbacks_sent = db.relationship('Feedback', foreign_keys='Feedback.student_email', 
                                     backref='student', lazy=True, 
                                     primaryjoin='User.email==Feedback.student_email')
    
    def __repr__(self):
        return f'<User {self.name} ({self.role})>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'email': self.email,
            'role': self.role,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }


class Feedback(db.Model):
    __tablename__ = 'feedbacks'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    student_email = db.Column(db.String(100), db.ForeignKey('users.email'), nullable=False)
    student_name = db.Column(db.String(100), nullable=False)
    faculty_email = db.Column(db.String(100), nullable=False)
    faculty_name = db.Column(db.String(100), nullable=False)
    subject = db.Column(db.String(200), nullable=False)
    feedback_text = db.Column(db.Text, nullable=False)
    rating = db.Column(db.String(20))
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    
    replies = db.relationship('Reply', backref='feedback', lazy=True, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Feedback {self.id} by {self.student_name}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'student_email': self.student_email,
            'student_name': self.student_name,
            'faculty_email': self.faculty_email,
            'faculty_name': self.faculty_name,
            'subject': self.subject,
            'feedback': self.feedback_text,
            'rating': self.rating,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None,
            'replies': [reply.to_dict() for reply in self.replies]
        }


class Reply(db.Model):
    __tablename__ = 'replies'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    feedback_id = db.Column(db.String(36), db.ForeignKey('feedbacks.id'), nullable=False)
    faculty_email = db.Column(db.String(100), nullable=False)
    faculty_name = db.Column(db.String(100), nullable=False)
    reply_text = db.Column(db.Text, nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Reply {self.id} to feedback {self.feedback_id}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'feedback_id': self.feedback_id,
            'faculty_email': self.faculty_email,
            'faculty_name': self.faculty_name,
            'reply_text': self.reply_text,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None
        }


def get_user_by_email(email, role):
    user = User.query.filter_by(email=email, role=role).first()
    if user:
        return user.to_dict()
    return None

def add_user(user_id, role, name, email, password):
    from db import db
    user = User(id=user_id, role=role, name=name, email=email, password=password)
    db.session.add(user)
    db.session.commit()
    return user.to_dict()

def add_feedback(feedback):
    from db import db
    from datetime import datetime
    
    new_feedback = Feedback(
        id=feedback.get('id'),
        student_email=feedback.get('student_email'),
        student_name=feedback.get('student_name'),
        faculty_email=feedback.get('faculty_email'),
        faculty_name=feedback.get('faculty_name'),
        subject=feedback.get('subject'),
        feedback_text=feedback.get('feedback'),
        rating=feedback.get('rating')
    )
    db.session.add(new_feedback)
    db.session.commit()
    return new_feedback.to_dict()

def add_reply(reply):
    from db import db
    
    new_reply = Reply(
        id=reply.get('id'),
        feedback_id=reply.get('feedback_id'),
        faculty_email=reply.get('faculty_email'),
        faculty_name=reply.get('faculty_name'),
        reply_text=reply.get('reply_text')
    )
    db.session.add(new_reply)
    db.session.commit()
    return new_reply.to_dict()