import os
import sqlite3
import random
import json
from flask import Flask, render_template, request, redirect, session, url_for, flash, send_from_directory
from groq import Groq
from dotenv import load_dotenv
from werkzeug.security import generate_password_hash, check_password_hash

# =========================================
# APP CONFIG
# =========================================

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "aceprep_secret_key_default")

# =========================================
# GROQ API
# =========================================

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
client = Groq(api_key=GROQ_API_KEY) if GROQ_API_KEY else None

# =========================================
# DATABASE HELPER
# =========================================

def get_db_connection():
    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # USERS
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT UNIQUE,
            password TEXT,
            is_admin INTEGER DEFAULT 0
        )
    """)
    
    # MCQ RESULTS
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS mcq_results(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_email TEXT,
            category TEXT,
            score INTEGER,
            total INTEGER,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # INTERVIEW RESULTS
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS interview_results(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_email TEXT,
            question TEXT,
            answer TEXT,
            feedback TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # Create default admin if not exists
    cursor.execute("SELECT * FROM users WHERE email='admin@aceprep.ai'")
    if not cursor.fetchone():
        cursor.execute("INSERT INTO users (name, email, password, is_admin) VALUES (?,?,?,?)",
                       ("Admin", "admin@aceprep.ai", generate_password_hash("admin123"), 1))
    
    conn.commit()
    conn.close()

init_db()

# =========================================
# AI MCQ GENERATOR
# =========================================

def generate_ai_mcqs(category, difficulty, qtype):
    if not client:
        return []

    prompt = f"""
Generate 5 UNIQUE MCQs for a {qtype} test.
Category: {category}
Difficulty: {difficulty}

Rules:
- Return ONLY valid JSON array of objects.
- Each object must have: "question", "options" (list of 4 strings), "answer" (one of the options).
- Generate DIFFERENT questions every time.
- To ensure variety, focus on this random aspect/subtopic seed: {random.randint(1, 10000)}
- No markdown formatting like ```json, just the raw JSON.

Format:
[
  {{
    "question": "Sample Question?",
    "options": ["A", "B", "C", "D"],
    "answer": "A"
  }}
]
"""

    try:
        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
        )
        text = completion.choices[0].message.content.strip()
        # Clean up in case AI still adds markdown
        if text.startswith("```"):
            text = text.split("```")[1]
            if text.startswith("json"):
                text = text[4:]
        questions = json.loads(text)
        return questions
    except Exception as e:
        print("MCQ AI ERROR:", e)
        return [
            {"question": "Error generating AI question. What is Python?", "options": ["Language", "Food", "Car", "City"], "answer": "Language"}
        ]

def generate_practice_topics(category):
    if not client:
        return "Review the fundamentals of " + category
    prompt = f"The user just scored poorly on an MCQ test for {category}. Give 3 specific bullet points of subtopics they should practice to improve. Keep it very short. Return ONLY the bullet points."
    try:
        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.5,
        )
        return completion.choices[0].message.content.strip()
    except Exception as e:
        print("PRACTICE TOPIC ERROR:", e)
        return "- Fundamentals of " + category + "\n- Core Concepts\n- Practical Applications"

# =========================================
# AI INTERVIEW GENERATOR
# =========================================

def generate_ai_interview_question(category, difficulty, interview_type):
    if not client:
        return "Tell me about your experience with AI."

    prompt = f"""
Generate ONE {interview_type} interview question.
Category: {category}
Difficulty: {difficulty}

Return ONLY the question text.
"""

    try:
        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
        )
        return completion.choices[0].message.content.strip()
    except Exception as e:
        print("INTERVIEW QUESTION ERROR:", e)
        return "Describe a challenging project you worked on."

def generate_ai_feedback(question, answer):
    if not client:
        return "Good attempt. Practice more."

    prompt = f"""
Analyze this interview response:
Question: {question}
Candidate Answer: {answer}

Provide feedback including:
1. Strengths
2. Areas for improvement
3. Overall Rating (Pass/Fail)

Keep it concise.
"""

    try:
        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.5,
        )
        return completion.choices[0].message.content.strip()
    except Exception as e:
        print("FEEDBACK ERROR:", e)
        return "Analysis failed. Please try again."

