from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, session
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User, Prediction
from utils import ASAGPredictor
import os
from datetime import datetime
import secrets

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = secrets.token_hex(32)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize extensions
db.init_app(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = "Please log in to access this page."

# Initialize ASAG predictor
predictor = ASAGPredictor('best_asag_model.pt')

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Create database tables
with app.app_context():
    db.create_all()
    print("Database initialized")

# Routes
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        
        # Validation
        if not username or not email or not password:
            flash('All fields are required!', 'error')
            return redirect(url_for('register'))
        
        if password != confirm_password:
            flash('Passwords do not match!', 'error')
            return redirect(url_for('register'))
        
        # Check if user exists
        if User.query.filter_by(username=username).first():
            flash('Username already exists!', 'error')
            return redirect(url_for('register'))
        
        if User.query.filter_by(email=email).first():
            flash('Email already registered!', 'error')
            return redirect(url_for('register'))
        
        # Create new user
        new_user = User(
            username=username,
            email=email,
            password_hash=generate_password_hash(password)
        )
        
        db.session.add(new_user)
        db.session.commit()
        
        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        remember = True if request.form.get('remember') else False
        
        user = User.query.filter_by(username=username).first()
        
        if not user or not check_password_hash(user.password_hash, password):
            flash('Invalid username or password!', 'error')
            return redirect(url_for('login'))
        
        login_user(user, remember=remember)
        flash(f'Welcome back, {user.username}!', 'success')
        return redirect(url_for('dashboard'))
    
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out successfully.', 'info')
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    # Get user's prediction statistics
    predictions = Prediction.query.filter_by(user_id=current_user.id).order_by(Prediction.created_at.desc()).limit(5).all()
    
    stats = {
        'total': Prediction.query.filter_by(user_id=current_user.id).count(),
        'avg_score': db.session.query(db.func.avg(Prediction.predicted_score)).filter_by(user_id=current_user.id).scalar() or 0,
        'highest': db.session.query(db.func.max(Prediction.predicted_score)).filter_by(user_id=current_user.id).scalar() or 0,
        'lowest': db.session.query(db.func.min(Prediction.predicted_score)).filter_by(user_id=current_user.id).scalar() or 0
    }
    
    return render_template('dashboard.html', predictions=predictions, stats=stats)

@app.route('/predict', methods=['GET', 'POST'])
@login_required
def predict():
    if request.method == 'POST':
        question = request.form.get('question')
        reference_answer = request.form.get('reference_answer')
        student_answer = request.form.get('student_answer')
        
        if not question or not reference_answer or not student_answer:
            flash('All fields are required!', 'error')
            return redirect(url_for('predict'))
        
        # Get prediction
        result = predictor.predict(question, reference_answer, student_answer)
        
        # Save to database
        prediction = Prediction(
            user_id=current_user.id,
            question=question[:200] + '...' if len(question) > 200 else question,
            reference_answer=reference_answer[:200] + '...' if len(reference_answer) > 200 else reference_answer,
            student_answer=student_answer[:200] + '...' if len(student_answer) > 200 else student_answer,
            predicted_score=result['score'],
            grade_letter=result['grade_letter'],
            grade_description=result['grade_description']
        )
        
        db.session.add(prediction)
        db.session.commit()
        
        return render_template('predict.html', result=result, 
                             question=question, reference=reference_answer, 
                             student=student_answer)
    
    return render_template('predict.html', result=None)

@app.route('/history')
@login_required
def history():
    page = request.args.get('page', 1, type=int)
    per_page = 10
    
    predictions = Prediction.query.filter_by(user_id=current_user.id)\
        .order_by(Prediction.created_at.desc())\
        .paginate(page=page, per_page=per_page, error_out=False)
    
    return render_template('history.html', predictions=predictions)

@app.route('/api/predict', methods=['POST'])
@login_required
def api_predict():
    """API endpoint for predictions"""
    data = request.get_json()
    
    if not data or not all(k in data for k in ['question', 'reference_answer', 'student_answer']):
        return jsonify({'error': 'Missing required fields'}), 400
    
    result = predictor.predict(data['question'], data['reference_answer'], data['student_answer'])
    
    # Save to database
    prediction = Prediction(
        user_id=current_user.id,
        question=data['question'][:200] + '...' if len(data['question']) > 200 else data['question'],
        reference_answer=data['reference_answer'][:200] + '...' if len(data['reference_answer']) > 200 else data['reference_answer'],
        student_answer=data['student_answer'][:200] + '...' if len(data['student_answer']) > 200 else data['student_answer'],
        predicted_score=result['score'],
        grade_letter=result['grade_letter'],
        grade_description=result['grade_description']
    )
    
    db.session.add(prediction)
    db.session.commit()
    
    return jsonify(result)

@app.route('/delete_prediction/<int:prediction_id>', methods=['POST'])
@login_required
def delete_prediction(prediction_id):
    prediction = Prediction.query.get_or_404(prediction_id)
    
    # Ensure user owns this prediction
    if prediction.user_id != current_user.id:
        flash('Unauthorized access!', 'error')
        return redirect(url_for('history'))
    
    db.session.delete(prediction)
    db.session.commit()
    
    flash('Prediction deleted successfully!', 'success')
    return redirect(url_for('history'))

@app.route('/profile')
@login_required
def profile():
    return render_template('profile.html', user=current_user)

@app.route('/update_profile', methods=['POST'])
@login_required
def update_profile():
    email = request.form.get('email')
    
    if not email:
        flash('Email is required!', 'error')
        return redirect(url_for('profile'))
    
    # Check if email is taken by another user
    existing_user = User.query.filter_by(email=email).first()
    if existing_user and existing_user.id != current_user.id:
        flash('Email already in use!', 'error')
        return redirect(url_for('profile'))
    
    current_user.email = email
    db.session.commit()
    
    flash('Profile updated successfully!', 'success')
    return redirect(url_for('profile'))

@app.errorhandler(404)
def not_found_error(error):
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    return render_template('500.html'), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)