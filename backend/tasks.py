from celery import Celery
from celery.schedules import crontab
import redis
import csv
import os
import sys
from datetime import datetime, timedelta
from dotenv import load_dotenv
load_dotenv()


sys.path.append(os.path.dirname(os.path.abspath(__file__)))

celery_app = Celery('quiz_app', broker='redis://localhost:6379/0')
celery_app.conf.beat_schedule = {
    'send-monthly-report': {
        'task': 'tasks.send_monthly_report',
        'schedule': crontab(minute=0, hour=0, day_of_month=1), 
    },
}

redis_client = redis.Redis(host='localhost', port=6379, db=0)

@celery_app.task
def generate_csv_report(role, user_id, start_date):
    from app import app
    
    with app.app_context():
        from models import db, User, Subject, Chapter, Quiz, Scores, UserAnswer
        
        reports_dir = 'reports'
        if not os.path.exists(reports_dir):
            os.makedirs(reports_dir)
        
        if role == 'admin':
            filename = f'admin_report.csv'
            filepath = os.path.join(reports_dir, filename)
            
            with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
                fieldnames = [
                    'username', 'email', 'subject', 'chapter', 'quiz_name', 
                    'date_of_quiz_creation', 'user_score', 'avg_quiz_score'
                ]
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()

                scores = Scores.query.filter(
                    Scores.time_stamp_of_attempt >= start_date
                ).all()
                print(f"Admin report: Found {len(scores)} scores since {start_date}")
                
                for score in scores:
                    user = User.query.get(score.user_id)
                    quiz = Quiz.query.get(score.quiz_id)
                    
                    if not user or not quiz:
                        print(f"Skipping score {score.id}: user or quiz not found")
                        continue
                        
                    chapter = Chapter.query.get(quiz.chapter_id)
                    subject = Subject.query.get(chapter.subject_id) if chapter else None
                    
                    if not chapter or not subject:
                        print(f"Skipping score {score.id}: chapter or subject not found")
                        continue
                    
                    # Calculate average score for this quiz
                    quiz_scores = Scores.query.filter_by(quiz_id=quiz.id).all()
                    avg_score = sum(s.total_score for s in quiz_scores) / len(quiz_scores) if quiz_scores else 0
                    
                    row_data = {
                        'username': user.username,
                        'email': user.email,
                        'subject': subject.name,
                        'chapter': chapter.name,
                        'quiz_name': quiz.name,
                        'date_of_quiz_creation': quiz.date_of_quiz.strftime('%Y-%m-%d') if quiz.date_of_quiz else 'N/A',
                        'user_score': score.total_score,
                        'avg_quiz_score': round(avg_score, 2)
                    }
                    
                    print(f"Writing row: {row_data}")
                    writer.writerow(row_data)
            
            redis_client.setex(f'report_file:{filename}', 2592000, filepath)
            
            return {
                'filename': filename,
                'filepath': filepath,
                'status': 'completed',
                'role': role,
                'user_id': user_id
            }
        elif role == 'user':
            user = User.query.get(user_id)
            if not user:
                raise Exception(f'User with id {user_id} not found')
            filename = f'user_report_{user.username}.csv'
            filepath = os.path.join(reports_dir, filename)
            
            cached_filepath = redis_client.get(f'report_file:{filename}')
            if cached_filepath:
                cached_filepath = cached_filepath.decode('utf-8')
                last_report_time = redis_client.get(f'last_report_time:{role}_{user_id}')
                
                if last_report_time:
                    last_report_time = datetime.fromisoformat(last_report_time.decode())
                    new_scores_count = Scores.query.filter_by(user_id=user_id).filter(
                        Scores.time_stamp_of_attempt > last_report_time
                    ).count()
                    
                    if new_scores_count > 0:
                        print(f"Found {new_scores_count} new scores, regenerating report")
                        redis_client.delete(f'report_file:{filename}')
                        
                        if os.path.exists(cached_filepath):
                            os.remove(cached_filepath)
                    else:
                        print("No new scores found, using cached report")
                        return {
                            'filename': filename,
                            'filepath': cached_filepath,
                            'status': 'cached',
                            'role': role,
                            'user_id': user_id
                        }
            
            with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
                fieldnames = [
                    'subject', 'chapter', 'quiz_name', 'date_of_attempt', 
                    'quiz_score', 'time_taken', 'avg_quiz_score'
                ]
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()

                user_scores = Scores.query.filter_by(user_id=user_id).filter(
                    Scores.time_stamp_of_attempt >= start_date
                ).all()
                
                print(f"User report: Found {len(user_scores)} scores for user {user_id} since {start_date}")
                
                for score in user_scores:
                    quiz = Quiz.query.get(score.quiz_id)
                    
                    if not quiz:
                        print(f"Skipping score {score.id}: quiz not found")
                        continue
                        
                    chapter = Chapter.query.get(quiz.chapter_id)
                    subject = Subject.query.get(chapter.subject_id) if chapter else None
                    
                    if not chapter or not subject:
                        print(f"Skipping score {score.id}: chapter or subject not found")
                        continue
                    
                    quiz_scores = Scores.query.filter_by(quiz_id=quiz.id).all()
                    avg_score = sum(s.total_score for s in quiz_scores) / len(quiz_scores) if quiz_scores else 0
                    
                    user_answers = UserAnswer.query.filter_by(
                        user_id=user_id, 
                        quiz_id=quiz.id
                    ).all()
                    total_time_taken = sum(answer.time_taken for answer in user_answers) if user_answers else 0
                    
                    row_data = {
                        'subject': subject.name,
                        'chapter': chapter.name,
                        'quiz_name': quiz.name,
                        'date_of_attempt': score.time_stamp_of_attempt.strftime('%Y-%m-%d'),
                        'quiz_score': score.total_score,
                        'time_taken': total_time_taken,
                        'avg_quiz_score': round(avg_score, 2)
                    }
                    
                    print(f"Writing user row: {row_data}")
                    writer.writerow(row_data)
            
            redis_client.setex(f'last_report_time:{role}_{user_id}', 2592000, datetime.now().isoformat())
            redis_client.setex(f'report_file:{filename}', 2592000, filepath)
            
            return {
                'filename': filename,
                'filepath': filepath,
                'status': 'completed',
                'role': role,
                'user_id': user_id
            }
        
