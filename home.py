
from flask import Flask, render_template, request, redirect, session,send_from_directory,jsonify,flash
import mysql.connector
import os

# ---------- AI MODULES ----------
from utils.pdf_extractor import extract_text_from_pdf
from utils.matcher import calculate_match
from utils.skill_extractor import hr_executive_analysis
from utils.pdf_extractor2 import extract_text_from_pdf
from utils.matcher2 import calculate_matchs
from utils.student_analy import student_resume_analysis
from utils.chatboat import interview_chatbot
app = Flask(__name__, static_folder='assets')
app.secret_key = "secret123"

# ---------- UPLOAD FOLDER ----------
UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# ---------- DATABASE ----------
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="root",
    database="resume_analyzer"
)
cursor = db.cursor(dictionary=True)

# ---------- HOME ----------
@app.route('/')
def index():
    return render_template('index.html')



@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory('uploads', filename)

# ---------- LOGIN ----------
# @app.route('/login', methods=['GET', 'POST'])
# def login():
#     if request.method == 'POST':
#        email = request.form['email']
#        password = request.form['password']

#        cursor.execute(
#           "SELECT * FROM users WHERE email=%s AND password=%s",
#           (email, password)
#       )
#        user = cursor.fetchone()

#        if user:
#           session['role'] = user['role']
#           if user['role'] == 'student':
#               return redirect('/student')
#           else:
#               return redirect('/hr')
#        else:
#           return "Invalid credentials"

#     return render_template('login.html')
@app.route('/login', methods=['GET', 'POST'])
def login():
    msg = get_msg()

    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        cursor.execute(
            "SELECT * FROM users WHERE email=%s AND password=%s",
            (email, password)
        )
        user = cursor.fetchone()

        if user:
            session['role'] = user['role']
            session['msg'] = "Login successful"
            return redirect('/student' if user['role'] == 'student' else '/hr')
        else:
            session['msg'] = "Please enter valid credentials"
            return redirect('/login')

    return render_template('login.html', msg=msg)

# ---------- SIGNUP ----------
# @app.route('/signup', methods=['GET', 'POST'])
# def signup():
#     if request.method == 'POST':
#         name = request.form['name']
#         email = request.form['email']
#         password = request.form['password']
#         role = request.form['role']

#         cursor.execute(
#           "INSERT INTO users (name, email, password, role) VALUES (%s,%s,%s,%s)",
#           (name, email, password, role)
#       )
#         db.commit()

#         session['role'] = role
#         return redirect('/student' if role == 'student' else '/hr')

#     return render_template('signup.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    msg = get_msg()

    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        role = request.form['role']

        cursor.execute("SELECT * FROM users WHERE email=%s", (email,))
        if cursor.fetchone():
            session['msg'] = "Email already registered"
            return redirect('/signup')

        cursor.execute(
            "INSERT INTO users (name, email, password, role) VALUES (%s,%s,%s,%s)",
            (name, email, password, role)
        )
        db.commit()

        session['role'] = role
        session['msg'] = "Signup successful"
        return redirect('/student' if role == 'student' else '/hr')

    return render_template('signup.html', msg=msg)

# ---------- STUDENT DASHBOARD ----------
# @app.route('/student')
# def student():
#     if 'role' in session and session['role'] == 'student':
#         return render_template(
#             'student_dashboard.html',
#             score=None,
#             analysis=None,
#             pdf_file=None
#         )
#     return redirect('/login')
@app.route('/student')
def student():
    if 'role' in session and session['role'] == 'student':
        msg = get_msg()
        return render_template(
            'student_dashboard.html',
            msg=msg,
            score=None,
            analysis=None,
            pdf_file=None
        )
    return redirect('/login')

# ---------- HR DASHBOARD ----------
# @app.route('/hr')
# def hr():
#     if 'role' in session and session['role'] == 'hr':
#         return render_template('hr_dashboard.html')
#     return redirect('/login')
@app.route('/hr')
def hr():
    if 'role' in session and session['role'] == 'hr':
        msg = get_msg()
        return render_template('hr_dashboard.html', msg=msg)
    return redirect('/login')
# ---------- HR ANALYSIS (IMPORTANT) ----------
@app.route('/analyze', methods=['POST'])
def analyze():
    if 'role' not in session or session['role'] != 'hr':
        return redirect('/login')

    jd_text = request.form["jd_text"].strip()
    resumes = request.files.getlist("resumes")

    results = []

    for resume in resumes:
        path = os.path.join(UPLOAD_FOLDER, resume.filename)
        resume.save(path)

        resume_text = extract_text_from_pdf(path)
        if len(resume_text) < 150:
            continue

        ats_score = calculate_match(resume_text, jd_text)

        if ats_score >= 50:
            status = "Selected"
        elif ats_score >= 30:
            status = "Selected (Trainable)"
        else:
            status = "Rejected"

        hr_summary = hr_executive_analysis(resume_text, jd_text, ats_score)

        results.append({
            "name": resume.filename,
            "score": ats_score,
            "status": status,
            "summary": hr_summary
        })

    results.sort(key=lambda x: x["score"], reverse=True)
    return render_template("results.html", results=results)

@app.route('/student/analyze', methods=['POST'])
def student_analyze():
    if 'role' not in session or session['role'] != 'student':
        return redirect('/login')

    resume = request.files['resume']
    jd = request.form['job_description'].strip()

    path = os.path.join(UPLOAD_FOLDER, resume.filename)
    resume.save(path)

    resume_text = extract_text_from_pdf(path)
    ats_score = calculate_matchs(resume_text, jd)
    analysis = student_resume_analysis(resume_text, jd)

    return render_template(
        "student_dashboard.html",
        score=ats_score,
        analysis=analysis,
        pdf_file=resume.filename
    )

@app.route("/chat", methods=["POST"])
def chat():
    q = request.json.get("question", "").strip()

    if not q:
        return jsonify({"answer": "Please ask a valid question."})

    answer = interview_chatbot(q)
    return jsonify({"answer": answer})
# ---------- LOGOUT ----------
@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')


def get_msg():
    return session.pop('msg', None)

if __name__ == "__main__":
    app.run(debug=True)