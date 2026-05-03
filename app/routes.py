import sqlite3
import json
from flask import Blueprint, request, jsonify, render_template
from app.sentiment import analyze_mood
from app.code_analyzer import analyze_code
from app.feedback import generate_feedback

bp = Blueprint("main", __name__)
DB = "database.db"

def init_db():
    con = sqlite3.connect(DB)
    con.execute("""CREATE TABLE IF NOT EXISTS reviews (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        repo TEXT,
        commit_sha TEXT,
        commit_message TEXT,
        mood TEXT,
        mood_score REAL,
        code_score REAL,
        issues TEXT,
        feedback TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )""")
    con.commit()
    con.close()

@bp.route("/review", methods=["POST"])
def review():
    data = request.json
    commit_msg = data.get("commit_message", "")
    code       = data.get("code", "")
    repo       = data.get("repo", "unknown")
    sha        = data.get("commit_sha", "")

    mood_result = analyze_mood(commit_msg)
    code_result = analyze_code(code)
    feedback    = generate_feedback(
        mood_result["mood"],
        code,
        code_result["issues"],
        code_result["score"]
    )

    con = sqlite3.connect(DB)
    con.execute("""INSERT INTO reviews
        (repo, commit_sha, commit_message, mood, mood_score, code_score, issues, feedback)
        VALUES (?,?,?,?,?,?,?,?)""",
        (repo, sha, commit_msg,
         mood_result["mood"],
         mood_result["score"],
         code_result["score"],
         json.dumps(code_result["issues"]),
         feedback))
    con.commit()
    con.close()

    return jsonify({
        "mood": mood_result,
        "code": code_result,
        "feedback": feedback
    })

@bp.route("/")
def dashboard():
    con = sqlite3.connect(DB)
    rows = con.execute(
        "SELECT * FROM reviews ORDER BY created_at DESC LIMIT 20"
    ).fetchall()
    con.close()

    reviews = []
    for r in rows:
        reviews.append({
            "id": r[0],
            "repo": r[1],
            "sha": r[2][:7] if r[2] else "",
            "message": r[3],
            "mood": r[4],
            "mood_score": r[5],
            "code_score": r[6],
            "issues": json.loads(r[7]),
            "feedback": r[8],
            "created_at": r[9]
        })

    return render_template("dashboard.html", reviews=reviews)