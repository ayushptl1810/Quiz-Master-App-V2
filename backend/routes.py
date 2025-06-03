from app import app
from flask import render_template, request, redirect, url_for, flash, session, jsonify
from models import db, User, Subject, Chapter, Quiz, Question, Scores, Admin
from werkzeug.security import generate_password_hash, check_password_hash
import jwt
from functools import wraps

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login', methods=['POST'])
def login():
    data = request.json()
    if not data:
        return jsonify({'error': 'Invalid request'}), 400
    
    user = User.query.filter_by(email=data['email']).first()
    if user and user.check_password(data['password']):
        token = jwt.encode({'user_id': user.id}, app.config['SECRET_KEY'], algorithm='HS256')
        return jsonify({'token': token}), 200
    else:
        return jsonify({'error': 'Invalid credentials'}), 401
    
@app.route('/register', methods=['POST'])
def register():
    data = request.json()
    if not data or not all(key in data for key in ['email', 'username', 'password', 'confirm_password', 'full_name', 'qualification', 'date_of_birth']):
        return jsonify({'error': 'Invalid request'}), 400
    
    if User.query.filter_by(email=data['email'] or data['username']).first():
        return jsonify({'error': 'Email or username already exists'}), 400
    
    if data['password'] != data['confirm_password']:
        return jsonify({'error': 'Passwords do not match'}), 400
    
    user = User(email=data['email'], username=data['username'], password=data['password'], full_name=data['full_name'], qualification=data['qualification'], date_of_birth=data['date_of_birth'])
    user.set_password(data['password'])
    db.session.add(user)
    db.session.commit()
    return jsonify({'message': 'User created successfully'}), 201

def auth_required(func):
    @wraps(func)
    def inner(*args, **kwargs):
        if 'user_id' in session:
            return func(*args, **kwargs)
        else:
            flash('Please login to continue')
            return redirect(url_for('login'))
    return inner

def admin_required(func):
    @wraps(func)
    def inner(*args, **kwargs):
        if 'admin_id' in session:
            return func(*args, **kwargs)
        else:
            flash('Admin access required')
            return redirect(url_for('login'))
    return inner