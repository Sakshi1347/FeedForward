

import argparse
import json
from pathlib import Path
from datetime import datetime
import uuid
import sys

from db_manager import (
    init_database, load_users, load_feedbacks, load_replies,
    add_user, get_user_by_email, update_user, delete_user,
    get_faculties, get_faculty_feedbacks, get_student_feedbacks, 
    get_replies_for_feedback, add_feedback, add_reply
)

def display_users(users):
    if not users:
        print('\nNo users found.\n')
        return
    
    print('\n' + '=' * 80)
    print(f'USERS ({len(users)} total)')
    print('=' * 80)
    
    for idx, user in enumerate(users, 1):
        print(f'\n[{idx}] User ID: {user["id"]}')
        print(f'    Name: {user["name"]}')
        print(f'    Email: {user["email"]}')
        print(f'    Role: {user["role"].upper()}')
        created = datetime.fromisoformat(user.get("created_at", datetime.now().isoformat()))
        print(f'    Created: {created.strftime("%Y-%m-%d %H:%M:%S")}')
    
    print('\n' + '=' * 80 + '\n')

def display_stats():
    users = load_users()
    feedbacks = load_feedbacks()
    replies = load_replies()
    
    print('\n' + '=' * 80)
    print('DATABASE STATISTICS')
    print('=' * 80)
    print(f'Total Students: {len(users["students"])}')
    print(f'Total Teachers/Faculty: {len(users["teachers"])}')
    print(f'Total Users: {len(users["students"]) + len(users["teachers"])}')
    print(f'Total Feedbacks: {len(feedbacks)}')
    print(f'Total Replies: {len(replies)}')
    print('=' * 80 + '\n')

def main():
    parser = argparse.ArgumentParser(description='Database Management CLI')
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    view_users_parser = subparsers.add_parser('view-users', help='View all users')
    view_users_parser.add_argument('-r', '--role', choices=['student', 'faculty', 'all'], 
                                   default='all', help='Filter by role')
   
    subparsers.add_parser('view-students', help='View all students')
    
    subparsers.add_parser('view-teachers', help='View all teachers/faculty')
    
    add_user_parser = subparsers.add_parser('add-user', help='Add a new user')
    add_user_parser.add_argument('-n', '--name', required=True, help='Name of the user')
    add_user_parser.add_argument('-e', '--email', required=True, help='Email of the user')
    add_user_parser.add_argument('-p', '--password', required=True, help='Password for the user')
    add_user_parser.add_argument('-r', '--role', required=True, choices=['student', 'faculty'],
                                help='Role of the user')
   
    update_user_parser = subparsers.add_parser('update-user', help='Update user details')
    update_user_parser.add_argument('-e', '--email', required=True, help='Email of the user to update')
    update_user_parser.add_argument('-r', '--role', required=True, choices=['student', 'faculty'],
                                    help='Role of the user')
    update_user_parser.add_argument('-n', '--name', help='New name for the user')
    update_user_parser.add_argument('--new-email', help='New email for the user')
    update_user_parser.add_argument('-p', '--password', help='New password for the user')
   
    delete_user_parser = subparsers.add_parser('delete-user', help='Delete a user')
    delete_user_parser.add_argument('-e', '--email', required=True, help='Email of the user to delete')
    delete_user_parser.add_argument('-r', '--role', required=True, choices=['student', 'faculty'],
                                    help='Role of the user')
    
    subparsers.add_parser('stats', help='View database statistics')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    try:
        init_database()
        
        if args.command == 'view-users':
            users = load_users()
            if args.role == 'student':
                users_list = users['students']
            elif args.role == 'faculty':
                users_list = users['teachers']
            else:
                users_list = users['students'] + users['teachers']
            display_users(users_list)
        
        elif args.command == 'view-students':
            users = load_users()
            display_users(users['students'])
        
        elif args.command == 'view-teachers':
            users = load_users()
            display_users(users['teachers'])
        
        elif args.command == 'add-user':
            user_id = str(uuid.uuid4())
            user = add_user(user_id, args.role, args.name, args.email, args.password)
            print(f'\n Successfully added {args.role}: {user["name"]} ({user["email"]})\n')
        
        elif args.command == 'update-user':
            updates = {}
            if args.name:
                updates['name'] = args.name
            if args.new_email:
                updates['newEmail'] = args.new_email
            if args.password:
                updates['password'] = args.password
            
            if not updates:
                print('\n Error: At least one update field (--name, --new-email, or --password) must be provided\n')
                sys.exit(1)
            
            user = update_user(args.email, args.role, updates)
            print(f'\n Successfully updated user: {user["name"]} ({user["email"]})\n')
        
        elif args.command == 'delete-user':
            user = delete_user(args.email, args.role)
            print(f'\n Successfully deleted user: {user["name"]} ({user["email"]})\n')
        
        elif args.command == 'stats':
            display_stats()
    
    except ValueError as e:
        print(f'\n Error: {str(e)}\n')
        sys.exit(1)
    except Exception as e:
        print(f'\n Unexpected error: {str(e)}\n')
        sys.exit(1)

if __name__ == '__main__':
    main()
