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

    date_of_quiz = db.Column(db.Date, nullable=False)
    time_duration = db.Column(db.Integer, nullable=False)
    remarks = db.Column(db.String(256))

    chapter = db.relationship('Chapter', back_populates='quizzes')
    questions = db.relationship('Question', back_populates='quiz')
    scores = db.relationship('Scores', back_populates='quiz')

class Question(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    quiz_id = db.Column(db.Integer, db.ForeignKey('quiz.id'), nullable=False)
    chapter_id = db.Column(db.Integer, db.ForeignKey('chapter.id'), nullable=False) 

    question_statement = db.Column(db.String(256), nullable=False)
    options = db.Column(JSON, nullable=False) 
    correct_answer = db.Column(db.String(1), nullable=False)

    quiz = db.relationship('Quiz', back_populates='questions')
    chapter = db.relationship('Chapter', back_populates='questions')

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

    username = db.Column(db.String(128), unique=True, nullable=False)
    password = db.Column(db.String(128), nullable=False)

with app.app_context():
    db.create_all()
    
    admin = Admin.query.first()

    if not admin:
        admin = Admin(username = 'Admin1', password=generate_password_hash('123', method='pbkdf2:sha256'))
        db.session.add(admin)
        db.session.commit()