"""
app.py - Main Flask Application for AI Cyberbullying Detection
MCA Advanced Database Management System (ADBMS) Project
"""

import os
import random
import string
import json
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from dotenv import load_dotenv

from db import get_db_connection, test_connection
from detector import detector

# Load environment configuration
load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "mca_adbms_secret_key_2026_default")

UPLOAD_FOLDER = os.path.join(app.root_path, "static", "uploads")
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "pdf", "txt"}
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER


def generate_tracking_id():
    return "CYBER-2026-" + "".join(random.choices(string.digits, k=5))


# ---------------------------------------------------------
# Authentication & Role Decorators
# ---------------------------------------------------------
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in to access this page.", "warning")
            return redirect(url_for("login", next=request.url))
        return f(*args, **kwargs)
    return decorated_function


def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in with administrator privileges.", "warning")
            return redirect(url_for("login", next=request.url))
        if session.get("role") != "admin":
            flash("Access denied: Administrator privileges required.", "danger")
            return redirect(url_for("index"))
        return f(*args, **kwargs)
    return decorated_function


@app.context_processor
def inject_user():
    """Makes user session info available to all Jinja templates."""
    return {
        "current_user": {
            "id": session.get("user_id"),
            "username": session.get("username"),
            "role": session.get("role")
        } if "user_id" in session else None
    }


# ---------------------------------------------------------
# 1. Home Page
# ---------------------------------------------------------
@app.route("/")
def index():
    db_ok, _ = test_connection()
    return render_template("index.html", db_ok=db_ok)


