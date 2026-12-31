from flask import Flask, render_template, request, redirect, url_for, session
import mysql.connector
import os
import json
import urllib.request
import urllib.error
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
# Set FLASK_SECRET_KEY in your environment before deploying this app.
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "ai-studymate-dev-key-change-before-deployment")

def get_db_connection():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT", "3308")),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )

# =========================
# LOGIN PAGE
# =========================

# =========================
# ROUTES
# =========================

@app.route("/")
def home():
    return render_template("home.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    message = request.args.get("message", "")
    error = ""

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not email or not password:
            error = "Please enter both email and password."
        else:
            connection = None
            cursor = None
            try:
                connection = get_db_connection()
                cursor = connection.cursor(dictionary=True)
                cursor.execute(
                    "SELECT id, name, email, password_hash FROM students WHERE email = %s",
                    (email,)
                )
                student = cursor.fetchone()

                if student and check_password_hash(student["password_hash"], password):
                    session.clear()
                    session["student_id"] = student["id"]
                    session["student_name"] = student["name"]
                    session["student_email"] = student["email"]
                    return redirect(url_for("dashboard"))
                else:
                    error = "Invalid email or password."
            except mysql.connector.Error:
                error = "Could not connect to the database. Check MySQL and try again."
            finally:
                if cursor is not None:
                    cursor.close()
                if connection is not None and connection.is_connected():
                    connection.close()

    return render_template("login.html", message=message, error=error)





# =========================
# STUDENT DASHBOARD
# =========================

@app.route("/dashboard")
def dashboard():
    if "student_id" not in session:
        return redirect(url_for("login", message="Please sign in to access your dashboard."))
    subject_count = 0
    total_tasks = 0
    completed_count = 0
    study_session_count = 0
    connection = None
    cursor = None
    try:
        connection = get_db_connection()
        cursor = connection.cursor()
        ensure_subjects_table(cursor)
        ensure_tasks_table(cursor)
        ensure_study_plans_table(cursor)
        connection.commit()
        student_id = session["student_id"]
        cursor.execute("SELECT COUNT(*) FROM subjects WHERE student_id = %s", (student_id,))
        subject_count = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*), COALESCE(SUM(is_completed), 0) FROM study_tasks WHERE student_id = %s", (student_id,))
        total_tasks, completed_count = cursor.fetchone()
        cursor.execute("SELECT COUNT(*) FROM study_plans WHERE student_id = %s", (student_id,))
        study_session_count = cursor.fetchone()[0]
    except mysql.connector.Error:
        # Keep the dashboard accessible; counts fall back to zero if the database is unavailable.
        pass
    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None and connection.is_connected():
            connection.close()

    progress_percent = round((completed_count / total_tasks) * 100) if total_tasks else 0
    return render_template(
        "dashboard.html",
        student_name=session.get("student_name", "Student"),
        student_email=session.get("student_email", ""),
        subject_count=subject_count,
        total_tasks=total_tasks,
        completed_count=completed_count,
        study_session_count=study_session_count,
        progress_percent=progress_percent
    )


def ensure_subjects_table(cursor):
    cursor.execute("CREATE TABLE IF NOT EXISTS subjects (id INT AUTO_INCREMENT PRIMARY KEY, student_id INT NOT NULL, subject_name VARCHAR(100) NOT NULL, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP, INDEX idx_subjects_student_id (student_id))")


@app.route("/subjects", methods=["GET", "POST"])
def subjects():
    if "student_id" not in session:
        return redirect(url_for("login", message="Please sign in to manage your subjects."))
    message = request.args.get("message", "")
    error = ""
    connection = None
    cursor = None
    subject_list = []
    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        ensure_subjects_table(cursor)
        if request.method == "POST":
            subject_name = request.form.get("subject_name", "").strip()
            if not subject_name:
                error = "Please enter a subject name."
            elif len(subject_name) > 100:
                error = "Subject names must be 100 characters or fewer."
            else:
                cursor.execute("SELECT id FROM subjects WHERE student_id = %s AND LOWER(subject_name) = LOWER(%s)", (session["student_id"], subject_name))
                if cursor.fetchone():
                    error = "That subject is already in your list."
                else:
                    cursor.execute("INSERT INTO subjects (student_id, subject_name) VALUES (%s, %s)", (session["student_id"], subject_name))
                    connection.commit()
                    return redirect(url_for("subjects", message="Subject added successfully."))
        cursor.execute("SELECT id, subject_name FROM subjects WHERE student_id = %s ORDER BY subject_name ASC", (session["student_id"],))
        subject_list = cursor.fetchall()
    except mysql.connector.Error:
        error = "Could not access the subjects database. Check that MySQL is running and the ai_studymate database is available."
    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None and connection.is_connected():
            connection.close()
    return render_template("subjects.html", subjects=subject_list, message=message, error=error, editing=None)


