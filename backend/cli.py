
import click
from flask import Flask
from flask.cli import with_appcontext
from db import db
from models import User, Feedback, Reply
from datetime import datetime
import uuid

def init_db():
    db.create_all()
    click.echo('Database initialized!')

def register_cli_commands(app: Flask):
    
    @app.cli.command('init-db')
    @with_appcontext
    def init_db_command():
        init_db()
    
    @app.cli.command('view-users')
    @click.option('--role', type=click.Choice(['student', 'faculty', 'all']), 
                  default='all', help='Filter by role (student, faculty, or all)')
    @with_appcontext
    def view_users(role):
        if role == 'all':
            users = User.query.all()
            click.echo(f'\n{"="*80}')
            click.echo(f'ALL USERS ({len(users)} total)')
            click.echo(f'{"="*80}')
        elif role == 'student':
            users = User.query.filter_by(role='student').all()
            click.echo(f'\n{"="*80}')
            click.echo(f'STUDENTS ({len(users)} total)')
            click.echo(f'{"="*80}')
        else:
            users = User.query.filter_by(role='faculty').all()
            click.echo(f'\n{"="*80}')
            click.echo(f'TEACHERS/FACULTY ({len(users)} total)')
            click.echo(f'{"="*80}')
        
        if not users:
            click.echo('No users found.')
            return
        
        for idx, user in enumerate(users, 1):
            click.echo(f'\n[{idx}] User ID: {user.id}')
            click.echo(f'    Name: {user.name}')
            click.echo(f'    Email: {user.email}')
            click.echo(f'    Role: {user.role.upper()}')
            click.echo(f'    Created: {user.created_at.strftime("%Y-%m-%d %H:%M:%S") if user.created_at else "N/A"}')
        click.echo('\n' + '='*80)
    
    @app.cli.command('view-students')
    @with_appcontext
    def view_students():
        users = User.query.filter_by(role='student').all()
        click.echo(f'\n{"="*80}')
        click.echo(f'STUDENTS ({len(users)} total)')
        click.echo(f'{"="*80}')
        
        if not users:
            click.echo('No students found.')
            return
        
        for idx, user in enumerate(users, 1):
            click.echo(f'\n[{idx}] User ID: {user.id}')
            click.echo(f'    Name: {user.name}')
            click.echo(f'    Email: {user.email}')
            click.echo(f'    Role: {user.role.upper()}')
            click.echo(f'    Created: {user.created_at.strftime("%Y-%m-%d %H:%M:%S") if user.created_at else "N/A"}')
        click.echo('\n' + '='*80)
    
    @app.cli.command('view-teachers')
    @with_appcontext
    def view_teachers():
        """View all teachers/faculty"""
        users = User.query.filter_by(role='faculty').all()
        click.echo(f'\n{"="*80}')
        click.echo(f'TEACHERS/FACULTY ({len(users)} total)')
        click.echo(f'{"="*80}')
        
        if not users:
            click.echo('No teachers found.')
            return
        
        for idx, user in enumerate(users, 1):
            click.echo(f'\n[{idx}] User ID: {user.id}')
            click.echo(f'    Name: {user.name}')
            click.echo(f'    Email: {user.email}')
            click.echo(f'    Role: {user.role.upper()}')
            click.echo(f'    Created: {user.created_at.strftime("%Y-%m-%d %H:%M:%S") if user.created_at else "N/A"}')
        click.echo('\n' + '='*80)
    
    @app.cli.command('delete-user')
    @click.option('--email', required=True, help='Email of the user to delete')
    @click.option('--role', type=click.Choice(['student', 'faculty']), 
                  required=True, help='Role of the user (student or faculty)')
    @click.confirmation_option(prompt='Are you sure you want to delete this user?')
    @with_appcontext
    def delete_user(email, role):
        """Delete a user by email and role"""
        user = User.query.filter_by(email=email, role=role).first()
        if not user:
            click.echo(f'Error: User with email {email} and role {role} not found.')
            return
        
        if role == 'student':
            Feedback.query.filter_by(student_email=email).delete()
        else:
            feedbacks = Feedback.query.filter_by(faculty_email=email).all()
            for feedback in feedbacks:
                Reply.query.filter_by(feedback_id=feedback.id).delete()
            Feedback.query.filter_by(faculty_email=email).delete()
        
        db.session.delete(user)
        db.session.commit()
        click.echo(f'Successfully deleted user {user.name} ({email})')
    
    @app.cli.command('update-user')
    @click.option('--email', required=True, help='Email of the user to update')
    @click.option('--role', type=click.Choice(['student', 'faculty']), 
                  required=True, help='Role of the user (student or faculty)')
    @click.option('--name', help='New name for the user')
    @click.option('--new-email', help='New email for the user')
    @click.option('--password', help='New password for the user')
    @with_appcontext
    def update_user(email, role, name, new_email, password):
        """Update user details"""
        user = User.query.filter_by(email=email, role=role).first()
        if not user:
            click.echo(f'Error: User with email {email} and role {role} not found.')
            return
        
        if name:
            user.name = name
            click.echo(f'Updated name to: {name}')
        
        if new_email:
            existing = User.query.filter_by(email=new_email).first()
            if existing:
                click.echo(f'Error: Email {new_email} already exists.')
                return
            user.email = new_email
            click.echo(f'Updated email to: {new_email}')
        
        if password:
            user.password = password
            click.echo('Updated password')
        
        user.updated_at = datetime.utcnow()
        db.session.commit()
        click.echo(f'Successfully updated user: {user.name} ({user.email})')
    
    @app.cli.command('add-user')
    @click.option('--name', required=True, help='Name of the user')
    @click.option('--email', required=True, help='Email of the user')
    @click.option('--password', required=True, help='Password for the user')
    @click.option('--role', type=click.Choice(['student', 'faculty']), 
                  required=True, help='Role of the user (student or faculty)')
    @with_appcontext
    def add_user(name, email, password, role):
        
        existing = User.query.filter_by(email=email, role=role).first()
        if existing:
            click.echo(f'Error: User with email {email} and role {role} already exists.')
            return
        
        user_id = str(uuid.uuid4())
        new_user = User(id=user_id, role=role, name=name, email=email, password=password)
        db.session.add(new_user)
        db.session.commit()
        click.echo(f'Successfully added {role}: {name} ({email})')
    
    @app.cli.command('view-feedbacks')
    @click.option('--faculty-email', help='Filter by faculty email')
    @click.option('--student-email', help='Filter by student email')
    @with_appcontext
    def view_feedbacks(faculty_email, student_email):
        
        if faculty_email:
            feedbacks = Feedback.query.filter_by(faculty_email=faculty_email).all()
            click.echo(f'\n{"="*80}')
            click.echo(f'FEEDBACKS FOR FACULTY: {faculty_email} ({len(feedbacks)} total)')
            click.echo(f'{"="*80}')
        elif student_email:
            feedbacks = Feedback.query.filter_by(student_email=student_email).all()
            click.echo(f'\n{"="*80}')
            click.echo(f'FEEDBACKS BY STUDENT: {student_email} ({len(feedbacks)} total)')
            click.echo(f'{"="*80}')
        else:
            feedbacks = Feedback.query.all()
            click.echo(f'\n{"="*80}')
            click.echo(f'ALL FEEDBACKS ({len(feedbacks)} total)')
            click.echo(f'{"="*80}')
        
        if not feedbacks:
            click.echo('No feedbacks found.')
            return
        
        for idx, feedback in enumerate(feedbacks, 1):
            click.echo(f'\n[{idx}] Feedback ID: {feedback.id}')
            click.echo(f'    Student: {feedback.student_name} ({feedback.student_email})')
            click.echo(f'    Faculty: {feedback.faculty_name} ({feedback.faculty_email})')
            click.echo(f'    Subject: {feedback.subject}')
            click.echo(f'    Rating: {feedback.rating or "N/A"}')
            click.echo(f'    Feedback: {feedback.feedback_text[:100]}{"..." if len(feedback.feedback_text) > 100 else ""}')
            click.echo(f'    Replies: {len(feedback.replies)}')
            click.echo(f'    Date: {feedback.timestamp.strftime("%Y-%m-%d %H:%M:%S") if feedback.timestamp else "N/A"}')
        click.echo('\n' + '='*80)
    
    @app.cli.command('delete-feedback')
    @click.option('--id', required=True, help='ID of the feedback to delete')
    @click.confirmation_option(prompt='Are you sure you want to delete this feedback and all its replies?')
    @with_appcontext
    def delete_feedback(id):
        feedback = Feedback.query.filter_by(id=id).first()
        if not feedback:
            click.echo(f'Error: Feedback with ID {id} not found.')
            return
        
        db.session.delete(feedback)
        db.session.commit()
        click.echo(f'Successfully deleted feedback {id}')
    
    @app.cli.command('stats')
    @with_appcontext
    def stats():
        students_count = User.query.filter_by(role='student').count()
        faculty_count = User.query.filter_by(role='faculty').count()
        feedbacks_count = Feedback.query.count()
        replies_count = Reply.query.count()
        
        click.echo(f'\n{"="*80}')
        click.echo('DATABASE STATISTICS')
        click.echo(f'{"="*80}')
        click.echo(f'Total Students: {students_count}')
        click.echo(f'Total Teachers/Faculty: {faculty_count}')
        click.echo(f'Total Users: {students_count + faculty_count}')
        click.echo(f'Total Feedbacks: {feedbacks_count}')
        click.echo(f'Total Replies: {replies_count}')
        click.echo(f'{"="*80}\n')
