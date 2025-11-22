import sqlite3
from flask import Flask, render_template, redirect, request, session, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, login_user, login_required, logout_user, UserMixin, current_user
import os
from werkzeug.utils import secure_filename
from utils.pdf_utils import extract_text_from_pdf
from database import store_result, get_user_history, init_db
from utils.evaluator import evaluate_answer
from utils.llama_utils import llm, generate_questions
from datetime import datetime

app = Flask(__name__)
UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.secret_key = 'cbc4272d4365d09d748a029fb5f600178660f766d607c76f'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'
db = SQLAlchemy(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"

# User model
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), unique=True)
    password = db.Column(db.String(150))

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Routes

# Welcome page route
@app.route('/welcome')
def welcome():
    return render_template('welcome.html')

# Root route to welcome
@app.route('/')
def home():
    return redirect(url_for('welcome'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = User(username=username, password=password)
        db.session.add(user)
        db.session.commit()
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = User.query.filter_by(username=request.form['username']).first()
        if user and user.password == request.form['password']:
            login_user(user)
            return redirect(url_for('dashboard'))
        return "Invalid credentials"
    return render_template('login.html')

@app.route('/dashboard')
@login_required
def dashboard():
    conn = sqlite3.connect('quiz.db')
    c = conn.cursor()

    c.execute('''
        SELECT quiz_id, COUNT(*), AVG(score)
        FROM results
        WHERE username = ?
        GROUP BY quiz_id
        ORDER BY quiz_id DESC
    ''', (current_user.username,))
    quiz_summaries = c.fetchall()

    c.execute('''
        SELECT quiz_id, question, user_answer, correct_answer, score, difficulty
        FROM results
        WHERE username = ?
        ORDER BY quiz_id DESC, id ASC
    ''', (current_user.username,))
    rows = c.fetchall()
    conn.close()

    quiz_details = {}
    total_score = 0
    total_correct = 0
    difficulty_count = {"easy": 0, "medium": 0, "hard": 0}
    weak_questions = []

    for quiz_id, question, user_answer, correct_answer, score, difficulty in rows:
        quiz_details.setdefault(quiz_id, []).append((question, user_answer, correct_answer, score, difficulty))
        total_score += score
        if user_answer == correct_answer:
            total_correct += 1
        if score < 0.5:
            weak_questions.append(question)
        if difficulty in difficulty_count:
            difficulty_count[difficulty] += 1

    total_questions = len(rows)
    avg_score = round(total_score / total_questions, 2) if total_questions else 0
    correct_percentage = round((total_correct / total_questions) * 100, 2) if total_questions else 0
    recommendations = [w.split()[-1] for w in weak_questions][:3]

    return render_template('dashboard.html',
        quiz_summaries=quiz_summaries,
        quiz_details=quiz_details,
        avg_score=avg_score,
        correct_percentage=correct_percentage,
        weak_questions=weak_questions,
        difficulty_count=difficulty_count,
        recommendations=recommendations)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

def store_result(username, user_id, quiz_id, question, user_answer, correct_answer, score, difficulty):
    conn = sqlite3.connect("quiz.db")
    c = conn.cursor()
    c.execute('''
        INSERT INTO results (username, user_id, quiz_id, question, user_answer, correct_answer, score, difficulty)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', (username, user_id, quiz_id, question, user_answer, correct_answer, score, difficulty))
    conn.commit()
    conn.close()

@app.route('/upload', methods=['GET', 'POST'])
@login_required
def upload():
    if request.method == 'POST':
        file = request.files.get('pdf')
        topic = request.form.get('topic', '').strip()
        question_type = request.form.get('question_type', 'mcq').strip()
        questions = []

        if file and file.filename.endswith('.pdf'):
            filename = secure_filename(file.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)

            text = extract_text_from_pdf(filepath)
            questions = generate_questions(text, question_type=question_type, from_topic=False)

        elif topic:
            questions = generate_questions(topic, question_type=question_type, from_topic=True)

        else:
            flash("Please upload a PDF or enter a topic.")
            return render_template('upload.html')

        session['questions'] = questions
        return redirect(url_for('quiz'))

    return render_template('upload.html')

@app.route('/quiz', methods=['GET', 'POST'])
@login_required
def quiz():
    questions_data = session.get('questions')
    if not questions_data:
        return redirect(url_for('upload'))

    if request.method == 'POST':
        user_answers = request.form
        results = []

        conn = sqlite3.connect('quiz.db')
        c = conn.cursor()

        timestamp = datetime.now().isoformat()
        c.execute("SELECT MAX(quiz_id) FROM results")
        last_quiz_id = c.fetchone()[0] or 0
        quiz_id = last_quiz_id + 1

        for i, q in enumerate(questions_data):
            qnum = i + 1
            user_ans = user_answers.get(f'q{qnum}', '').strip()
            correct_ans = q.get('correct') or q.get('answer', '')
            question_text = q['question']
            explanation = q.get('explanation', '')
            question_type = q.get('type', 'mcq')

            score, difficulty = evaluate_answer(correct_ans, user_ans)

            c.execute('''
                INSERT INTO results (
                    user_id, username, question, user_answer,
                    correct_answer, score, difficulty, quiz_id, timestamp
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                current_user.id,
                current_user.username,
                question_text,
                user_ans,
                correct_ans,
                score,
                difficulty,
                quiz_id,
                timestamp
            ))

            results.append({
                'question': question_text,
                'user_answer': user_ans,
                'correct_answer': correct_ans,
                'score': score,
                'difficulty': difficulty,
                'explanation': explanation,
                'type': question_type
            })

        conn.commit()
        conn.close()

        return render_template('result.html', results=results)

    return render_template('quiz.html', questions=questions_data)

@app.route('/result')
@login_required
def result():
    return render_template('result.html')

@app.route('/chatbot', methods=['GET', 'POST'])
@login_required
def chatbot():
    response = ''
    if request.method == 'POST':
        query = request.form['query']
        prompt = f"You are a quiz assistant. Answer clearly:\nUser: {query}\nAssistant:"
        llama_response = llm(prompt, max_tokens=200)
        response = llama_response["choices"][0]["text"].strip()
    return render_template('chatbot.html', response=response)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        init_db()
    app.run(debug=True)