@app.route("/subjects/<int:subject_id>/edit", methods=["GET", "POST"])
def edit_subject(subject_id):
    if "student_id" not in session:
        return redirect(url_for("login", message="Please sign in to manage your subjects."))
    connection = None
    cursor = None
    error = ""
    editing = None
    subject_list = []
    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        ensure_subjects_table(cursor)
        cursor.execute("SELECT id, subject_name FROM subjects WHERE id = %s AND student_id = %s", (subject_id, session["student_id"]))
        editing = cursor.fetchone()
        if not editing:
            return redirect(url_for("subjects", message="Subject not found."))
        if request.method == "POST":
            subject_name = request.form.get("subject_name", "").strip()
            if not subject_name:
                error = "Please enter a subject name."
            elif len(subject_name) > 100:
                error = "Subject names must be 100 characters or fewer."
            else:
                cursor.execute("SELECT id FROM subjects WHERE student_id = %s AND LOWER(subject_name) = LOWER(%s) AND id <> %s", (session["student_id"], subject_name, subject_id))
                if cursor.fetchone():
                    error = "Another subject with that name already exists."
                else:
                    cursor.execute("UPDATE subjects SET subject_name = %s WHERE id = %s AND student_id = %s", (subject_name, subject_id, session["student_id"]))
                    connection.commit()
                    return redirect(url_for("subjects", message="Subject updated successfully."))
        cursor.execute("SELECT id, subject_name FROM subjects WHERE student_id = %s ORDER BY subject_name ASC", (session["student_id"],))
        subject_list = cursor.fetchall()
    except mysql.connector.Error:
        error = "Could not update the subject. Check your MySQL connection."
    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None and connection.is_connected():
            connection.close()
    return render_template("subjects.html", subjects=subject_list, message="", error=error, editing=editing)


@app.route("/subjects/<int:subject_id>/delete", methods=["POST"])
def delete_subject(subject_id):
    if "student_id" not in session:
        return redirect(url_for("login", message="Please sign in to manage your subjects."))
    connection = None
    cursor = None
    try:
        connection = get_db_connection()
        cursor = connection.cursor()
        ensure_subjects_table(cursor)
        cursor.execute("DELETE FROM subjects WHERE id = %s AND student_id = %s", (subject_id, session["student_id"]))
        connection.commit()
        message = "Subject deleted successfully." if cursor.rowcount else "Subject not found."
    except mysql.connector.Error:
        message = "Could not delete the subject. Check your MySQL connection."
    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None and connection.is_connected():
            connection.close()
    return redirect(url_for("subjects", message=message))



# =========================
# STUDY PLANNER
# =========================