# =========================================
# ROUTES
# =========================================

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name")
        email = request.form.get("email")
        password = request.form.get("password")
        
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("INSERT INTO users (name, email, password) VALUES (?,?,?)",
                           (name, email, generate_password_hash(password)))
            conn.commit()
            flash("Registration successful! Please login.", "success")
            return redirect(url_for("login"))
        except sqlite3.IntegrityError:
            flash("Email already registered.", "danger")
        finally:
            conn.close()
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")
        
        conn = get_db_connection()
        user = conn.execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()
        conn.close()
        
        if user and check_password_hash(user["password"], password):
            session["user"] = user["email"]
            session["username"] = user["name"]
            session["is_admin"] = user["is_admin"]
            return redirect(url_for("dashboard"))
        else:
            flash("Invalid email or password.", "danger")
    return render_template("login.html")

@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect(url_for("login"))
    
    conn = get_db_connection()
    total_mcqs = conn.execute("SELECT COUNT(*) FROM mcq_results WHERE user_email=?", (session["user"],)).fetchone()[0]
    total_interviews = conn.execute("SELECT COUNT(*) FROM interview_results WHERE user_email=?", (session["user"],)).fetchone()[0]
    conn.close()
    
    return render_template("dashboard.html", username=session["username"], total_mcqs=total_mcqs, total_interviews=total_interviews)

@app.route("/mcq", methods=["GET", "POST"])
def mcq():
    if "user" not in session:
        return redirect(url_for("login"))

    questions = session.get("current_mcqs", [])
    score = None
    practice_topics = None
    category = request.form.get("category", "Python")
    difficulty = request.form.get("difficulty", "Easy")
    qtype = request.form.get("qtype", "Technical MCQs")

    if request.method == "POST":
        if "submit_test" in request.form:
            # Score the submitted answers using session questions
            if not questions:
                flash("Please generate questions first.", "warning")
            else:
                score = 0
                for i, q in enumerate(questions):
                    selected = request.form.get(f"q{i}")
                    if selected == q["answer"]:
                        score += 1
                
                # Save result
                conn = get_db_connection()
                conn.execute("INSERT INTO mcq_results (user_email, category, score, total) VALUES (?,?,?,?)",
                             (session["user"], session.get("mcq_category", "Unknown"), score, len(questions)))
                conn.commit()
                conn.close()
                
                # If they failed (less than or equal to 50%), generate practice topics
                if score <= len(questions) / 2:
                    practice_topics = generate_practice_topics(session.get("mcq_category", category))
        else:
            # Generate new questions and store in session (this handles both 'generate' button and auto-submit)
            questions = generate_ai_mcqs(category, difficulty, qtype)
            session["current_mcqs"] = questions
            session["mcq_category"] = category

    return render_template("mcqs.html", questions=questions, score=score, practice_topics=practice_topics, category=category, difficulty=difficulty, qtype=qtype)

@app.route("/interview", methods=["GET", "POST"])
def interview():
    if "user" not in session:
        return redirect(url_for("login"))

    question = session.get("current_interview_question")
    feedback = None
    success = False

    category = request.form.get("category", "Python")
    difficulty = request.form.get("difficulty", "Medium")
    itype = request.form.get("itype", "Technical Interview")

    if request.method == "POST":
        if "answer" in request.form and question:
            answer = request.form.get("answer")
            feedback = generate_ai_feedback(question, answer)
            
            conn = get_db_connection()
            conn.execute("INSERT INTO interview_results (user_email, question, answer, feedback) VALUES (?,?,?,?)",
                         (session["user"], question, answer, feedback))
            conn.commit()
            conn.close()
            success = True
            # Clear question so next load generates a new one
            session.pop("current_interview_question", None)
        else:
            # If POST but no answer, maybe it's a "Next" or initial settings change
            question = generate_ai_interview_question(category, difficulty, itype)
            session["current_interview_question"] = question
    
    if not question:
        question = generate_ai_interview_question(category, difficulty, itype)
        session["current_interview_question"] = question

    return render_template("interview.html", question=question, feedback=feedback, success=success)

@app.route("/performance")
def performance():
    if "user" not in session:
        return redirect(url_for("login"))
    
    conn = get_db_connection()
    avg_score = conn.execute("SELECT AVG(score * 100.0 / total) FROM mcq_results WHERE user_email=?", (session["user"],)).fetchone()[0]
    conn.close()
    
    return render_template("performance.html", mcq_score=round(avg_score) if avg_score else 0)

