from app import app
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from sqlalchemy.dialects.sqlite import JSON  
from werkzeug.security import generate_password_hash, check_password_hash


db = SQLAlchemy(app)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    username = db.Column(db.String(128), unique=True, nullable=False)
    email = db.Column(db.String(128), unique=True, nullable=False)
    password = db.Column(db.String(128), nullable=False)
    full_name = db.Column(db.String(128), nullable=False)
    qualification = db.Column(db.String(128), nullable=False)
    date_of_birth = db.Column(db.Date, nullable=False)

    scores = db.relationship('Scores', back_populates='user')
    user_answers = db.relationship('UserAnswer', back_populates='user')

    def set_password(self, password):
        self.password = generate_password_hash(password, method='pbkdf2:sha256')
    def check_password(self, password):
        return check_password_hash(self.password, password)


class Subject(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(128), nullable=False)
    description = db.Column(db.String(256), nullable=False)

    chapters = db.relationship('Chapter', back_populates='subject')

class Chapter(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    subject_id = db.Column(db.Integer, db.ForeignKey('subject.id'), nullable=False)

    name = db.Column(db.String(128), nullable=False)
    description = db.Column(db.String(256), nullable=False)

    subject = db.relationship('Subject', back_populates='chapters')
    questions = db.relationship('Question', back_populates='chapter')
    quizzes = db.relationship('Quiz', back_populates='chapter')


class Quiz(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    chapter_id = db.Column(db.Integer, db.ForeignKey('chapter.id'), nullable=False)
    name = db.Column(db.String(128), nullable=False, unique=True)

    date_of_quiz = db.Column(db.Date, nullable=False)
    time_duration = db.Column(db.Integer, nullable=False)
    remarks = db.Column(db.String(256))

    chapter = db.relationship('Chapter', back_populates='quizzes')
    questions = db.relationship('Question', back_populates='quiz')
    scores = db.relationship('Scores', back_populates='quiz')
    user_answers = db.relationship('UserAnswer', back_populates='quiz')

class Question(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    quiz_id = db.Column(db.Integer, db.ForeignKey('quiz.id'), nullable=False)
    chapter_id = db.Column(db.Integer, db.ForeignKey('chapter.id'), nullable=False) 

    question_statement = db.Column(db.String(256), nullable=False, unique=True)
    options = db.Column(JSON, nullable=False) 
    correct_answer = db.Column(db.String(1), nullable=False)

    quiz = db.relationship('Quiz', back_populates='questions')
    chapter = db.relationship('Chapter', back_populates='questions')
    user_answers = db.relationship('UserAnswer', back_populates='question')

class UserAnswer(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    question_id = db.Column(db.Integer, db.ForeignKey('question.id'), nullable=False)
    quiz_id = db.Column(db.Integer, db.ForeignKey('quiz.id'), nullable=False)
    
    selected_answer = db.Column(db.String(1), default='0')
    is_correct = db.Column(db.Boolean)
    time_taken = db.Column(db.Integer, nullable=False)  # Time in seconds
    answered_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    
    user = db.relationship('User', back_populates='user_answers')
    question = db.relationship('Question', back_populates='user_answers')
    quiz = db.relationship('Quiz', back_populates='user_answers')

class Scores(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    quiz_id = db.Column(db.Integer, db.ForeignKey('quiz.id'), nullable=False)

    total_score = db.Column(db.Integer, nullable=False)
    time_stamp_of_attempt = db.Column(db.DateTime, nullable=False)

    user = db.relationship('User', back_populates='scores')
    quiz = db.relationship('Quiz', back_populates='scores')

class Admin(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    email = db.Column(db.String(128), unique=True, nullable=False)
    password = db.Column(db.String(128), nullable=False)

    def set_password(self, password):
        self.password = generate_password_hash(password, method='pbkdf2:sha256')
    def check_password(self, password):
        return check_password_hash(self.password, password)


with app.app_context():
    db.create_all()
    
    admin = Admin.query.first()

    if not admin:
        admin = Admin(email = 'admin@gmail.com', password=generate_password_hash('123', method='pbkdf2:sha256'))
        db.session.add(admin)
        db.session.commit()
    
    # Create sample subjects
        subjects_data = [
            {'name': 'Mathematics', 'description': 'Advanced mathematical concepts and problem solving'},
            {'name': 'Physics', 'description': 'Fundamental principles of physics and mechanics'},
            {'name': 'Chemistry', 'description': 'Chemical reactions and molecular structures'},
            {'name': 'Biology', 'description': 'Study of living organisms and their interactions'},
            {'name': 'Computer Science', 'description': 'Programming, algorithms, and data structures'}
        ]
        
        for subject_data in subjects_data:
            existing_subject = Subject.query.filter_by(name=subject_data['name']).first()
            if not existing_subject:
                subject = Subject(**subject_data)
                db.session.add(subject)
        
        db.session.commit()
        
        # Create sample chapters for each subject
        chapters_data = [
            # Mathematics chapters
            {'subject_name': 'Mathematics', 'name': 'Calculus', 'description': 'Differential and integral calculus'},
            {'subject_name': 'Mathematics', 'name': 'Algebra', 'description': 'Linear algebra and equations'},
            {'subject_name': 'Mathematics', 'name': 'Geometry', 'description': 'Plane and solid geometry'},
            
            # Physics chapters
            {'subject_name': 'Physics', 'name': 'Mechanics', 'description': 'Newtonian mechanics and motion'},
            {'subject_name': 'Physics', 'name': 'Thermodynamics', 'description': 'Heat, energy, and entropy'},
            {'subject_name': 'Physics', 'name': 'Electromagnetism', 'description': 'Electric and magnetic fields'},
            
            # Chemistry chapters
            {'subject_name': 'Chemistry', 'name': 'Organic Chemistry', 'description': 'Carbon compounds and reactions'},
            {'subject_name': 'Chemistry', 'name': 'Inorganic Chemistry', 'description': 'Non-carbon compounds'},
            {'subject_name': 'Chemistry', 'name': 'Physical Chemistry', 'description': 'Chemical thermodynamics'},
            
            # Biology chapters
            {'subject_name': 'Biology', 'name': 'Cell Biology', 'description': 'Structure and function of cells'},
            {'subject_name': 'Biology', 'name': 'Genetics', 'description': 'Heredity and genetic variation'},
            {'subject_name': 'Biology', 'name': 'Ecology', 'description': 'Organisms and their environment'},
            
            # Computer Science chapters
            {'subject_name': 'Computer Science', 'name': 'Programming Fundamentals', 'description': 'Basic programming concepts'},
            {'subject_name': 'Computer Science', 'name': 'Data Structures', 'description': 'Arrays, linked lists, and trees'},
            {'subject_name': 'Computer Science', 'name': 'Algorithms', 'description': 'Problem solving and algorithm design'}
        ]
        
        for chapter_data in chapters_data:
            subject = Subject.query.filter_by(name=chapter_data['subject_name']).first()
            if subject:
                existing_chapter = Chapter.query.filter_by(name=chapter_data['name'], subject_id=subject.id).first()
                if not existing_chapter:
                    chapter = Chapter(
                        subject_id=subject.id,
                        name=chapter_data['name'],
                        description=chapter_data['description']
                    )
                    db.session.add(chapter)
        
        db.session.commit()
        
        # Create sample quizzes
        quizzes_data = [
            {'chapter_name': 'Calculus', 'name': 'Calculus Quiz 1', 'date_of_quiz': datetime(2024, 3, 15), 'time_duration': 60, 'remarks': 'Mid-term assessment'},
            {'chapter_name': 'Algebra', 'name': 'Algebra Quiz 1', 'date_of_quiz': datetime(2024, 3, 20), 'time_duration': 45, 'remarks': 'Chapter test'},
            {'chapter_name': 'Mechanics', 'name': 'Mechanics Quiz 1', 'date_of_quiz': datetime(2024, 3, 25), 'time_duration': 90, 'remarks': 'Comprehensive test'},
            {'chapter_name': 'Organic Chemistry', 'name': 'Organic Chemistry Quiz 1', 'date_of_quiz': datetime(2024, 3, 30), 'time_duration': 75, 'remarks': 'Lab practical'},
            {'chapter_name': 'Programming Fundamentals', 'name': 'Programming Fundamentals Quiz 1', 'date_of_quiz': datetime(2024, 4, 5), 'time_duration': 120, 'remarks': 'Coding assessment'},
            {'chapter_name': 'Cell Biology', 'name': 'Cell Biology Quiz 1', 'date_of_quiz': datetime(2024, 4, 10), 'time_duration': 60, 'remarks': 'Theory test'},
            {'chapter_name': 'Data Structures', 'name': 'Data Structures Quiz 1', 'date_of_quiz': datetime(2024, 4, 15), 'time_duration': 90, 'remarks': 'Implementation test'},
            {'chapter_name': 'Genetics', 'name': 'Genetics Quiz 1', 'date_of_quiz': datetime(2024, 4, 20), 'time_duration': 60, 'remarks': 'Problem solving'},
            {'chapter_name': 'Thermodynamics', 'name': 'Thermodynamics Quiz 1', 'date_of_quiz': datetime(2024, 4, 25), 'time_duration': 75, 'remarks': 'Numerical problems'},
            {'chapter_name': 'Geometry', 'name': 'Geometry Quiz 1', 'date_of_quiz': datetime(2024, 4, 30), 'time_duration': 45, 'remarks': 'Theorems and proofs'}
        ]
        
        for quiz_data in quizzes_data:
            chapter = Chapter.query.filter_by(name=quiz_data['chapter_name']).first()
            if chapter:
                existing_quiz = Quiz.query.filter_by(
                    chapter_id=chapter.id,
                    date_of_quiz=quiz_data['date_of_quiz']
                ).first()
                if not existing_quiz:
                    quiz = Quiz(
                        chapter_id=chapter.id,
                        name=quiz_data['name'],
                        date_of_quiz=quiz_data['date_of_quiz'],
                        time_duration=quiz_data['time_duration'],
                        remarks=quiz_data['remarks']
                    )
                    db.session.add(quiz)
        
        db.session.commit()
        
        # Create sample questions for quizzes
        questions_data = [
            # Calculus questions
            {
                'quiz_chapter': 'Calculus',
                'question_statement': 'What is the derivative of x²?',
                'options': ['x', '2x', 'x²', '2x²'],
                'correct_answer': 'B'
            },
            {
                'quiz_chapter': 'Calculus',
                'question_statement': 'What is the integral of 2x?',
                'options': ['x²', 'x² + C', '2x²', '2x² + C'],
                'correct_answer': 'B'
            },
            {
                'quiz_chapter': 'Calculus',
                'question_statement': 'What is the limit of sin(x)/x as x approaches 0?',
                'options': ['0', '1', '∞', 'undefined'],
                'correct_answer': 'B'
            },
            
            # Algebra questions
            {
                'quiz_chapter': 'Algebra',
                'question_statement': 'Solve for x: 2x + 5 = 13',
                'options': ['3', '4', '5', '6'],
                'correct_answer': 'B'
            },
            {
                'quiz_chapter': 'Algebra',
                'question_statement': 'What is the slope of the line y = 3x + 2?',
                'options': ['2', '3', '5', '6'],
                'correct_answer': 'B'
            },
            
            # Mechanics questions
            {
                'quiz_chapter': 'Mechanics',
                'question_statement': 'What is Newton\'s first law about?',
                'options': ['Action and reaction', 'Inertia', 'Acceleration', 'Gravity'],
                'correct_answer': 'B'
            },
            {
                'quiz_chapter': 'Mechanics',
                'question_statement': 'What is the SI unit of force?',
                'options': ['Joule', 'Newton', 'Watt', 'Pascal'],
                'correct_answer': 'B'
            },
            
            # Programming questions
            {
                'quiz_chapter': 'Programming Fundamentals',
                'question_statement': 'What is a variable in programming?',
                'options': ['A constant value', 'A storage location', 'A function', 'A loop'],
                'correct_answer': 'B'
            },
            {
                'quiz_chapter': 'Programming Fundamentals',
                'question_statement': 'Which loop is used when you know the number of iterations?',
                'options': ['while loop', 'for loop', 'do-while loop', 'if statement'],
                'correct_answer': 'B'
            },
            
            # Chemistry questions
            {
                'quiz_chapter': 'Organic Chemistry',
                'question_statement': 'What is the functional group in alcohols?',
                'options': ['-COOH', '-OH', '-NH₂', '-CHO'],
                'correct_answer': 'B'
            },
            {
                'quiz_chapter': 'Organic Chemistry',
                'question_statement': 'What type of bond is formed between carbon atoms in alkanes?',
                'options': ['Double bond', 'Single bond', 'Triple bond', 'Ionic bond'],
                'correct_answer': 'B'
            }
        ]
        
        for question_data in questions_data:
            chapter = Chapter.query.filter_by(name=question_data['quiz_chapter']).first()
            if chapter:
                quiz = Quiz.query.filter_by(chapter_id=chapter.id).first()
                if quiz:
                    existing_question = Question.query.filter_by(
                        quiz_id=quiz.id,
                        question_statement=question_data['question_statement']
                    ).first()
                    if not existing_question:
                        question = Question(
                            quiz_id=quiz.id,
                            chapter_id=chapter.id,
                            question_statement=question_data['question_statement'],
                            options=question_data['options'],
                            correct_answer=question_data['correct_answer']
                        )
                        db.session.add(question)
        
        db.session.commit()
        
        # Create sample users (students)
        users_data = [
            {
                'username': 'john_doe',
                'email': 'john.doe@example.com',
                'password': 'password123',
                'full_name': 'John Doe',
                'qualification': 'High School',
                'date_of_birth': datetime(2005, 6, 15).date()
            }
        ]
        
        for user_data in users_data:
            existing_user = User.query.filter_by(email=user_data['email']).first()
            if not existing_user:
                user = User(
                    username=user_data['username'],
                    email=user_data['email'],
                    full_name=user_data['full_name'],
                    qualification=user_data['qualification'],
                    date_of_birth=user_data['date_of_birth']
                )
                user.set_password(user_data['password'])
                db.session.add(user)
        
        db.session.commit()
        
        # Create sample scores
        scores_data = [
            {'user_email': 'john.doe@example.com', 'quiz_chapter': 'Calculus', 'total_score': 85, 'time_stamp': datetime(2024, 3, 15, 10, 30)},
            {'user_email': 'john.doe@example.com', 'quiz_chapter': 'Algebra', 'total_score': 92, 'time_stamp': datetime(2024, 3, 20, 14, 15)}
        ]
        
        for score_data in scores_data:
            user = User.query.filter_by(email=score_data['user_email']).first()
            chapter = Chapter.query.filter_by(name=score_data['quiz_chapter']).first()
            if user and chapter:
                quiz = Quiz.query.filter_by(chapter_id=chapter.id).first()
                if quiz:
                    existing_score = Scores.query.filter_by(
                        user_id=user.id,
                        quiz_id=quiz.id
                    ).first()
                    if not existing_score:
                        score = Scores(
                            user_id=user.id,
                            quiz_id=quiz.id,
                            total_score=score_data['total_score'],
                            time_stamp_of_attempt=score_data['time_stamp']
                        )
                        db.session.add(score)
        
        db.session.commit()
        
        # Create sample UserAnswer data for John Doe
        print("Creating sample UserAnswer data for John Doe...")
        
        # Get John Doe user
        john_doe = User.query.filter_by(email='john.doe@example.com').first()
        
        if john_doe:
            # Get some questions from different quizzes
            questions = Question.query.limit(10).all()  # Get first 10 questions
            
            for i, question in enumerate(questions):
                # Create random answers for John Doe
                import random
                
                # Random answer selection (A, B, C, D)
                selected_answer = random.choice(['1', '2', '3', '4'])
                
                # Check if answer is correct
                is_correct = selected_answer == question.correct_answer
                
                # Random time taken (30-180 seconds)
                time_taken = random.randint(30, 180)
                
                # Create UserAnswer entry
                user_answer = UserAnswer(
                    user_id=john_doe.id,
                    question_id=question.id,
                    quiz_id=question.quiz_id,
                    selected_answer=selected_answer,
                    is_correct=is_correct,
                    time_taken=time_taken,
                    answered_at=datetime(2024, 3, 15, 10, 30 + i*2)  # Increment time by 2 minutes for each answer
                )
                db.session.add(user_answer)
        
        db.session.commit()
        print("Sample database entries created successfully!")