def ensure_study_plans_table(cursor):
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS study_plans (
            id INT AUTO_INCREMENT PRIMARY KEY,
            student_id INT NOT NULL,
            subject_id INT NOT NULL,
            study_date DATE NOT NULL,
            start_time TIME NOT NULL,
            duration_minutes INT NOT NULL,
            priority VARCHAR(10) NOT NULL DEFAULT 'Medium',
            notes VARCHAR(500) NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            INDEX idx_study_plans_student_id (student_id),
            INDEX idx_study_plans_subject_id (subject_id)
        )
    """)


def load_student_subjects(cursor, student_id):
    cursor.execute(
        "SELECT id, subject_name FROM subjects WHERE student_id = %s ORDER BY subject_name ASC",
        (student_id,)
    )
    return cursor.fetchall()


def valid_study_plan_form(form, cursor, student_id):
    subject_id_raw = form.get("subject_id", "").strip()
    study_date = form.get("study_date", "").strip()
    start_time = form.get("start_time", "").strip()
    duration_raw = form.get("duration_minutes", "").strip()
    priority = form.get("priority", "Medium").strip()
    notes = form.get("notes", "").strip()

    if not subject_id_raw.isdigit():
        return None, "Please choose a valid subject."
    subject_id = int(subject_id_raw)
    cursor.execute(
        "SELECT id FROM subjects WHERE id = %s AND student_id = %s",
        (subject_id, student_id)
    )
    if cursor.fetchone() is None:
        return None, "Please choose one of your own subjects."

    from datetime import date, time
    try:
        parsed_date = date.fromisoformat(study_date)
        parsed_time = time.fromisoformat(start_time)
    except ValueError:
        return None, "Please enter a valid study date and start time."

    try:
        duration = int(duration_raw)
    except (TypeError, ValueError):
        return None, "Duration must be a number between 5 and 720 minutes."
    if duration < 5 or duration > 720 or duration % 5 != 0:
        return None, "Duration must be 5–720 minutes in 5-minute increments."
    if priority not in ("High", "Medium", "Low"):
        return None, "Please choose a valid priority."
    if len(notes) > 500:
        return None, "Notes must be 500 characters or fewer."

    return {
        "subject_id": subject_id,
        "study_date": parsed_date.isoformat(),
        "start_time": parsed_time.strftime("%H:%M:%S"),
        "duration_minutes": duration,
        "priority": priority,
        "notes": notes or None,
    }, None


@app.route("/study-planner", methods=["GET", "POST"])
def study_planner():
    if "student_id" not in session:
        return redirect(url_for("login", message="Please sign in to use the study planner."))

    from datetime import date
    message = request.args.get("message", "")
    error = ""
    editing = None
    subject_list = []
    plan_list = []
    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        ensure_subjects_table(cursor)
        ensure_study_plans_table(cursor)
        subject_list = load_student_subjects(cursor, session["student_id"])

        if request.method == "POST":
            values, error = valid_study_plan_form(request.form, cursor, session["student_id"])
            if values:
                cursor.execute(
                    """INSERT INTO study_plans
                       (student_id, subject_id, study_date, start_time, duration_minutes, priority, notes)
                       VALUES (%s, %s, %s, %s, %s, %s, %s)""",
                    (session["student_id"], values["subject_id"], values["study_date"],
                     values["start_time"], values["duration_minutes"], values["priority"], values["notes"])
                )
                connection.commit()
                return redirect(url_for("study_planner", message="Study session added successfully."))

        cursor.execute(
            """SELECT p.id, p.subject_id, s.subject_name, p.study_date,
                      TIME_FORMAT(p.start_time, '%H:%i') AS start_time,
                      p.duration_minutes, p.priority, p.notes
               FROM study_plans p
               JOIN subjects s ON s.id = p.subject_id AND s.student_id = p.student_id
               WHERE p.student_id = %s
               ORDER BY p.study_date ASC, p.start_time ASC, p.id DESC""",
            (session["student_id"],)
        )
        plan_list = cursor.fetchall()
    except mysql.connector.Error:
        error = "Could not access the study planner database. Check that MySQL is running and try again."
    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None and connection.is_connected():
            connection.close()

    return render_template(
        "study_planner.html", subjects=subject_list, plans=plan_list,
        message=message, error=error, editing=editing, today=date.today().isoformat()
    )


@app.route("/study-planner/<int:plan_id>/edit", methods=["GET", "POST"])
def edit_study_plan(plan_id):
    if "student_id" not in session:
        return redirect(url_for("login", message="Please sign in to use the study planner."))

    from datetime import date
    message = ""
    error = ""
    editing = None
    subject_list = []
    plan_list = []
    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        ensure_subjects_table(cursor)
        ensure_study_plans_table(cursor)
        subject_list = load_student_subjects(cursor, session["student_id"])

        cursor.execute(
            """SELECT p.id, p.subject_id, s.subject_name, p.study_date,
                      TIME_FORMAT(p.start_time, '%H:%i') AS start_time,
                      p.duration_minutes, p.priority, p.notes
               FROM study_plans p
               JOIN subjects s ON s.id = p.subject_id AND s.student_id = p.student_id
               WHERE p.id = %s AND p.student_id = %s""",
            (plan_id, session["student_id"])
        )
        editing = cursor.fetchone()
        if not editing:
            return redirect(url_for("study_planner", message="Study session not found."))

        if request.method == "POST":
            values, error = valid_study_plan_form(request.form, cursor, session["student_id"])
            if values:
                cursor.execute(
                    """UPDATE study_plans
                       SET subject_id = %s, study_date = %s, start_time = %s,
                           duration_minutes = %s, priority = %s, notes = %s
                       WHERE id = %s AND student_id = %s""",
                    (values["subject_id"], values["study_date"], values["start_time"],
                     values["duration_minutes"], values["priority"], values["notes"],
                     plan_id, session["student_id"])
                )
                connection.commit()
                return redirect(url_for("study_planner", message="Study session updated successfully."))

        cursor.execute(
            """SELECT p.id, p.subject_id, s.subject_name, p.study_date,
                      TIME_FORMAT(p.start_time, '%H:%i') AS start_time,
                      p.duration_minutes, p.priority, p.notes
               FROM study_plans p
               JOIN subjects s ON s.id = p.subject_id AND s.student_id = p.student_id
               WHERE p.student_id = %s
               ORDER BY p.study_date ASC, p.start_time ASC, p.id DESC""",
            (session["student_id"],)
        )
        plan_list = cursor.fetchall()
    except mysql.connector.Error:
        error = "Could not load or update this study session. Check your MySQL connection."
    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None and connection.is_connected():
            connection.close()

    return render_template(
        "study_planner.html", subjects=subject_list, plans=plan_list,
        message=message, error=error, editing=editing, today=date.today().isoformat()
    )


@app.route("/study-planner/<int:plan_id>/delete", methods=["POST"])
def delete_study_plan(plan_id):
    if "student_id" not in session:
        return redirect(url_for("login", message="Please sign in to use the study planner."))

    connection = None
    cursor = None
    try:
        connection = get_db_connection()
        cursor = connection.cursor()
        ensure_study_plans_table(cursor)
        cursor.execute(
            "DELETE FROM study_plans WHERE id = %s AND student_id = %s",
            (plan_id, session["student_id"])
        )
        connection.commit()
        message = "Study session deleted successfully." if cursor.rowcount else "Study session not found."
    except mysql.connector.Error:
        message = "Could not delete the study session. Check your MySQL connection."
    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None and connection.is_connected():
            connection.close()
    return redirect(url_for("study_planner", message=message))




# =========================
# DAILY TASKS
# =========================

def ensure_tasks_table(cursor):
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS study_tasks (
            id INT AUTO_INCREMENT PRIMARY KEY,
            student_id INT NOT NULL,
            subject_id INT NULL,
            title VARCHAR(150) NOT NULL,
            due_date DATE NOT NULL,
            priority VARCHAR(10) NOT NULL DEFAULT 'Medium',
            notes VARCHAR(500) NULL,
            is_completed TINYINT(1) NOT NULL DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            INDEX idx_study_tasks_student_id (student_id),
            INDEX idx_study_tasks_subject_id (subject_id)
        )
    """)