@app.route("/career")
def career():
    careers = ["AI Engineer", "Python Developer", "Data Scientist", "Web Developer", "Cyber Security Expert"]
    prediction = random.choice(careers)
    return render_template("career.html", prediction=prediction)

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))

@app.route('/docs/<path:filename>')
def download_doc(filename):
    return send_from_directory(os.path.join(app.root_path, 'docs'), filename)

# =========================================
# ADMIN ROUTES
# =========================================

@app.route("/admin")
def admin_redirect():
    if session.get("is_admin"):
        return redirect(url_for("admin_dashboard"))
    return redirect(url_for("admin_login"))

@app.route("/admin_login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        
        conn = get_db_connection()
        user = conn.execute("SELECT * FROM users WHERE (name=? OR email=?) AND is_admin=1", (username, username)).fetchone()
        conn.close()
        
        if user and check_password_hash(user["password"], password):
            session["user"] = user["email"]
            session["username"] = user["name"]
            session["is_admin"] = 1
            return redirect(url_for("admin_dashboard"))
        else:
            return render_template("admin_login.html", error="Invalid Admin Credentials")
    return render_template("admin_login.html")

@app.route("/admin_dashboard")
def admin_dashboard():
    if not session.get("is_admin"):
        return redirect(url_for("admin_login"))
    
    conn = get_db_connection()
    users = conn.execute("SELECT * FROM users").fetchall()
    total_users = len(users)
    total_mcqs = conn.execute("SELECT COUNT(*) FROM mcq_results").fetchone()[0]
    total_interviews = conn.execute("SELECT COUNT(*) FROM interview_results").fetchone()[0]
    conn.close()
    
    return render_template("admin_dashboard.html", users=users, total_users=total_users, total_mcqs=total_mcqs, total_interviews=total_interviews)

@app.route("/edit_user/<int:user_id>", methods=["GET", "POST"])
def edit_user(user_id):
    if not session.get("is_admin"):
        return redirect(url_for("admin_login"))
    
    conn = get_db_connection()
    if request.method == "POST":
        name = request.form.get("name")
        email = request.form.get("email")
        password = request.form.get("password")
        
        if password:
            conn.execute("UPDATE users SET name=?, email=?, password=? WHERE id=?", 
                         (name, email, generate_password_hash(password), user_id))
        else:
            conn.execute("UPDATE users SET name=?, email=? WHERE id=?", 
                         (name, email, user_id))
        conn.commit()
        conn.close()
        return redirect(url_for("admin_dashboard"))
    
    user = conn.execute("SELECT * FROM users WHERE id=?", (user_id,)).fetchone()
    conn.close()
    return render_template("edit_user.html", user=user)

@app.route("/delete_user/<int:user_id>")
def delete_user(user_id):
    if not session.get("is_admin"):
        return redirect(url_for("admin_login"))
    
    conn = get_db_connection()
    conn.execute("DELETE FROM users WHERE id=?", (user_id,))
    conn.commit()
    conn.close()
    return redirect(url_for("admin_dashboard"))

@app.route("/mcq_results")
def mcq_results_admin():
    if not session.get("is_admin"):
        return redirect(url_for("admin_login"))
    conn = get_db_connection()
    results = conn.execute("SELECT * FROM mcq_results ORDER BY timestamp DESC").fetchall()
    conn.close()
    return render_template("mcq_results.html", results=results)

@app.route("/interview_results")
def interview_results_admin():
    if not session.get("is_admin"):
        return redirect(url_for("admin_login"))
    conn = get_db_connection()
    results = conn.execute("SELECT * FROM interview_results ORDER BY timestamp DESC").fetchall()
    conn.close()
    return render_template("interview_results.html", results=results)

@app.route("/delete_mcq_result/<int:id>")
def delete_mcq_result(id):
    if not session.get("is_admin"):
        return redirect(url_for("admin_login"))
    conn = get_db_connection()
    conn.execute("DELETE FROM mcq_results WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect(url_for("mcq_results_admin"))

@app.route("/delete_interview_result/<int:id>")
def delete_interview_result(id):
    if not session.get("is_admin"):
        return redirect(url_for("admin_login"))
    conn = get_db_connection()
    conn.execute("DELETE FROM interview_results WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect(url_for("interview_results_admin"))


if __name__ == "__main__":
    app.run(debug=True)