# ---------------------------------------------------------
# 2. Registration Page
# ---------------------------------------------------------
@app.route("/register", methods=["GET", "POST"])
def register():
    if "user_id" in session:
        return redirect(url_for("detect"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")
        role = request.form.get("role", "user")

        # Basic validations
        if not username or not email or not password:
            flash("All fields are required.", "danger")
            return render_template("register.html")

        if len(password) < 6:
            flash("Password must be at least 6 characters long.", "danger")
            return render_template("register.html")

        if password != confirm_password:
            flash("Passwords do not match.", "danger")
            return render_template("register.html")

        if role not in ["user", "admin"]:
            role = "user"

        # Hash password securely
        password_hash = generate_password_hash(password)

        conn = None
        try:
            conn = get_db_connection()
            with conn.cursor() as cur:
                # Check for existing username or email
                cur.execute("SELECT user_id, username, email FROM users WHERE username = %s OR email = %s;", (username, email))
                existing = cur.fetchone()
                if existing:
                    if existing["username"].lower() == username.lower():
                        flash("Username is already registered. Please choose another.", "danger")
                    else:
                        flash("Email is already registered. Please log in.", "danger")
                    return render_template("register.html")

                # Insert new user with transaction
                sql = """
                    INSERT INTO users (username, email, password_hash, role)
                    VALUES (%s, %s, %s, %s);
                """
                cur.execute(sql, (username, email, password_hash, role))
                conn.commit()
                flash("Registration successful! You can now log in.", "success")
                return redirect(url_for("login"))

        except Exception as e:
            if conn:
                conn.rollback()
            flash(f"Database error during registration: {str(e)}", "danger")
            return render_template("register.html")
        finally:
            if conn:
                conn.close()

    return render_template("register.html")


# ---------------------------------------------------------
# 3. Login & Logout
# ---------------------------------------------------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if "user_id" in session:
        return redirect(url_for("detect"))

    if request.method == "POST":
        username_or_email = request.form.get("username_or_email", "").strip()
        password = request.form.get("password", "")

        if not username_or_email or not password:
            flash("Please enter both username/email and password.", "danger")
            return render_template("login.html")

        conn = None
        try:
            conn = get_db_connection()
            with conn.cursor() as cur:
                sql = """
                    SELECT user_id, username, email, password_hash, role 
                    FROM users 
                    WHERE username = %s OR email = %s;
                """
                cur.execute(sql, (username_or_email, username_or_email))
                user = cur.fetchone()

                if user and check_password_hash(user["password_hash"], password):
                    # Establish session
                    session["user_id"] = user["user_id"]
                    session["username"] = user["username"]
                    session["role"] = user["role"]
                    flash(f"Welcome back, {user['username']}!", "success")

                    next_page = request.args.get("next")
                    if next_page and next_page.startswith("/"):
                        return redirect(next_page)
                    return redirect(url_for("admin_dashboard") if user["role"] == "admin" else url_for("detect"))
                else:
                    flash("Invalid username/email or password.", "danger")

        except Exception as e:
            flash(f"Database error during login: {str(e)}", "danger")
        finally:
            if conn:
                conn.close()

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been successfully logged out.", "info")
    return redirect(url_for("login"))


# ---------------------------------------------------------
# 4. Message Detection Page & API
# ---------------------------------------------------------
@app.route("/detect", methods=["GET", "POST"])
@login_required
def detect():
    result = None
    message_text = ""

    if request.method == "POST":
        message_text = request.form.get("message_text", "").strip()
        if not message_text:
            flash("Please enter a message to analyze.", "warning")
            return render_template("detect.html")

        # Perform AI detection
        prediction = detector.predict(message_text)

        # Persist into MySQL (messages + detection_results) in a single atomic transaction
        conn = None
        try:
            conn = get_db_connection()
            with conn.cursor() as cur:
                # 1. Insert message
                insert_msg_sql = """
                    INSERT INTO messages (user_id, message_text)
                    VALUES (%s, %s);
                """
                cur.execute(insert_msg_sql, (session["user_id"], message_text))
                message_id = cur.lastrowid

                # 2. Insert detection result
                insert_res_sql = """
                    INSERT INTO detection_results (message_id, predicted_category, confidence_score, explanation)
                    VALUES (%s, %s, %s, %s);
                """
                cur.execute(insert_res_sql, (
                    message_id,
                    prediction["predicted_category"],
                    prediction["confidence_score"],
                    prediction["explanation"]
                ))
                result_id = cur.lastrowid

                # Commit both inserts together
                conn.commit()

                result = {
                    "message_id": message_id,
                    "result_id": result_id,
                    "message_text": message_text,
                    "predicted_category": prediction["predicted_category"],
                    "confidence_score": prediction["confidence_score"],
                    "subcategories": prediction["subcategories"],
                    "flagged_words": prediction["flagged_words"],
                    "explanation": prediction["explanation"],
                    "limitations": prediction["limitations"]
                }
                flash("Message successfully analyzed and stored in database!", "success")

        except Exception as e:
            if conn:
                conn.rollback()
            flash(f"Database error while saving analysis: {str(e)}", "danger")
        finally:
            if conn:
                conn.close()

    return render_template("detect.html", result=result, message_text=message_text)


@app.route("/api/detect", methods=["POST"])
@login_required
def api_detect():
    """AJAX JSON API endpoint for real-time analysis."""
    data = request.get_json(silent=True) or {}
    message_text = data.get("message_text", "").strip()

    if not message_text:
        return jsonify({"error": "Message text is required."}), 400

    prediction = detector.predict(message_text)

    conn = None
    try:
        conn = get_db_connection()
        with conn.cursor() as cur:
            # Atomic transaction
            cur.execute("INSERT INTO messages (user_id, message_text) VALUES (%s, %s);", (session["user_id"], message_text))
            message_id = cur.lastrowid

            cur.execute("""
                INSERT INTO detection_results (message_id, predicted_category, confidence_score, explanation)
                VALUES (%s, %s, %s, %s);
            """, (message_id, prediction["predicted_category"], prediction["confidence_score"], prediction["explanation"]))
            result_id = cur.lastrowid
            conn.commit()

        return jsonify({
            "success": True,
            "message_id": message_id,
            "result_id": result_id,
            "predicted_category": prediction["predicted_category"],
            "confidence_score": prediction["confidence_score"],
            "subcategories": prediction["subcategories"],
            "flagged_words": prediction["flagged_words"],
            "explanation": prediction["explanation"],
            "limitations": prediction["limitations"]
        })
    except Exception as e:
        if conn:
            conn.rollback()
        return jsonify({"error": f"Database transaction failed: {str(e)}"}), 500
    finally:
        if conn:
            conn.close()


# ---------------------------------------------------------
# 5. User Submission History Page
# ---------------------------------------------------------
@app.route("/history")
@login_required
def history():
    conn = None
    submissions = []
    try:
        conn = get_db_connection()
        with conn.cursor() as cur:
            # Relational 3-table JOIN: messages + detection_results + reports (LEFT JOIN)
            sql = """
                SELECT 
                    m.message_id,
                    m.message_text,
                    m.submitted_at,
                    d.result_id,
                    d.predicted_category,
                    d.confidence_score,
                    d.explanation,
                    r.report_id,
                    r.report_status
                FROM messages m
                INNER JOIN detection_results d ON m.message_id = d.message_id
                LEFT JOIN reports r ON d.result_id = r.result_id AND r.reported_by = %s
                WHERE m.user_id = %s
                ORDER BY m.submitted_at DESC;
            """
            cur.execute(sql, (session["user_id"], session["user_id"]))
            submissions = cur.fetchall()

    except Exception as e:
        flash(f"Error fetching submission history: {str(e)}", "danger")
    finally:
        if conn:
            conn.close()

    return render_template("history.html", submissions=submissions)


# ---------------------------------------------------------
# 6. Report Submission Page
# ---------------------------------------------------------
@app.route("/report/<int:result_id>", methods=["GET", "POST"])
@login_required
def report_result(result_id):
    conn = None
    target_data = None

    try:
        conn = get_db_connection()
        with conn.cursor() as cur:
            # Fetch message and detection details via JOIN
            sql = """
                SELECT 
                    d.result_id,
                    d.predicted_category,
                    d.confidence_score,
                    d.explanation,
                    d.detected_at,
                    m.message_id,
                    m.message_text,
                    u.username AS author
                FROM detection_results d
                INNER JOIN messages m ON d.message_id = m.message_id
                INNER JOIN users u ON m.user_id = u.user_id
                WHERE d.result_id = %s;
            """
            cur.execute(sql, (result_id,))
            target_data = cur.fetchone()

        if not target_data:
            flash("Detection result not found.", "danger")
            return redirect(url_for("history"))

        if request.method == "POST":
            reason = request.form.get("reason", "").strip()
            if not reason:
                flash("Please provide a reason for reporting this result.", "warning")
                return render_template("reports.html", data=target_data)

            with conn.cursor() as cur:
                # Check if already reported by this user
                cur.execute("SELECT report_id FROM reports WHERE result_id = %s AND reported_by = %s;", (result_id, session["user_id"]))
                existing_report = cur.fetchone()

                if existing_report:
                    flash("You have already submitted a report for this detection result.", "info")
                    return redirect(url_for("history"))

                insert_report_sql = """
                    INSERT INTO reports (result_id, reported_by, reason, report_status)
                    VALUES (%s, %s, %s, 'Pending');
                """
                cur.execute(insert_report_sql, (result_id, session["user_id"], reason))
                conn.commit()
                flash("Report submitted successfully for administrative review.", "success")
                return redirect(url_for("history"))

    except Exception as e:
        if conn:
            conn.rollback()
        flash(f"Database error during report processing: {str(e)}", "danger")
    finally:
        if conn:
            conn.close()

    return render_template("reports.html", data=target_data)


# ---------------------------------------------------------
# 6B. Complaint Filing, Real-Time Word Detection & Social Media Monitor
# ---------------------------------------------------------
@app.route("/complaint", methods=["GET", "POST"])
def complaint():
    """Renders the dark cyber-defense File a Detailed Complaint & Social Scanner page."""
    if request.method == "POST":
        return file_complaint()
    return render_template("complaint.html")


@app.route("/file-complaint", methods=["POST"])
def file_complaint():
    """Handles standard HTTP POST submission of detailed complaints."""
    complainant_name = request.form.get("complainant_name", "").strip()
    contact_info = request.form.get("contact_info", "").strip()
    complaint_type = request.form.get("complaint_type", "Cyberbullying").strip()
    incident_date = request.form.get("incident_date", "").strip()
    incident_time = request.form.get("incident_time", "").strip()
    police_station = request.form.get("police_station", "").strip()
    incident_location = request.form.get("incident_location", "").strip()
    description = request.form.get("incident_description", "").strip()

    if not complainant_name or not contact_info or not description:
        flash("Please fill in Complainant Name, Contact Info, and Incident Description.", "warning")
        return redirect(url_for("complaint"))

    # Word-by-word analysis
    analysis = detector.analyze_words(description)
    cyber_words_str = ", ".join(w["word"] for w in analysis.get("cyberbullying_words", []))
    normal_words_str = ", ".join(w["word"] for w in analysis.get("normal_words", [])[:8])

    # Handle uploaded evidence files
    saved_files = []
    files = request.files.getlist("evidence_files")
    for f in files:
        if f and f.filename:
            filename = secure_filename(f.filename)
            unique_filename = f"{random.randint(1000, 9999)}_{filename}"
            filepath = os.path.join(app.config["UPLOAD_FOLDER"], unique_filename)
            f.save(filepath)
            saved_files.append(unique_filename)
    evidence_str = ", ".join(saved_files) if saved_files else None

    tracking_id = generate_tracking_id()
    user_id = session.get("user_id")

    conn = None
    try:
        conn = get_db_connection()
        with conn.cursor() as cur:
            insert_sql = """
                INSERT INTO complaints (
                    tracking_id, user_id, complainant_name, contact_info, complaint_type,
                    incident_date, incident_time, police_station, incident_location,
                    description, evidence_file, detected_category, confidence_score,
                    cyberbullying_words, normal_words, status
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 'Pending Review');
            """
            cur.execute(insert_sql, (
                tracking_id, user_id, complainant_name, contact_info, complaint_type,
                incident_date or "2026-01-01", incident_time or "12:00:00",
                police_station or "Local PS", incident_location or "Online",
                description, evidence_str, analysis["predicted_category"],
                analysis["confidence_score"], cyber_words_str, normal_words_str
            ))
            conn.commit()
            flash(f"Complaint successfully filed! Your Case Tracking ID is: {tracking_id}", "success")
    except Exception as e:
        if conn:
            conn.rollback()
        flash(f"Database error while saving complaint: {str(e)}", "danger")
    finally:
        if conn:
            conn.close()

    return redirect(url_for("complaints_history") if user_id else url_for("complaint"))


@app.route("/api/complaint/create", methods=["POST"])
def api_complaint_create():
    """AJAX JSON endpoint for live complaint registration and receipt generation."""
    complainant_name = request.form.get("complainant_name", "").strip()
    contact_info = request.form.get("contact_info", "").strip()
    complaint_type = request.form.get("complaint_type", "Cyberbullying").strip()
    incident_date = request.form.get("incident_date", "").strip()
    incident_time = request.form.get("incident_time", "").strip()
    police_station = request.form.get("police_station", "").strip()
    incident_location = request.form.get("incident_location", "").strip()
    description = request.form.get("incident_description", "").strip()

    if not complainant_name or not contact_info or not description:
        return jsonify({"success": False, "error": "Please provide Name, Contact Info, and Incident Description."}), 400

    analysis = detector.analyze_words(description)
    cyber_words_str = ", ".join(w["word"] for w in analysis.get("cyberbullying_words", []))
    normal_words_str = ", ".join(w["word"] for w in analysis.get("normal_words", [])[:8])

    saved_files = []
    files = request.files.getlist("evidence_files")
    for f in files:
        if f and f.filename:
            filename = secure_filename(f.filename)
            unique_filename = f"{random.randint(1000, 9999)}_{filename}"
            filepath = os.path.join(app.config["UPLOAD_FOLDER"], unique_filename)
            f.save(filepath)
            saved_files.append(unique_filename)
    evidence_str = ", ".join(saved_files) if saved_files else None

    tracking_id = generate_tracking_id()
    user_id = session.get("user_id")

    conn = None
    try:
        conn = get_db_connection()
        with conn.cursor() as cur:
            insert_sql = """
                INSERT INTO complaints (
                    tracking_id, user_id, complainant_name, contact_info, complaint_type,
                    incident_date, incident_time, police_station, incident_location,
                    description, evidence_file, detected_category, confidence_score,
                    cyberbullying_words, normal_words, status
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 'Pending Review');
            """
            cur.execute(insert_sql, (
                tracking_id, user_id, complainant_name, contact_info, complaint_type,
                incident_date or "2026-01-01", incident_time or "12:00:00",
                police_station or "Local PS", incident_location or "Online",
                description, evidence_str, analysis["predicted_category"],
                analysis["confidence_score"], cyber_words_str, normal_words_str
            ))
            conn.commit()

        return jsonify({
            "success": True,
            "tracking_id": tracking_id,
            "complainant_name": complainant_name,
            "complaint_type": complaint_type,
            "police_station": police_station,
            "detected_category": analysis["predicted_category"],
            "confidence_score": analysis["confidence_score"],
            "cyberbullying_words": cyber_words_str or "None detected",
            "normal_words": normal_words_str or "Standard words",
            "risk_level": analysis["stats"]["risk_level"]
        })
    except Exception as e:
        if conn:
            conn.rollback()
        return jsonify({"success": False, "error": f"Database transaction failed: {str(e)}"}), 500
    finally:
        if conn:
            conn.close()


@app.route("/api/analyze-words", methods=["POST"])
def api_analyze_words():
    """Analyzes text and returns cyberbullying words vs normal words breakdown."""
    data = request.get_json(silent=True) or {}
    text = data.get("text", "").strip()
    if not text:
        return jsonify({"error": "No text provided"}), 400
    result = detector.analyze_words(text)
    return jsonify(result)


@app.route("/api/social/feed", methods=["GET"])
def api_social_feed():
    """Returns platform-specific social media comments scanned for harmful words."""
    platform = request.args.get("platform", "Twitter")
    comments = detector.get_social_demo_feed(platform)
    return jsonify(comments)


@app.route("/api/social/scan-single", methods=["POST"])
def api_social_scan_single():
    """Scans a single social comment in real time and logs bad comments to database."""
    data = request.get_json(silent=True) or {}
    text = data.get("text", "").strip()
    platform = data.get("platform", "Twitter")
    author = data.get("author", "@user")

    if not text:
        return jsonify({"error": "No text provided"}), 400

    analysis = detector.scan_social_comment(text, platform=platform, author=author)

    # Persist toxic social comments to database
    if analysis["is_cyberbullying"]:
        try:
            conn = get_db_connection()
            with conn.cursor() as cur:
                flagged_terms = ", ".join(w["word"] for w in analysis.get("cyberbullying_words", []))
                cur.execute("""
                    INSERT INTO social_monitored_comments 
                    (platform, author_handle, comment_text, is_bullying, confidence_score, flagged_words, sentiment, action_taken)
                    VALUES (%s, %s, %s, 1, %s, %s, 'Toxic', 'Auto-Flagged');
                """, (platform, author, text, analysis["confidence_score"], flagged_terms))
                conn.commit()
            conn.close()
        except Exception as e:
            print(f"[Warning] Failed to log toxic social comment: {e}")

    return jsonify(analysis)


@app.route("/complaints-history")
@login_required
def complaints_history():
    """Displays submitted complaints for the current user."""
    conn = None
    complaints = []
    try:
        conn = get_db_connection()
        with conn.cursor() as cur:
            sql = "SELECT * FROM complaints WHERE user_id = %s ORDER BY created_at DESC;"
            cur.execute(sql, (session["user_id"],))
            complaints = cur.fetchall()
    except Exception as e:
        flash(f"Error fetching complaints history: {str(e)}", "danger")
    finally:
        if conn:
            conn.close()

    return render_template("complaints_history.html", complaints=complaints)


# ---------------------------------------------------------
# 7. Admin Dashboard
# ---------------------------------------------------------
@app.route("/admin")
@admin_required
def admin_dashboard():
    conn = None
    stats = {}
    recent_detections = []
    reports_list = []
    users_list = []

    try:
        conn = get_db_connection()
        with conn.cursor() as cur:
            # 1. Aggregate Statistics
            cur.execute("SELECT COUNT(*) AS total_users FROM users;")
            stats["total_users"] = cur.fetchone()["total_users"]

            cur.execute("SELECT COUNT(*) AS total_messages FROM messages;")
            stats["total_messages"] = cur.fetchone()["total_messages"]

            cur.execute("SELECT COUNT(*) AS flagged_count FROM detection_results WHERE predicted_category = 'Cyberbullying';")
            stats["flagged_messages"] = cur.fetchone()["flagged_count"]

            cur.execute("SELECT COUNT(*) AS pending_reports FROM reports WHERE report_status = 'Pending';")
            stats["pending_reports"] = cur.fetchone()["pending_reports"]

            cur.execute("SELECT ROUND(AVG(confidence_score), 2) AS avg_confidence FROM detection_results;")
            row = cur.fetchone()
            stats["avg_confidence"] = row["avg_confidence"] if row["avg_confidence"] else 0.0

            # 2. Recent Detection Results (Relational 3-table JOIN, passwords never exposed)
            recent_sql = """
                SELECT 
                    m.message_id,
                    u.username,
                    m.message_text,
                    d.result_id,
                    d.predicted_category,
                    d.confidence_score,
                    d.explanation,
                    d.detected_at
                FROM messages m
                INNER JOIN users u ON m.user_id = u.user_id
                INNER JOIN detection_results d ON m.message_id = d.message_id
                ORDER BY d.detected_at DESC
                LIMIT 15;
            """
            cur.execute(recent_sql)
            recent_detections = cur.fetchall()

            # 3. Reports Queue with 4-table JOIN
            reports_sql = """
                SELECT 
                    r.report_id,
                    r.result_id,
                    r.reason,
                    r.report_status,
                    r.reported_at,
                    reporter.username AS reported_by_user,
                    m.message_text,
                    d.predicted_category
                FROM reports r
                INNER JOIN users reporter ON r.reported_by = reporter.user_id
                INNER JOIN detection_results d ON r.result_id = d.result_id
                INNER JOIN messages m ON d.message_id = m.message_id
                ORDER BY r.reported_at DESC;
            """
            cur.execute(reports_sql)
            reports_list = cur.fetchall()

            # 4. Registered Users List (Passcodes completely excluded)
            cur.execute("SELECT user_id, username, email, role, created_at FROM users ORDER BY created_at DESC;")
            users_list = cur.fetchall()

            # 5. Complaints Queue & Stats
            cur.execute("SELECT COUNT(*) AS total_complaints FROM complaints;")
            stats["total_complaints"] = cur.fetchone()["total_complaints"]

            complaints_sql = """
                SELECT complaint_id, tracking_id, complainant_name, contact_info, complaint_type,
                       incident_date, incident_time, police_station, incident_location, description,
                       detected_category, confidence_score, cyberbullying_words, normal_words,
                       status, created_at
                FROM complaints
                ORDER BY created_at DESC
                LIMIT 20;
            """
            cur.execute(complaints_sql)
            complaints_list = cur.fetchall()

    except Exception as e:
        flash(f"Error loading admin dashboard: {str(e)}", "danger")
    finally:
        if conn:
            conn.close()

    return render_template(
        "admin_dashboard.html",
        stats=stats,
        recent_detections=recent_detections,
        reports_list=reports_list,
        users_list=users_list,
        complaints_list=complaints_list
    )


# ---------------------------------------------------------
# 8. Admin Action Routes (UPDATE & DELETE Demonstrations)
# ---------------------------------------------------------
@app.route("/admin/complaint/<int:complaint_id>/update", methods=["POST"])
@admin_required
def update_complaint_status(complaint_id):
    new_status = request.form.get("status")
    if new_status not in ["Pending Review", "Under Investigation", "Escalated to Cyber Cell", "Resolved"]:
        flash("Invalid complaint status.", "danger")
        return redirect(url_for("admin_dashboard"))

    conn = None
    try:
        conn = get_db_connection()
        with conn.cursor() as cur:
            sql = "UPDATE complaints SET status = %s WHERE complaint_id = %s;"
            cur.execute(sql, (new_status, complaint_id))
            conn.commit()
            flash(f"Complaint #{complaint_id} status updated to '{new_status}'.", "success")
    except Exception as e:
        if conn:
            conn.rollback()
        flash(f"Error updating complaint: {str(e)}", "danger")
    finally:
        if conn:
            conn.close()

    return redirect(url_for("admin_dashboard"))


@app.route("/admin/report/<int:report_id>/update", methods=["POST"])
@admin_required
def update_report_status(report_id):
    new_status = request.form.get("report_status")
    if new_status not in ["Pending", "Reviewed", "Dismissed", "Action Taken"]:
        flash("Invalid status selected.", "danger")
        return redirect(url_for("admin_dashboard"))

    conn = None
    try:
        conn = get_db_connection()
        with conn.cursor() as cur:
            # Parameterized UPDATE statement
            sql = "UPDATE reports SET report_status = %s WHERE report_id = %s;"
            cur.execute(sql, (new_status, report_id))
            conn.commit()
            flash(f"Report #{report_id} status updated to '{new_status}'.", "success")
    except Exception as e:
        if conn:
            conn.rollback()
        flash(f"Error updating report: {str(e)}", "danger")
    finally:
        if conn:
            conn.close()

    return redirect(url_for("admin_dashboard"))


@app.route("/admin/message/<int:message_id>/delete", methods=["POST"])
@admin_required
def delete_message(message_id):
    """Demonstrates Safe DELETE with ON DELETE CASCADE maintaining referential integrity."""
    conn = None
    try:
        conn = get_db_connection()
        with conn.cursor() as cur:
            # Parameterized DELETE statement
            sql = "DELETE FROM messages WHERE message_id = %s;"
            affected = cur.execute(sql, (message_id,))
            conn.commit()
            if affected > 0:
                flash(f"Message #{message_id} and its associated results/reports were safely deleted (CASCADE).", "success")
            else:
                flash(f"Message #{message_id} not found.", "warning")
    except Exception as e:
        if conn:
            conn.rollback()
        flash(f"Error deleting record: {str(e)}", "danger")
    finally:
        if conn:
            conn.close()

    return redirect(url_for("admin_dashboard"))


# ---------------------------------------------------------
# Application Entry Point
# ---------------------------------------------------------
if __name__ == "__main__":
    # Test DB on startup
    db_status, db_msg = test_connection()
    print("=" * 60)
    print("AI Cyberbullying Detection System - MCA ADBMS Project")
    print(f"Database Connection: {'CONNECTED' if db_status else 'FAILED'} ({db_msg})")
    print("Starting Flask web server on http://127.0.0.1:5000 ...")
    print("=" * 60)
    app.run(debug=True, host="127.0.0.1", port=5000)