@app.route("/tasks", methods=["GET", "POST"])
def daily_tasks():
    if "student_id" not in session:
        return redirect(url_for("login", message="Please sign in to manage your tasks."))

    from datetime import date
    message = request.args.get("message", "")
    error = ""
    subjects = []
    tasks = []
    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        ensure_subjects_table(cursor)
        ensure_tasks_table(cursor)

        if request.method == "POST":
            title = request.form.get("title", "").strip()
            subject_raw = request.form.get("subject_id", "").strip()
            due_date_raw = request.form.get("due_date", "").strip()
            priority = request.form.get("priority", "Medium").strip()
            notes = request.form.get("notes", "").strip()

            if not title:
                error = "Please enter a task title."
            elif len(title) > 150:
                error = "Task title must be 150 characters or fewer."
            elif priority not in ("High", "Medium", "Low"):
                error = "Please select a valid priority."
            elif len(notes) > 500:
                error = "Notes must be 500 characters or fewer."
            else:
                try:
                    parsed_due_date = date.fromisoformat(due_date_raw)
                except ValueError:
                    parsed_due_date = None

                subject_id = None
                if subject_raw:
                    if not subject_raw.isdigit():
                        error = "Please choose a valid subject."
                    else:
                        subject_id = int(subject_raw)
                        cursor.execute(
                            "SELECT id FROM subjects WHERE id = %s AND student_id = %s",
                            (subject_id, session["student_id"])
                        )
                        if cursor.fetchone() is None:
                            error = "Please choose one of your own subjects."

                if not error and parsed_due_date is None:
                    error = "Please choose a valid due date."

                if not error:
                    cursor.execute(
                        """INSERT INTO study_tasks
                           (student_id, subject_id, title, due_date, priority, notes)
                           VALUES (%s, %s, %s, %s, %s, %s)""",
                        (session["student_id"], subject_id, title, parsed_due_date.isoformat(),
                         priority, notes or None)
                    )
                    connection.commit()
                    return redirect(url_for("daily_tasks", message="Task added successfully."))

        cursor.execute(
            "SELECT id, subject_name FROM subjects WHERE student_id = %s ORDER BY subject_name",
            (session["student_id"],)
        )
        subjects = cursor.fetchall()

        cursor.execute(
            """SELECT t.id, t.title, t.due_date, t.priority, t.notes, t.is_completed,
                      s.subject_name
               FROM study_tasks t
               LEFT JOIN subjects s ON s.id = t.subject_id AND s.student_id = t.student_id
               WHERE t.student_id = %s
               ORDER BY t.is_completed ASC, t.due_date ASC, FIELD(t.priority, 'High', 'Medium', 'Low'), t.id DESC""",
            (session["student_id"],)
        )
        tasks = cursor.fetchall()
        for task in tasks:
            if task.get("due_date"):
                task["due_date"] = task["due_date"].strftime("%d-%m-%Y")

    except mysql.connector.Error:
        error = "Could not access the tasks database. Check MySQL and try again."
    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None and connection.is_connected():
            connection.close()

    completed_count = sum(1 for task in tasks if task["is_completed"])
    total_count = len(tasks)
    return render_template(
        "daily_tasks.html", subjects=subjects, tasks=tasks, message=message, error=error,
        today=date.today().isoformat(), total_count=total_count,
        completed_count=completed_count, pending_count=total_count-completed_count
    )