@celery_app.task
def send_monthly_report():
    from models import Admin, User
    from mail import send_email

    today = datetime.utcnow()
    first_of_this_month = today.replace(day=1)
    last_month = first_of_this_month - timedelta(days=1)
    start_date = last_month.replace(day=1).strftime('%Y-%m-%d')
    
    generate_csv_report('admin', None, start_date)
    admin = Admin.query.first()
    with open('reports/admin_report.csv', 'rb') as f:
        attachment = f.read()
    send_email(
        to=admin.email,
        subject="Monthly Report",
        body="Please find attached the monthly report.",
        attachments=[('admin_report.csv', attachment)]
    )
    
    users = User.query.all()
    for user in users:
        # Generate a unique report for each user using their username
        result = generate_csv_report('user', user.id, start_date)
        user_report_path = result['filepath']
        with open(user_report_path, 'rb') as f:
            attachment = f.read()
        send_email(
            to=user.email,
            subject="Monthly Report",
            body="Please find attached your monthly report.",
            attachments=[(f'user_report_{user.username}.csv', attachment)]
        )
        
@celery_app.task
def send_quiz_reminder_email(to, subject, body):
    from app import app

    print("MAIL_SERVER:", app.config.get("MAIL_SERVER"))
    print("MAIL_PORT:", app.config.get("MAIL_PORT"))
    print("MAIL_USERNAME:", app.config.get("MAIL_USERNAME"))
    print("MAIL_PASSWORD:", app.config.get("MAIL_PASSWORD"))
    
    with app.app_context():
        from mail import send_email
        send_email(to, subject, body)