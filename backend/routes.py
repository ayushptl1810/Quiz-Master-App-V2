from app import app
from flask import request, session, jsonify, send_file
from models import db, User, Subject, Chapter, Quiz, Question, Scores, Admin, UserAnswer
import jwt
from functools import wraps
from datetime import datetime, timezone, timedelta
import redis
import os

TOKEN_TTL = timedelta(hours=12)
redis_client = redis.Redis.from_url(os.environ['REDIS_URL'])

@app.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    user = User.query.filter_by(email=data['email']).first()

    if user and user.check_password(data['password']):
        token = jwt.encode({'user_id': user.id, 'username': user.username, 'exp': datetime.now(timezone.utc) + TOKEN_TTL}, app.config['SECRET_KEY'], algorithm='HS256')
        return jsonify({'token': token}), 200
    else:
        return jsonify({'error': 'Invalid credentials'}), 401
    
@app.route('/admin-login', methods=['POST'])
def admin_login():
    data = request.get_json()
    admin = Admin.query.filter_by(email=data['email']).first()

    if admin and admin.check_password(data['password']):
        token = jwt.encode({'admin_id': admin.id, 'exp': datetime.now(timezone.utc) + TOKEN_TTL}, app.config['SECRET_KEY'], algorithm='HS256')
        return jsonify({'token': token}), 200
    else:
        return jsonify({'error': 'Invalid credentials'}), 401

@app.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    if not data or not all(key in data for key in ['email', 'username', 'password', 'confirm_password'
                                                   , 'full_name', 'qualification', 'date_of_birth']):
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

    user = User(email=data['email'], 
                username=data['username'], 
                full_name=data['full_name'], 
                qualification=data['qualification'], 
                date_of_birth=dob)
    
    user.set_password(data['password'])
    db.session.add(user)
    db.session.commit()
    return jsonify({'message': 'User created successfully'}), 201