@app.route("/tasks/<int:task_id>/edit", methods=["GET", "POST"])
def edit_task(task_id):
    if "student_id" not in session:
        return redirect(url_for("login", message="Please sign in to manage your tasks."))
    from datetime import date
    connection = None
    cursor = None
    error = ""
    task = None
    subjects = []
    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        ensure_subjects_table(cursor)
        ensure_tasks_table(cursor)
        cursor.execute("SELECT id, subject_name FROM subjects WHERE student_id = %s ORDER BY subject_name", (session["student_id"],))
        subjects = cursor.fetchall()
        cursor.execute("SELECT id, subject_id, title, due_date, priority, notes FROM study_tasks WHERE id = %s AND student_id = %s", (task_id, session["student_id"]))
        task = cursor.fetchone()
        if task is None:
            return redirect(url_for("daily_tasks", message="Task not found."))
        if request.method == "POST":
            title = request.form.get("title", "").strip()
            subject_raw = request.form.get("subject_id", "").strip()
            due_date_raw = request.form.get("due_date", "").strip()
            priority = request.form.get("priority", "Medium").strip()
            notes = request.form.get("notes", "").strip()
            subject_id = None
            if not title:
                error = "Please enter a task title."
            elif len(title) > 150:
                error = "Task title must be 150 characters or fewer."
            elif priority not in ("High", "Medium", "Low"):
                error = "Please select a valid priority."
            elif len(notes) > 500:
                error = "Notes must be 500 characters or fewer."
            else:
                try:
                    parsed_due_date = date.fromisoformat(due_date_raw)
                except ValueError:
                    parsed_due_date = None
                if subject_raw:
                    if not subject_raw.isdigit():
                        error = "Please choose a valid subject."
                    else:
                        subject_id = int(subject_raw)
                        cursor.execute("SELECT id FROM subjects WHERE id = %s AND student_id = %s", (subject_id, session["student_id"]))
                        if cursor.fetchone() is None:
                            error = "Please choose one of your own subjects."
                if not error and parsed_due_date is None:
                    error = "Please choose a valid due date."
                if not error:
                    cursor.execute("""UPDATE study_tasks SET subject_id = %s, title = %s, due_date = %s,
                                      priority = %s, notes = %s WHERE id = %s AND student_id = %s""",
                                   (subject_id, title, parsed_due_date.isoformat(), priority, notes or None, task_id, session["student_id"]))
                    connection.commit()
                    return redirect(url_for("daily_tasks", message="Task updated successfully."))
                task.update({"title": title, "subject_id": subject_id, "due_date": due_date_raw, "priority": priority, "notes": notes})
        if task.get("due_date") and not isinstance(task["due_date"], str):
            task["due_date"] = task["due_date"].isoformat()
    except mysql.connector.Error:
        error = "Could not access the tasks database. Check MySQL and try again."
    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None and connection.is_connected():
            connection.close()
    if task is None:
        return redirect(url_for("daily_tasks", message="Could not load that task."))
    return render_template("edit_task.html", task=task, subjects=subjects, error=error)


@app.route("/tasks/<int:task_id>/toggle", methods=["POST"])
def toggle_task(task_id):
    if "student_id" not in session:
        return redirect(url_for("login", message="Please sign in to manage your tasks."))
    connection = None
    cursor = None
    try:
        connection = get_db_connection()
        cursor = connection.cursor()
        ensure_tasks_table(cursor)
        cursor.execute(
            """UPDATE study_tasks SET is_completed = 1 - is_completed
               WHERE id = %s AND student_id = %s""",
            (task_id, session["student_id"])
        )
        connection.commit()
        message = "Task status updated." if cursor.rowcount else "Task not found."
    except mysql.connector.Error:
        message = "Could not update this task. Check your MySQL connection."
    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None and connection.is_connected():
            connection.close()
    return redirect(url_for("daily_tasks", message=message))


@app.route("/tasks/<int:task_id>/delete", methods=["POST"])
def delete_task(task_id):
    if "student_id" not in session:
        return redirect(url_for("login", message="Please sign in to manage your tasks."))
    connection = None
    cursor = None
    try:
        connection = get_db_connection()
        cursor = connection.cursor()
        ensure_tasks_table(cursor)
        cursor.execute(
            "DELETE FROM study_tasks WHERE id = %s AND student_id = %s",
            (task_id, session["student_id"])
        )
        connection.commit()
        message = "Task deleted successfully." if cursor.rowcount else "Task not found."
    except mysql.connector.Error:
        message = "Could not delete this task. Check your MySQL connection."
    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None and connection.is_connected():
            connection.close()
    return redirect(url_for("daily_tasks", message=message))


# =========================
# AI STUDY PLAN GENERATOR
# This version uses a transparent rule-based planner (no external API needed).
# =========================

