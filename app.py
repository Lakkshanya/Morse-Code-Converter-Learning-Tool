from flask import Flask, render_template, request, redirect, url_for, render_template_string, session, jsonify
import sqlite3
import random

app = Flask(__name__)

# Set the secret key for sessions
app.secret_key = 'your_secret_key'

# Sample Morse Questions with Huffman codes
questions = [
    {"question": "HELLO", "answer": "--. --- . . -."},
    {"question": "WORLD", "answer": ".. .- -. -- -.."},
    {"question": ".-.", "answer": "SOS"},
    {"question": ". .- -- .", "answer": "TEST"},
    {"question": "CODE", "answer": ".. .- -. --"},
    {"question": ".. .- -. --", "answer": "GAPK"},
    {"question": "PYTHON", "answer": "... ..- .- .-- -.. -."},
    {"question": ". .- --. --- .", "answer": "INDIA"},
]

# Initialize SQLite DB
def init_db():
    conn = sqlite3.connect('daa.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT NOT NULL UNIQUE,
                    email TEXT NOT NULL,
                    password TEXT NOT NULL)''')
    conn.commit()
    conn.close()

init_db()

@app.route('/')
def home():
    return render_template('index.html')  # Main page with encryption/decryption buttons

@app.route('/encrypt')
def encrypt():
    return render_template('encrypt.html')  # Encryption UI/page

@app.route('/decrypt')
def decrypt():
    return render_template('decrypt.html')  # Decryption UI/page

@app.route('/1index')
def index():
    return render_template('1index.html')  # Main page after login/signup

@app.route('/signup', methods=['POST'])
def signup():
    username = request.form['username']
    email = request.form['email']
    password = request.form['password']

    conn = sqlite3.connect('daa.db')
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE username = ?", (username,))
    existing_user = c.fetchone()
    if existing_user:
        conn.close()
        return render_template_string('''<script>alert("Already signed up. Please log in."); window.location.href = "/1index";</script>''')
    else:
        c.execute("INSERT INTO users (username, email, password) VALUES (?, ?, ?)", (username, email, password))
        conn.commit()
        conn.close()
        return render_template_string('''<script>alert("Signup successful! Please login."); window.location.href = "/1index";</script>''')

@app.route('/login', methods=['POST'])
def login():
    username = request.form['username']
    password = request.form['password']

    conn = sqlite3.connect('daa.db')
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE username = ? AND password = ?", (username, password))
    user = c.fetchone()
    conn.close()

    if user:
        session['username'] = username
        return render_template('2page.html', username=username)
    else:
        return render_template_string('''<script>alert("Invalid credentials."); window.location.href = "/1index";</script>''')

@app.route('/get_questions', methods=['GET'])
def get_questions():
    if 'username' not in session:
        return jsonify({"status": "fail", "message": "Not logged in"}), 401

    random_qns = random.sample(questions, 5)
    session['questions'] = random_qns
    session['current_index'] = 0

    print("Selected questions:", random_qns)
    
    return jsonify({"status": "success", "questions": random_qns})

@app.route('/quiz')
def quiz():
    idx = session.get('current_index', 0)

    if idx >= len(session['questions']):
        return render_template_string("<h2>Quiz Completed!</h2><a href='/logout'>Logout</a>")

    current_qn = session['questions'][idx]
    return render_template('quiz.html', question=current_qn, username=session['username'], qn_number=idx + 1)

@app.route('/submit_answer', methods=['POST'])
def submit_answer():
    user_answer = request.json.get('user_answer', '').strip().upper()
    idx = session.get('current_index', 0)
    
    # Ensure session['questions'] exists and is valid
    if 'questions' not in session:
        return jsonify({"error": "No questions in session!"}), 400
    
    # Fetch the correct question-answer pair
    question = session['questions'][idx]
    correct_answer = question['answer'].strip().upper()
    
    # Log for debugging
    print(f"User Answer: {user_answer}, Correct Answer: {correct_answer}")

    # Check if user answer matches correct answer
    is_correct = user_answer == correct_answer

    # Move to the next question
    session['current_index'] = idx + 1

    # Log current index after moving to the next question
    print(f"Next Question Index: {session['current_index']}")

    # If all questions are answered, redirect to quiz completion page
    if session['current_index'] >= len(session['questions']):
        return jsonify({
            "correct": is_correct,
            "expected": correct_answer,
            "next_url": url_for('quiz_complete')  # Redirect to quiz complete page
        })
    
    return jsonify({
        "correct": is_correct,
        "expected": correct_answer,
        "next_url": url_for('quiz'),  # Stay in the quiz page, but with the next question
    })

@app.route('/quiz_complete')
def quiz_complete():
    return render_template_string("<h2>Quiz Completed!</h2><a href='/logout'>Logout</a>")

@app.route('/tree')
def tree():
    if 'username' not in session:
        return redirect('/')
    return render_template('tree.html', username=session['username'])

@app.route('/logout')
def logout():
    session.clear()  # Clear session data
    return redirect('/1index')

@app.route('/start-test')
def start_test():
    return render_template('start_test.html')

@app.route('/about')
def about():
    return render_template('about.html')

if __name__ == '__main__':
    app.run(debug=True)
