from flask import Flask, request, jsonify
from flask_cors import CORS
import json, os, time

from config import *
from utils.file_utils import save_file
from utils.task_utils import load_tasks, save_tasks, init_tasks_for_user
from utils.quiz_utils import evaluate_quiz

app = Flask(__name__)
CORS(app)

# -------------------- UTILITY --------------------
def safe_load_json(file_path):
    if os.path.exists(file_path):
        try:
            with open(file_path, "r") as f:
                return json.load(f)
        except:
            return {}
    return {}

# -------------------- PHASE 1: FILE UPLOAD --------------------
@app.route("/upload", methods=["POST"])
def upload():
    if "file" not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    role = request.form.get("role")
    file = request.files["file"]

    if not role or file.filename == "":
        return jsonify({"error": "Invalid request"}), 400

    category = save_file(file, role, BASE_DOCS_PATH)
    return jsonify({"message": "Uploaded", "type": category})

# -------------------- VIEW PUBLIC DOCS --------------------
@app.route("/view-docs/<role>", methods=["GET"])
def view_docs(role):
    public_path = os.path.join(BASE_DOCS_PATH, role, "public")
    if not os.path.exists(public_path):
        return jsonify([])

    files = os.listdir(public_path)
    return jsonify(files)

# -------------------- REGISTER USER --------------------
@app.route("/register", methods=["POST"])
def register():
    user = request.form.get("user")
    role = request.form.get("role")
    resume = request.files.get("resume")

    if not user or not role or not resume:
        return jsonify({"error": "Invalid request"}), 400

    os.makedirs("storage/resumes", exist_ok=True)
    resume.save(f"storage/resumes/{user}_resume.pdf")

    return jsonify({"status": "Registered"})

# -------------------- PHASE 3: TASK MANAGER --------------------
@app.route("/task/done", methods=["POST"])
def task_done():
    data = request.json
    if not data:
        return jsonify({"error": "JSON body missing"}), 400

    user = data.get("user")
    task = data.get("task")
    if not user or not task:
        return jsonify({"error": "user or task missing"}), 400

    os.makedirs("storage/tasks", exist_ok=True)
    file_path = f"storage/tasks/{user}_tasks.json"

    tasks = []
    if os.path.exists(file_path):
        try:
            with open(file_path, "r") as f:
                tasks = json.load(f)
        except:
            tasks = []

    if task not in tasks:
        tasks.append(task)

    with open(file_path, "w") as f:
        json.dump(tasks, f)

    return jsonify({"status": "Task marked as done", "task": task})

# -------------------- PHASE 4: QUIZ --------------------
@app.route("/quiz/start", methods=["POST"])
def quiz_start():
    data = request.json
    if not data:
        return jsonify({"error": "JSON body missing"}), 400

    user = data.get("user")
    role = data.get("role")
    if not user or not role:
        return jsonify({"error": "user or role missing"}), 400

    quiz_file = f"storage/restricted/{role}_quiz.json"
    if not os.path.exists(quiz_file):
        return jsonify({"error": "Quiz not found"}), 404

    try:
        with open(quiz_file, "r") as f:
            quiz = json.load(f)
    except Exception as e:
        return jsonify({"error": "Invalid quiz file", "details": str(e)}), 500

    questions = quiz.get("questions", [])

    os.makedirs("storage/attempts", exist_ok=True)
    attempt = {"start_time": time.time(), "questions": questions}

    with open(f"storage/attempts/{user}_{role}.json", "w") as f:
        json.dump(attempt, f)

    return jsonify({"message": "Quiz started", "questions": questions})

@app.route("/quiz/submit", methods=["POST"])
def quiz_submit():
    data = request.json
    if not data:
        return jsonify({"error": "JSON body missing"}), 400

    user = data.get("user")
    role = data.get("role")
    answers = data.get("answers", {})

    attempt_file = f"storage/attempts/{user}_{role}.json"
    if not os.path.exists(attempt_file):
        return jsonify({"error": "Quiz not started"}), 400

    attempt = safe_load_json(attempt_file)
    questions = attempt.get("questions", [])

    score = evaluate_quiz(questions, answers)
    end_time = time.time()
    duration = end_time - attempt.get("start_time", end_time)

    # Save score and duration for dashboard
    os.makedirs("storage/quizzes", exist_ok=True)
    with open(f"storage/quizzes/{user}_{role}.json", "w") as f:
        json.dump({"score": score, "duration": duration}, f)

    return jsonify({"message": "Quiz submitted", "score": score, "time_taken": duration})

# -------------------- PHASE 5: HR DASHBOARD --------------------
@app.route("/hr/dashboard", methods=["GET"])
def dashboard():
    users = safe_load_json(USERS_FILE)
    tasks_data = safe_load_json(TASKS_FILE)
    quizzes_data = safe_load_json(QUIZ_FILE)

    dashboard = []
    for user in users:
        completed = len(tasks_data.get(user, {}).get("completed", []))
        status = "On Track" if completed >= 2 else "Needs Follow-up"
        dashboard.append({
            "user": user,
            "role": users[user].get("role", ""),
            "tasks_done": completed,
            "quiz": quizzes_data.get(user, {})
        })

    return jsonify(dashboard)

# -------------------- DEBUG ROUTES --------------------
@app.route("/debug-routes", methods=["GET"])
def debug_routes():
    return jsonify([str(r) for r in app.url_map.iter_rules()])

# -------------------- RUN APP --------------------
if __name__ == "__main__":
    app.run(debug=True)