@app.route("/ai-study-plan", methods=["GET", "POST"])
def ai_study_plan():
    if "student_id" not in session:
        return redirect(url_for("login", message="Please sign in to generate a study plan."))

    from datetime import date, datetime, timedelta
    student_id = session["student_id"]
    today = date.today()
    message = request.args.get("message", "")
    error = ""
    subjects = []
    generated_plan = []
    daily_hours = "3"
    start_date_value = today.isoformat()
    start_time_value = "09:00"
    exam_date_value = ""
    priority_subject_id = 0
    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        ensure_subjects_table(cursor)
        ensure_study_plans_table(cursor)
        connection.commit()
        subjects = load_student_subjects(cursor, student_id)

        if request.method == "POST":
            daily_hours = request.form.get("daily_hours", "3").strip()
            start_date_value = request.form.get("start_date", today.isoformat()).strip()
            start_time_value = request.form.get("start_time", "09:00").strip()
            exam_date_value = request.form.get("exam_date", "").strip()
            try:
                hours = float(daily_hours)
                plan_start = date.fromisoformat(start_date_value)
                start_clock = datetime.strptime(start_time_value, "%H:%M").time()
                priority_subject_id = int(request.form.get("priority_subject_id", "0"))
                if not 1 <= hours <= 12:
                    raise ValueError("Choose between 1 and 12 study hours per day.")
                if plan_start < today:
                    raise ValueError("Start date cannot be in the past.")
                if exam_date_value:
                    exam_date = date.fromisoformat(exam_date_value)
                    if exam_date < plan_start:
                        raise ValueError("Exam date must be on or after the start date.")
                    number_of_days = min(7, (exam_date - plan_start).days + 1)
                else:
                    number_of_days = 7
                if priority_subject_id and not any(int(item["id"]) == priority_subject_id for item in subjects):
                    raise ValueError("Please choose one of your own saved subjects.")
                if not subjects:
                    raise ValueError("Add at least one subject before generating a plan.")

                # Prioritized subject receives 1.5x weight; remaining time is shared fairly.
                weights = [1.0] * len(subjects)
                if priority_subject_id:
                    for idx, subject in enumerate(subjects):
                        if int(subject["id"]) == priority_subject_id:
                            weights[idx] = 1.5
                total_weight = sum(weights)
                total_minutes = int(hours * 60)
                if start_clock.hour * 60 + start_clock.minute + total_minutes + max(0, len(subjects) - 1) * 10 > 24 * 60:
                    raise ValueError("The selected start time is too late for this study duration. Choose an earlier start time.")
                # Keep each subject's allocation at least 15 minutes when possible.
                allocations = [int(total_minutes * weight / total_weight) for weight in weights]
                for idx in range(total_minutes - sum(allocations)):
                    allocations[idx % len(allocations)] += 1
                if len(subjects) > total_minutes // 15:
                    raise ValueError("You have too many subjects for the selected daily hours. Increase study hours or reduce your subjects.")
                allocations = [max(15, value) for value in allocations]
                # Correct rounding/minimum adjustments so total time does not exceed daily availability.
                while sum(allocations) > total_minutes:
                    candidates = [i for i, value in enumerate(allocations) if value > 15]
                    if not candidates:
                        break
                    i = max(candidates, key=lambda n: allocations[n])
                    allocations[i] -= 1

                # Replace prior AI-generated sessions by default. The checkbox is checked
                # in the form; manual sessions are preserved because their notes do not
                # start with this marker. This prevents old AI schedules accumulating.
                # Always replace the previous generated plan so old repeated sessions
                # cannot remain alongside the new no-repeat schedule. Manual sessions
                # are preserved because they use different notes.
                replace_existing = True
                cursor.execute(
                    "DELETE FROM study_plans WHERE student_id = %s AND notes LIKE %s",
                    (student_id, "Generated study plan%")
                )

                # Generate each subject only ONCE in this plan. Spread subjects across
                # the available plan days; if there are more subjects than days, place
                # additional unique subjects later in the same day with a 10-minute break.
                # No subject is repeated on a later day, and existing matching generated
                # sessions are skipped when replacement is unchecked.
                seen_subjects = set()
                day_next_minutes = {}
                for idx, subject in enumerate(subjects):
                    subject_id = int(subject["id"])
                    if subject_id in seen_subjects:
                        continue

                    day_offset = idx % number_of_days
                    plan_day = plan_start + timedelta(days=day_offset)
                    current_minutes = day_next_minutes.get(
                        plan_day.isoformat(), start_clock.hour * 60 + start_clock.minute
                    )
                    duration = allocations[idx]
                    session_time = (
                        datetime.combine(plan_day, datetime.min.time())
                        + timedelta(minutes=current_minutes)
                    ).time()
                    priority = "High" if subject_id == priority_subject_id and priority_subject_id else "Medium"
                    note = "Generated study plan" + (" — prioritized subject" if priority == "High" else "")
                    session_time_value = session_time.strftime("%H:%M:%S")

                    if not replace_existing:
                        cursor.execute(
                            """SELECT id FROM study_plans
                               WHERE student_id = %s AND subject_id = %s
                                 AND study_date = %s AND notes LIKE %s LIMIT 1""",
                            (student_id, subject_id, plan_day, "Generated study plan%")
                        )
                        if cursor.fetchone():
                            seen_subjects.add(subject_id)
                            day_next_minutes[plan_day.isoformat()] = current_minutes + duration + 10
                            continue

                    cursor.execute(
                        """INSERT INTO study_plans
                           (student_id, subject_id, study_date, start_time, duration_minutes, priority, notes)
                           VALUES (%s, %s, %s, %s, %s, %s, %s)""",
                        (student_id, subject_id, plan_day, session_time_value, duration, priority, note)
                    )
                    seen_subjects.add(subject_id)
                    generated_plan.append({
                        "date": plan_day.strftime("%d %b %Y"),
                        "time": session_time.strftime("%I:%M %p"),
                        "subject": subject["subject_name"],
                        "duration": duration,
                        "priority": priority,
                    })
                    # Keep sessions on the same date from overlapping.
                    day_next_minutes[plan_day.isoformat()] = current_minutes + duration + 10
                connection.commit()
                message = (
                    f"Your personalized study plan was saved with {len(generated_plan)} new session(s). "
                    + "Previous AI-generated sessions were replaced; manually added sessions were kept. Each subject appears only once in the new plan."
                )
            except (ValueError, TypeError) as validation_error:
                connection.rollback()
                error = str(validation_error) or "Please check the form values and try again."
            except mysql.connector.Error:
                connection.rollback()
                error = "Could not save the study plan. Check your MySQL connection and try again."
    except mysql.connector.Error:
        error = "Could not access the study planner database. Check that MySQL is running and try again."
    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None and connection.is_connected():
            connection.close()

    return render_template(
        "ai_study_plan.html",
        subjects=subjects,
        generated_plan=generated_plan,
        message=message,
        error=error,
        daily_hours=daily_hours,
        start_date=start_date_value,
        start_time=start_time_value,
        exam_date=exam_date_value,
        priority_subject_id=priority_subject_id,
        today=today.isoformat(),
    )


