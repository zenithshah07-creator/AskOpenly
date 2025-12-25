import sqlite3
from flask import Flask, redirect, render_template, request, session, url_for, g, flash
from werkzeug.security import check_password_hash, generate_password_hash
from functools import wraps

app = Flask(__name__)
app.secret_key = 'supersecretkey'  # Change this for production!
DATABASE = 'database.db'

def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
        db.row_factory = sqlite3.Row
    return db

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if session.get("user_id") is None:
            return redirect("/login")
        return f(*args, **kwargs)
    return decorated_function

@app.route("/")
def index():
    db = get_db()
    # Sort by newest (id desc) or votes? Default newest as per schematic, but user said "Sort by newest or most voted". 
    # Let's do newest by default.
    sort_by = request.args.get('sort', 'newest')
    
    if sort_by == 'votes':
        questions = db.execute('SELECT * FROM questions ORDER BY votes DESC').fetchall()
    else:
        questions = db.execute('SELECT * FROM questions ORDER BY timestamp DESC').fetchall()
        
    return render_template("index.html", questions=questions, sort_by=sort_by)

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        confirmation = request.form.get("confirmation")

        if not username or not password:
            flash("Username and password are required")
            return redirect("/register")
        
        if password != confirmation:
            flash("Passwords do not match")
            return redirect("/register")

        db = get_db()
        try:
            hash = generate_password_hash(password)
            db.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, hash))
            db.commit()
            return redirect("/login")
        except sqlite3.IntegrityError:
            flash("Username already taken")
            return redirect("/register")
            
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    session.clear()
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        if not username or not password:
            flash("Must provide username and password")
            return render_template("login.html")

        db = get_db()
        user = db.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()

        if user is None or not check_password_hash(user["password"], password):
            flash("Invalid username and/or password")
            return render_template("login.html")

        session["user_id"] = user["id"]
        session["username"] = user["username"]
        return redirect("/")

    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

@app.route("/ask", methods=["POST"])
def ask():
    question_text = request.form.get("question")
    if not question_text:
        return redirect("/")
    
    user_id = session.get("user_id") # Can be allowed if None (Anonymous)
    
    db = get_db()
    db.execute("INSERT INTO questions (user_id, question_text) VALUES (?, ?)", (user_id, question_text))
    db.commit()
    return redirect("/")

@app.route("/question/<int:question_id>")
def question_detail(question_id):
    db = get_db()
    question = db.execute("SELECT * FROM questions WHERE id = ?", (question_id,)).fetchone()
    
    if not question:
        return "Question not found", 404
        
    answers = db.execute("SELECT * FROM answers WHERE question_id = ? ORDER BY votes DESC, timestamp DESC", (question_id,)).fetchall()
    
    return render_template("question.html", question=question, answers=answers)

@app.route("/answer/<int:question_id>", methods=["POST"])
def answer(question_id):
    answer_text = request.form.get("answer")
    if not answer_text:
        return redirect(url_for('question_detail', question_id=question_id))
        
    user_id = session.get("user_id")
    
    db = get_db()
    db.execute("INSERT INTO answers (question_id, user_id, answer_text) VALUES (?, ?, ?)", (question_id, user_id, answer_text))
    db.commit()
    
    return redirect(url_for('question_detail', question_id=question_id))

@app.route("/vote/<type>/<int:id>")
def vote(type, id):
    # type can be 'question' or 'answer'
    # Simple upvote for now, maybe toggle later, but spec says "Upvote / Downvote".
    # Since I need to know direction, I'll assume query param ?dir=up or ?dir=down
    # Defaulting to upvote if not specified for simplicity, or just increment.
    # The user request just said "vote/<type>/<id>". Let's assume it increments.
    # If they want downvote, maybe another route or param. I'll read query param 'action'.
    
    action = request.args.get('action', 'up')
    delta = 1 if action == 'up' else -1
    
    db = get_db()
    if type == 'question':
        db.execute("UPDATE questions SET votes = votes + ? WHERE id = ?", (delta, id))
    elif type == 'answer':
        db.execute("UPDATE answers SET votes = votes + ? WHERE id = ?", (delta, id))
    
    db.commit()
    
    return redirect(request.referrer or "/")

if __name__ == "__main__":
    app.run(debug=True, host='0.0.0.0')
