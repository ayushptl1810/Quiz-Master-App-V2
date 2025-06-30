from app import app
from flask import request, redirect, url_for, flash, session, jsonify
from models import db, User, Subject, Chapter, Quiz, Question, Scores, Admin, UserAnswer
from werkzeug.security import generate_password_hash, check_password_hash
import jwt
from functools import wraps
from datetime import datetime


@app.route('/login', methods=['POST'])
def login():
   
    print("Login route hit")
    data = request.get_json()
    
    user = User.query.filter_by(email=data['email']).first()
    if user and user.check_password(data['password']):
        token = jwt.encode({'user_id': user.id}, app.config['SECRET_KEY'], algorithm='HS256')
        return jsonify({'token': token}), 200
    else:
        return jsonify({'error': 'Invalid credentials'}), 401
    
@app.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    if not data or not all(key in data for key in ['email', 'username', 'password', 'confirm_password', 'full_name', 'qualification', 'date_of_birth']):
        return jsonify({'error': 'Invalid request'}), 400
    
    if User.query.filter_by(email=data['email']).first():
        return jsonify({'error': 'Email or username already exists'}), 400
    
    if User.query.filter_by(username=data['username']).first():
        return jsonify({'error': 'Email or username already exists'}), 400
    
    if data['password'] != data['confirm_password']:
        return jsonify({'error': 'Passwords do not match'}), 400
    
    try:
        dob = datetime.strptime(data['date_of_birth'], '%Y-%m-%d').date()
    except ValueError:
        return jsonify({'error': 'Invalid date format. Use YYYY-MM-DD.'}), 400

    user = User(email=data['email'], username=data['username'], full_name=data['full_name'], qualification=data['qualification'], date_of_birth=dob)
    user.set_password(data['password'])
    db.session.add(user)
    db.session.commit()
    return jsonify({'message': 'User created successfully'}), 201

def auth_required(func):
    @wraps(func)
    def inner(*args, **kwargs):
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return jsonify({'error': 'Authentication required'}), 401
        
        token = auth_header.split(' ')[1]
        try:
            payload = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
            request.user_id = payload['user_id']
            return func(*args, **kwargs)
        except jwt.ExpiredSignatureError:
            return jsonify({'error': 'Token expired'}), 401
        except jwt.InvalidTokenError:
            return jsonify({'error': 'Invalid token'}), 401
    return inner

def admin_required(func):
    @wraps(func)
    def inner(*args, **kwargs):
        if 'admin_id' in session:
            return func(*args, **kwargs)
        else:
            return jsonify({'error': 'Admin access required'}), 403
    return inner


@app.route('/quiz-data', methods=['GET'])
@auth_required
def get_quiz_data():
    quizzes = Quiz.query.all()

    quiz_list = []
    for quiz in quizzes:
        quiz_data = {
            'id': quiz.id,
            'date_of_quiz': quiz.date_of_quiz.strftime('%Y-%m-%d') if quiz.date_of_quiz else None,
            'time_duration': quiz.time_duration,
            'chapter_name': quiz.chapter.name if quiz.chapter else None,
            'chapter_description': quiz.chapter.description if quiz.chapter else None,
            'subject_name': quiz.chapter.subject.name if quiz.chapter and quiz.chapter.subject else None,
            'question_count': len(quiz.questions) if quiz.questions else 0
        }
        quiz_list.append(quiz_data)
    
    return jsonify({'quizzes': quiz_list})

@app.route('/completed-quizzes', methods=['GET'])
@auth_required
def completed_quizzes():
    user_id = request.user_id
    user = User.query.get(user_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    user_scores = Scores.query.filter_by(user_id=user_id).all()
    
    completed_quizzes = []
    
    for score in user_scores:
        quiz = score.quiz
        chapter = quiz.chapter
        subject = chapter.subject
        question_count = len(quiz.questions)
        
        total_questions = len(quiz.questions)
        # percentage_score = (score.total_score / total_questions * 100) if total_questions > 0 else 0
        percentage_score = score.total_score
        
        quiz_data = {
            'id': quiz.id,
            'chapter': chapter.name,
            'subject': subject.name,
            'duration': quiz.time_duration,
            'question_count': question_count,
            'attempt_date': score.time_stamp_of_attempt.strftime('%Y-%m-%d'),
            'total_score_percentage': round(percentage_score, 2),
            'remarks': quiz.remarks
        }
        
        completed_quizzes.append(quiz_data)
    
    # Sort by attempt date (most recent first)
    completed_quizzes.sort(key=lambda x: x['attempt_date'], reverse=True)
    
    return jsonify({
        'completed_quizzes': completed_quizzes
    }), 200

@app.route('/subject-summary', methods=['GET'])
@auth_required
def subject_summary():
    user_id = request.user_id
    user = User.query.get(user_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    scores = Scores.query.filter_by(user_id=user_id).all()
    if not scores:
        return jsonify({'error': 'No scores found for this user'}), 404
    
    subject_avg_scores = {}
    for score in scores:
        subject_name = score.quiz.chapter.subject.name
        if subject_name not in subject_avg_scores:
            subject_avg_scores[subject_name] = {
                'scores': [],
                'skipped_questions': 0,
                'correct_questions': 0,
                'incorrect_questions': 0
            }
        
        subject_avg_scores[subject_name]['scores'].append(score.total_score)

        skipped_questions = UserAnswer.query.filter_by(user_id=user_id, quiz_id=score.quiz.id, selected_answer='0').count()
        correct_questions = UserAnswer.query.filter_by(user_id=user_id, quiz_id=score.quiz.id, is_correct=True).count()
        incorrect_questions = UserAnswer.query.filter_by(user_id=user_id, quiz_id=score.quiz.id, is_correct=False).count()

        subject_avg_scores[subject_name]['skipped_questions'] += skipped_questions
        subject_avg_scores[subject_name]['correct_questions'] += correct_questions
        subject_avg_scores[subject_name]['incorrect_questions'] += incorrect_questions
    
    quiz_list = []
    for subject_name, data in subject_avg_scores.items():
        avg_score = sum(data['scores']) / len(data['scores']) if data['scores'] else 0
        quiz_data = {
            'subject_name': subject_name,
            'average_score': round(avg_score, 2),
            'skipped_questions': data['skipped_questions'],
            'correct_questions': data['correct_questions'],
            'incorrect_questions': data['incorrect_questions']
        }
        quiz_list.append(quiz_data)

    return jsonify({
        'quiz_list': quiz_list
    }), 200