# =========================
# AI STUDY ASSISTANT
# =========================

@app.route("/ai-assistant", methods=["GET", "POST"])
def ai_assistant():
    """Student-only AI assistant powered by the Gemini Developer API."""
    if "student_id" not in session:
        if request.method == "POST":
            return {"error": "Your session has expired. Please sign in again."}, 401
        return redirect(url_for("login", message="Please sign in to use the AI Study Assistant."))

    if request.method == "GET":
        return render_template(
            "ai_assistant.html",
            student_name=session.get("student_name", "Student")
        )

    # Load .env if python-dotenv is installed; environment variables still work without it.
    try:
        from dotenv import load_dotenv
        load_dotenv()
    except ImportError:
        pass

    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        app.logger.error("GEMINI_API_KEY is not configured.")
        return {
            "error": "Gemini API key is missing. Configure GEMINI_API_KEY in your environment or .env file."
        }, 503

    payload = request.get_json(silent=True) or {}
    messages = payload.get("messages", [])
    if not isinstance(messages, list):
        return {"error": "Invalid chat message format."}, 400

    system_instruction = (
        "You are AI StudyMate, a friendly, patient, accurate study assistant. "
        "Answer the student's actual question directly. Explain concepts step by step, "
        "use simple language and examples, and format longer answers with headings or bullets. "
        "For math/science, show the reasoning and final answer. For quizzes, include an answer key. "
        "Format Markdown carefully: put every heading, numbered item, and bullet on its own line. "
        "Use blank lines between sections. Do not place an entire answer in one paragraph. "
        "For equations and scientific formulas, use readable plain text such as 'Carbon dioxide + water + sunlight -> glucose + oxygen'. "
        "Do not use LaTeX commands, \text{}, $$ delimiters, or raw math markup. "
        "If the question is ambiguous, ask a short clarifying question. Do not invent facts. "
        "The student may use English or Malayalam; reply in the language used by the student."
    )

    contents = []
    for item in messages[-12:]:
        if not isinstance(item, dict):
            continue
        role = item.get("role")
        content = item.get("content", "")
        if role not in ("user", "assistant") or not isinstance(content, str) or not content.strip():
            continue
        mapped_role = "user" if role == "user" else "model"
        # Gemini requires conversation turns to alternate; skip repeated same-role turns.
        if contents and contents[-1]["role"] == mapped_role:
            if mapped_role == "user":
                contents[-1]["parts"][0]["text"] += "\n\n" + content[:4000]
            else:
                contents[-1]["parts"][0]["text"] += "\n\n" + content[:4000]
            continue
        contents.append({"role": mapped_role, "parts": [{"text": content[:4000]}]})

    if not contents or contents[-1]["role"] != "user":
        return {"error": "Please enter a study question before sending."}, 400

    # You can override this from the environment if Google changes model availability.
    # Use a widely supported Gemini model by default.
    # The .env setting overrides this default. Use the bare model ID only.
    model = os.environ.get("GEMINI_MODEL", "gemini-3.7-flash").strip() or "gemini-3.7-flash"
    if model.upper().startswith("GEMINI_MODEL="):
        model = model.split("=", 1)[1].strip()
    model = model.removeprefix("models/").strip().strip('"').strip("'")
    endpoint = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    request_body = json.dumps({
        "systemInstruction": {"parts": [{"text": system_instruction}]},
        "contents": contents,
        "generationConfig": {
            "temperature": 0.5,
            "maxOutputTokens": 1200
        }
    }).encode("utf-8")

    req = urllib.request.Request(
        endpoint,
        data=request_body,
        headers={
            "Content-Type": "application/json",
            "x-goog-api-key": api_key
        },
        method="POST"
    )

    try:
        with urllib.request.urlopen(req, timeout=60) as response:
            result = json.loads(response.read().decode("utf-8"))

        candidates = result.get("candidates") or []
        if not candidates:
            prompt_feedback = result.get("promptFeedback", {})
            block_reason = prompt_feedback.get("blockReason")
            if block_reason:
                return {"error": f"Gemini blocked this prompt ({block_reason}). Try rephrasing your question."}, 502
            return {"error": "Gemini returned no answer. Please rephrase the question and try again."}, 502

        parts = candidates[0].get("content", {}).get("parts", [])
        reply = "\n".join(
            part.get("text", "") for part in parts
            if isinstance(part, dict) and isinstance(part.get("text", ""), str)
        ).strip()
        if not reply:
            finish_reason = candidates[0].get("finishReason", "unknown")
            app.logger.warning("Gemini response had no text; finishReason=%s", finish_reason)
            return {"error": "Gemini did not return text for this response. Please try a different question."}, 502
        return {"reply": reply}

    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")[:1200]
        # Log the provider's response for debugging; never log the API key.
        app.logger.error("Gemini API HTTP %s for model %s: %s", exc.code, model, detail)
        try:
            parsed = json.loads(detail)
            api_message = parsed.get("error", {}).get("message", "")
        except (ValueError, AttributeError):
            api_message = ""

        if exc.code == 400:
            app.logger.error("Gemini 400 details: %s", api_message or detail)
            return {"error": "Gemini rejected the request (400). Check the GEMINI_MODEL value in your .env file and the Flask terminal for details."}, 502
        if exc.code in (401, 403):
            return {"error": "Gemini API key is invalid or does not have access. Create a fresh key in Google AI Studio and make sure it is restricted to the Gemini API."}, 502
        if exc.code == 404:
            return {"error": f"Gemini model '{model}' was not found or is unavailable for this key. Check available models in Google AI Studio, then set GEMINI_MODEL to an available model. API says: {api_message[:220]}"}, 502
        if exc.code == 429:
            return {"error": "Gemini rate limit/quota reached. Wait a little and try again, or check model quota in Google AI Studio."}, 429
        if exc.code == 503:
            return {"error": "Gemini is temporarily busy (HTTP 503). Wait 30–60 seconds and retry; your project code is still running."}, 503
        return {"error": f"Gemini API returned HTTP {exc.code}. Check the Flask terminal for details."}, 502

    except (urllib.error.URLError, TimeoutError) as exc:
        app.logger.error("Could not reach Gemini API: %s", exc)
        return {"error": "Could not connect to Gemini. Check your internet connection and try again."}, 502
    except (ValueError, KeyError, IndexError, TypeError) as exc:
        app.logger.exception("Unexpected Gemini response: %s", exc)
        return {"error": "Gemini returned an unexpected response. Check the Flask terminal and try again."}, 502


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login", message="You have been logged out successfully."))


@app.route("/register", methods=["GET", "POST"])
def register():
    error = ""

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not name or not email or not password:
            error = "Please complete every field."
        elif len(password) < 8:
            error = "Password must contain at least 8 characters."
        else:
            connection = None
            cursor = None
            try:
                connection = get_db_connection()
                cursor = connection.cursor()
                password_hash = generate_password_hash(password)
                cursor.execute(
                    "INSERT INTO students (name, email, password_hash) VALUES (%s, %s, %s)",
                    (name, email, password_hash)
                )
                connection.commit()
                return redirect(url_for("login", message="Account created successfully. Please sign in."))
            except mysql.connector.IntegrityError:
                error = "This email is already registered. Please sign in instead."
            except mysql.connector.Error as e:
                print("REGISTRATION DATABASE ERROR:", e)
                error = "Could not save your account. Please check the database."
            finally:
                if cursor is not None:
                    cursor.close()
                if connection is not None and connection.is_connected():
                    connection.close()

    return render_template("register.html", error=error)


# =========================
# RUN
# =========================

if __name__ == "__main__":

    app.run(
        debug=True
    )