@app.route('/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({'message': 'Logged out successfully'}), 200
    
def auth_required(func):
    @wraps(func)
    def inner(*args, **kwargs):
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return jsonify({'error': 'Authentication required'}), 401
        
        token = auth_header.split(' ')[1]
        try:
            payload = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
            if 'user_id' in payload:
                request.user_id = payload['user_id']
                return func(*args, **kwargs)

            elif 'admin_id' in payload:
                request.admin_id = payload['admin_id']
                request.user_id = None
                return func(*args, **kwargs)
            else:
                return jsonify({'error': 'Invalid token format'}), 401

        except jwt.ExpiredSignatureError:
            return jsonify({'error': 'Token expired'}), 401
        except jwt.InvalidTokenError:
            return jsonify({'error': 'Invalid token'}), 401
    return inner

def admin_required(func):
    @wraps(func)
    def inner(*args, **kwargs):
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return jsonify({'error': 'Authentication required'}), 401
        
        token = auth_header.split(' ')[1]
        try:
            payload = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
            if 'admin_id' not in payload:
                return jsonify({'error': 'Admin access required'}), 403
            request.admin_id = payload['admin_id']
            
            return func(*args, **kwargs)
        except jwt.ExpiredSignatureError:
            return jsonify({'error': 'Token expired'}), 401
        except jwt.InvalidTokenError:
            return jsonify({'error': 'Invalid token'}), 401
    return inner


@app.route('/quiz-data', methods=['GET'])
@auth_required
def get_quiz_data():
    user_id = request.user_id
    user = User.query.get(user_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    attempted_quiz_ids = set(score.quiz_id for score in Scores.query.filter_by(user_id=user_id).all())
    quizzes = Quiz.query.filter(~Quiz.id.in_(attempted_quiz_ids)).all()
    
    quiz_list = []
    for quiz in quizzes:
        quiz_data = {
            'id': quiz.id,
            'date_of_quiz': quiz.date_of_quiz.strftime('%Y-%m-%d'),
            'time_duration': quiz.time_duration,
            'chapter_name': quiz.chapter.name,
            'chapter_description': quiz.chapter.description,
            'subject_name': quiz.chapter.subject.name,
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
        
        percentage_score = score.total_score
        
        quiz_data = {
            'id': quiz.id,
            'chapter': chapter.name,
            'subject': subject.name,
            'duration': quiz.time_duration,
            'question_count': question_count,
            'attempt_date': score.time_stamp_of_attempt.strftime('%Y-%m-%d'),
            'total_score_percentage': percentage_score,
            'remarks': quiz.remarks
        }
        
        completed_quizzes.append(quiz_data)
    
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

        skipped_questions = UserAnswer.query.filter_by(user_id=user_id, 
                                                       quiz_id=score.quiz.id, 
                                                       selected_answer='0').count()
        
        correct_questions = UserAnswer.query.filter_by(user_id=user_id, 
                                                       quiz_id=score.quiz.id, 
                                                       is_correct=True).count()
        
        incorrect_questions = UserAnswer.query.filter_by(user_id=user_id, 
                                                         quiz_id=score.quiz.id,
                                                         is_correct=False).count()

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

@app.route('/quiz/<int:quiz_id>', methods=['GET'])
@auth_required
def get_quiz(quiz_id):
    quiz = Quiz.query.get(quiz_id)
    if not quiz:
        return jsonify({'error': 'Quiz not found'}), 404
    
    questions = Question.query.filter_by(quiz_id=quiz_id).all()
    if not questions:
        return jsonify({'error': 'No questions found for this quiz'}), 404
    
    question_list = []
    for question in questions:
        question_data = {
            'id': question.id,
            'time_duration': quiz.time_duration,
            'question_statement': question.question_statement,
            'options': question.options
        }
        question_list.append(question_data)
    
    return jsonify({
        'question_list': question_list
    }), 200

@app.route('/quiz-submit', methods=['POST'])
@auth_required
def quiz_submit():
    data = request.get_json()

    user_id = request.user_id
    if user_id is None:
        return jsonify({'error': 'Students only'}), 403
    quiz_id = data['quiz_id']
    answers = data['answers']

    def letter_to_number(letter):
        return {"A": 1, "B": 2, "C": 3, "D": 4}.get(letter, 0)

    for answer in answers:
        user_answer = UserAnswer.query.filter_by(user_id=user_id, 
                                                 quiz_id=quiz_id, 
                                                 question_id=answer['question_id']).first()
        
        if not user_answer:
            user_answer = UserAnswer(user_id=user_id, 
                                     quiz_id=quiz_id, 
                                     question_id=answer['question_id'], 
                                     selected_answer=answer['selected_answer'], 
                                     time_taken=answer['time_taken'])
            
            question = Question.query.get(answer['question_id'])
            
            if question:
                correct_number = letter_to_number(question.correct_answer)
                if answer['selected_answer'] == 0:
                    user_answer.is_correct = None
                else:
                    user_answer.is_correct = answer['selected_answer'] == correct_number

            user_answer.answered_at = datetime.now(timezone.utc)
            db.session.add(user_answer)
            db.session.commit()
        else:
            user_answer.selected_answer = answer['selected_answer']
            user_answer.time_taken = answer['time_taken']
            user_answer.answered_at = datetime.now(timezone.utc)
            question = Question.query.get(answer['question_id'])

            if question:
                correct_number = letter_to_number(question.correct_answer)
                if answer['selected_answer'] == 0:
                    user_answer.is_correct = None
                else:
                    user_answer.is_correct = answer['selected_answer'] == correct_number
            db.session.commit()

    score = Scores.query.filter_by(user_id=user_id, quiz_id=quiz_id).first()
    if not score:
        score = Scores(
            user_id=user_id,
            quiz_id=quiz_id,
            total_score=0, 
            time_stamp_of_attempt=datetime.now(timezone.utc)
        )
        db.session.add(score)
        db.session.commit()
    
    total_score = 0
    for answer in answers:
        question = Question.query.get(answer['question_id'])
        if not question:
            return jsonify({'error': 'No question found for this answer'}), 404
        
        if answer['selected_answer'] == letter_to_number(question.correct_answer):
            total_score += 1
    
    score.total_score = int(round((total_score / len(answers)) * 100))
    db.session.commit()

    return jsonify({'message': 'Quiz submitted successfully'}), 200

@app.route('/quiz-summary/<int:quiz_id>', methods=['GET'])
@auth_required
def quiz_summary(quiz_id):
    user_id = request.user_id
    user = User.query.get(user_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404

    questions = Question.query.filter_by(quiz_id=quiz_id).all()
    if not questions:
        return jsonify({'error': 'No questions found for this quiz'}), 404

    score = Scores.query.filter_by(user_id=user_id, quiz_id=quiz_id).first()
    if not score:
        return jsonify({'error': 'No score found for this quiz'}), 404
    
    quiz_summary_data = []
    for question in questions:
        user_answer = UserAnswer.query.filter_by(
            user_id=user_id, 
            question_id=question.id).order_by(UserAnswer.answered_at.desc()).first()

        if not user_answer:
            return jsonify({'error': 'No user answer found for this question'}), 404
        
        if user_answer.selected_answer == 0:
            is_correct = None
        else:
            is_correct = user_answer.is_correct

        quiz_summary_data.append({
            'question_statement': question.question_statement,
            'options': question.options,
            'correct_answer': question.correct_answer,
            'user_answer': user_answer.selected_answer,
            'is_correct': is_correct,
            'time_taken': user_answer.time_taken,
            'total_score': score.total_score
        })
    
    return jsonify({
        'quiz_summary_data': quiz_summary_data
    }), 200

@app.route('/fetch-details', methods=['GET'])
@admin_required
def fetch_details():
    subjects = Subject.query.all()
    result = []
    for subject in subjects:
        chapters = Chapter.query.filter_by(subject_id=subject.id).all()

        chapters_list = []
        for chapter in chapters:
            quiz_count = Quiz.query.filter_by(chapter_id=chapter.id).count()
            chapters_list.append({
                'chapter_name': chapter.name,
                'chapter_description': chapter.description,
                'number_of_quiz': quiz_count
            })

        result.append({
            'subject_name': subject.name,
            'subject_description': subject.description,
            'number_of_chapters': len(chapters),
            'chapters': chapters_list
        })
    return jsonify(result), 200

@app.route('/delete-chapter/<string:chapter_name>', methods=['DELETE'])
@admin_required
def delete_chapter(chapter_name):
    chapter = Chapter.query.filter_by(name=chapter_name).first()
    if not chapter:
        return jsonify({'error': 'Chapter not found'}), 404

    quizzes = Quiz.query.filter_by(chapter_id=chapter.id).all()
    for quiz in quizzes:
        questions = Question.query.filter_by(quiz_id=quiz.id).all()
        for question in questions:
            UserAnswer.query.filter_by(question_id=question.id).delete()
            db.session.delete(question)

        Scores.query.filter_by(quiz_id=quiz.id).delete()
        db.session.delete(quiz)

    db.session.delete(chapter)
    db.session.commit()
    return jsonify({'message': 'Chapter and all related data deleted successfully'}), 200

@app.route('/edit-chapter/<string:chapter_name>', methods=['PUT'])
@admin_required
def edit_chapter(chapter_name):
    data = request.get_json()
    chapter = Chapter.query.filter_by(name=chapter_name).first()
    if not chapter:
        return jsonify({'error': 'Chapter not found'}), 404
    
    chapter.name = data['chapter_name']
    chapter.description = data['chapter_description']
    db.session.commit()

    return jsonify({'message': 'Chapter updated successfully'}), 200

@app.route('/add-chapter', methods=['POST'])
@admin_required
def add_chapter():
    data = request.get_json()

    subject = Subject.query.filter_by(name=data['subject_name']).first()
    if not subject:
        return jsonify({'error': 'Subject not found'}), 404

    chapter = Chapter(name=data['chapter_name'], 
                      description=data['chapter_description'], 
                      subject_id=subject.id)
    
    db.session.add(chapter)
    db.session.commit()
    return jsonify({'message': 'Chapter added successfully'}), 200

@app.route('/admin-chart', methods=['GET'])
@admin_required
def admin_chart():
    subjects = Subject.query.all()

    data = []
    for subject in subjects:
        chapters = Chapter.query.filter_by(subject_id=subject.id).all()
        total_score = 0
        total_time_taken = 0
        score_count = 0
        time_count = 0

        for chapter in chapters:
            quizzes = Quiz.query.filter_by(chapter_id=chapter.id).all()
            for quiz in quizzes:
                scores = Scores.query.filter_by(quiz_id=quiz.id).all()
                for score in scores:    
                    total_score += score.total_score
                    score_count += 1
                user_answers = UserAnswer.query.filter_by(quiz_id=quiz.id).all()
                for user_answer in user_answers:
                    total_time_taken += user_answer.time_taken
                    time_count += 1

        data.append({   
            'subject_name': subject.name,
            'avg_score': total_score / score_count if score_count else 0,
            'avg_time_taken': total_time_taken / time_count if time_count else 0,
            'quiz_attempts': score_count 
            })
        
    return jsonify({'subject_data': data}), 200

@app.route('/quiz-management/<string:chapter_name>', methods=['GET'])
@admin_required
def quiz_management(chapter_name):
    chapter = Chapter.query.filter_by(name=chapter_name).first()
    if not chapter:
        return jsonify({'error': 'Chapter not found'}), 404
    
    quizzes = Quiz.query.filter_by(chapter_id=chapter.id).all()
    quiz_list = []
    for quiz in quizzes:
        quiz_list.append({
            'quiz_id': quiz.id,
            'quiz_name': quiz.name,
            'total_questions': len(quiz.questions), 
            'subject_name': chapter.subject.name,
            'date_of_quiz': quiz.date_of_quiz.strftime('%Y-%m-%d'),
            'time_duration': quiz.time_duration,
            'remarks': quiz.remarks
        })
    return jsonify({'quiz_list': quiz_list}), 200

@app.route('/delete-quiz/<string:quiz_name>', methods=['DELETE'])
@admin_required
def delete_quiz(quiz_name):
    quiz = Quiz.query.filter_by(name=quiz_name).first()
    if not quiz:
        return jsonify({'error': 'Quiz not found'}), 404
    
    questions = Question.query.filter_by(quiz_id=quiz.id).all()
    for question in questions:
        UserAnswer.query.filter_by(question_id=question.id).delete()
        db.session.delete(question)
    
    scores = Scores.query.filter_by(quiz_id=quiz.id).all()
    for score in scores:
        UserAnswer.query.filter_by(quiz_id=quiz.id).delete()
        db.session.delete(score)

    user_answers = UserAnswer.query.filter_by(quiz_id=quiz.id).all()
    for user_answer in user_answers:
        db.session.delete(user_answer)
    
    db.session.delete(quiz)
    db.session.commit()
    return jsonify({'message': 'Quiz deleted successfully'}), 200

@app.route('/edit-quiz/<string:quiz_name>', methods=['PUT'])
@admin_required
def edit_quiz(quiz_name):
    data = request.get_json()
    quiz = Quiz.query.filter_by(name=quiz_name).first()
    if not quiz:
        return jsonify({'error': 'Quiz not found'}), 404
    
    quiz.name = data['quiz_name']
    quiz.date_of_quiz = datetime.strptime(data['date_of_quiz'], '%Y-%m-%d').date()
    quiz.time_duration = data['time_duration']
    quiz.remarks = data['remarks']
    db.session.commit()
    return jsonify({'message': 'Quiz updated successfully'}), 200

@app.route('/add-quiz', methods=['POST'])
@admin_required
def add_quiz():
    from tasks import send_quiz_reminder_email

    data = request.get_json()
    chapter = Chapter.query.filter_by(name=data['chapter_name']).first()
    if not chapter:
        return jsonify({'error': 'Chapter not found'}), 404
    
    quiz = Quiz(name=data['quiz_name'], 
                date_of_quiz=datetime.strptime(data['date_of_quiz'], '%Y-%m-%d').date(), 
                time_duration=data['time_duration'], 
                remarks=data['remarks'], 
                chapter_id=chapter.id)
    
    db.session.add(quiz)
    db.session.commit()

    users = User.query.all()
    try:
        for user in users:
            send_quiz_reminder_email.delay(user.email, 
                                           'Quiz Reminder', 
                                           f'You have a new quiz on {chapter.name}')
    except Exception:
        app.logger.exception('Could not queue quiz reminder emails')
    return jsonify({'message': 'Quiz added successfully'}), 200

@app.route('/fetch_questions/<string:quiz_name>', methods=['GET'])
@admin_required
def fetch_questions(quiz_name):
    quiz = Quiz.query.filter_by(name=quiz_name).first()
    if not quiz:
        return jsonify({'error': 'Quiz not found'}), 404
    
    questions = Question.query.filter_by(quiz_id=quiz.id).all()

    options = {'A': 1, 'B': 2, 'C': 3, 'D': 4}
    results = []
    for question in questions:

        options_list = question.options
        correct_option = options_list[options[question.correct_answer] - 1]
        
        results.append({
            'question_id': question.id,
            'question_statement': question.question_statement,
            'option_a': options_list[0],
            'option_b': options_list[1],
            'option_c': options_list[2],
            'option_d': options_list[3],
            'correct_answer': correct_option
        })
    return jsonify({'questions': results}), 200

@app.route('/update-question/<question_id>', methods=['PUT'])
@admin_required
def update_question(question_id):
    data = request.get_json()
    question = Question.query.get(question_id)
    if not question:
        return jsonify({'error': 'Question not found'}), 404
    
    question.question_statement = data['question_statement']
    question.options = data['options']
    question.correct_answer = data['correct_answer']
    db.session.commit()
    return jsonify({'message': 'Question updated successfully'}), 200

@app.route('/delete-question/<question_id>', methods=['DELETE'])
@admin_required
def delete_question(question_id):
    question = Question.query.get(question_id)
    if not question:
        return jsonify({'error': 'Question not found'}), 404
    
    user_answers = UserAnswer.query.filter_by(question_id=question_id).all()
    for user_answer in user_answers:
        db.session.delete(user_answer)

    quiz = Quiz.query.filter_by(id=question.quiz_id).first()
    if not quiz:
        return jsonify({'error': 'Quiz not found'}), 404
    
    scores = Scores.query.filter_by(quiz_id=quiz.id).all()
    for score in scores:
        new_total_score = (score.total_score * (len(quiz.questions) - 1)) / len(quiz.questions)
        score.total_score = new_total_score
        db.session.commit()
        
    
    db.session.delete(question)
    db.session.commit()
    return jsonify({'message': 'Question deleted successfully'}), 200

@app.route('/add-question', methods=['POST'])
@admin_required
def add_question():
    data = request.get_json()
    quiz = Quiz.query.filter_by(name=data['quiz_name']).first()
    if not quiz:
        return jsonify({'error': 'Quiz not found'}), 404
    
    question = Question(question_statement=data['question_statement'],
                        options=data['options'],
                        correct_answer=data['correct_answer'],
                        quiz_id=quiz.id,
                        chapter_id=quiz.chapter_id)
    db.session.add(question)
    db.session.commit()
    return jsonify({'message': 'Question added successfully'}), 200

@app.route('/fetch-students', methods=['GET'])
@admin_required
def fetch_students():
    students = User.query.all()
    student_list = []

    for student in students:
        scores = Scores.query.filter_by(user_id=student.id).all()

        student_list.append({
            'student_id': student.id,
            'student_name': student.full_name,
            'student_email': student.email,
            'student_qualification': student.qualification,
            'quizzes_taken': len(scores) if scores else 0
        })
    return jsonify({'student_list': student_list}), 200

@app.route('/delete-student/<student_id>', methods=['DELETE'])
@admin_required
def delete_student(student_id):
    student = User.query.get(student_id)
    if not student:
        return jsonify({'error': 'Student not found'}), 404
    
    Scores.query.filter_by(user_id=student_id).delete()
    UserAnswer.query.filter_by(user_id=student_id).delete()

    db.session.delete(student)
    db.session.commit()
    return jsonify({'message': 'Student deleted successfully'}), 200

@app.route('/add-subject', methods=['POST'])
@admin_required
def add_subject():
    data = request.get_json()
    subject = Subject(name=data['subject_name'], description=data['subject_description'])
    db.session.add(subject)
    db.session.commit()
    return jsonify({'message': 'Subject added successfully'}), 200

@app.route('/edit-subject/<string:subject_name>', methods=['PUT'])
@admin_required
def edit_subject(subject_name):
    data = request.get_json()
    subject = Subject.query.filter_by(name=subject_name).first()
    if not subject:
        return jsonify({'error': 'Subject not found'}), 404
    
    subject.name = data['subject_name']
    subject.description = data['subject_description']
    
    db.session.commit()
    return jsonify({'message': 'Subject updated successfully'}), 200

@app.route('/delete-subject/<string:subject_name>', methods=['DELETE'])
@admin_required
def delete_subject(subject_name):
    subject = Subject.query.filter_by(name=subject_name).first()
    if not subject:
        return jsonify({'error': 'Subject not found'}), 404
    
    chapters = Chapter.query.filter_by(subject_id=subject.id).all()
    
    for chapter in chapters:
        quizzes = Quiz.query.filter_by(chapter_id=chapter.id).all()

        for quiz in quizzes:
            questions = Question.query.filter_by(quiz_id=quiz.id).all()
            
            for question in questions:
                UserAnswer.query.filter_by(question_id=question.id).delete()
                db.session.delete(question)

            Scores.query.filter_by(quiz_id=quiz.id).delete()
            UserAnswer.query.filter_by(quiz_id=quiz.id).delete()
            db.session.delete(quiz)
        
        db.session.delete(chapter)
    db.session.delete(subject)
    db.session.commit()
    
    return jsonify({'message': 'Subject deleted successfully'}), 200
 
@app.route('/generate-admin-report', methods=['GET'])
@admin_required
def generate_admin_report():
    from tasks import generate_csv_report

    start_date = datetime.now() - timedelta(days=7)
    task = generate_csv_report.delay(role='admin', user_id=request.admin_id, start_date=start_date)
    return jsonify({
        'message': 'Admin report generation started',
        'task_id': task.id
    }), 202

@app.route('/generate-user-report', methods=['GET'])
@auth_required
def generate_user_report():
    from tasks import generate_csv_report

    start_date = datetime.now() - timedelta(days=7)
    task = generate_csv_report.delay(role='user', user_id=request.user_id, start_date=start_date)
    return jsonify({
        'message': 'User report generation started',
        'task_id': task.id
    }), 202

@app.route('/download-report/<filename>', methods=['GET'])
@auth_required
def download_report(filename):    
    if request.user_id is None:
        allowed = filename == 'admin_report.csv'
    else:
        user = User.query.get(request.user_id)
        allowed = bool(user) and filename == f'user_report_{user.username}.csv'
    if not allowed:
        return jsonify({'error': 'Forbidden'}), 403

    filepath = redis_client.get(f'report_file:{filename}')
    if not filepath:
        return jsonify({'error': 'Report not found or expired'}), 404
    
    filepath = filepath.decode('utf-8')
    if not os.path.exists(filepath):
        return jsonify({'error': 'Report file not found'}), 404
    
    return send_file(
        filepath,
        as_attachment=True,
        download_name=filename,
        mimetype='text/csv'
    )

