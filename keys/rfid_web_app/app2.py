from flask import Flask, jsonify, request, render_template, redirect, send_from_directory
from datetime import datetime, date, time as dt_time
import sqlite3
import logging

app = Flask(__name__)
DB_NAME = "rfid_users.db"

logging.basicConfig(
    filename='access.log',
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)

def setup_database():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            rfid_tag TEXT UNIQUE,
            name TEXT,
            beruf TEXT,
            email TEXT
        )
    ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            rfid_tag TEXT,
            timestamp TEXT
        )
    ''')
    conn.commit()
    conn.close()

def get_today_logs(rfid_tag):
    today = date.today().strftime("%Y-%m-%d")
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT timestamp FROM logs
        WHERE rfid_tag = ? AND DATE(timestamp) = ?
        ORDER BY timestamp ASC
    """, (rfid_tag, today))
    rows = cursor.fetchall()
    conn.close()
    return [datetime.strptime(r[0], "%Y-%m-%d %H:%M:%S") for r in rows]

def pause_duration(minutes):
    if minutes < 5:
        return "Kurze Pause ⏱️"
    elif minutes <= 20:
        return "Normale Pause ⏳"
    elif minutes <= 120:
        return "Zu lange Pause 🚫"

def get_message(scan_number, current_time, prev_scan=None):
    # Тайминги
    start_time = dt_time(8, 0)
    break_start = dt_time(10, 0)
    break_end = dt_time(10, 30)
    lunch_start = dt_time(12, 0)
    lunch_end = dt_time(12, 50)
    end_day = dt_time(16, 0)

    if scan_number == 1:
        return "Moin 👋" if current_time <= dt_time(8, 5) else "Sie haben zu spät gekommen, müssen sie die Küche heute sauber machen! 😡🍽️"

    elif scan_number == 2:
        if dt_time(10, 0) <= current_time <= dt_time(10, 30):
            return "Rauchenpause! 🚬"
        elif dt_time(12, 0) <= current_time <= dt_time(12, 50):
            return "Mittagessen! 🍽️"
        return "Pause beginnt 🛋️"

    elif scan_number == 3:
        if prev_scan:
            minutes = (datetime.now() - prev_scan).total_seconds() / 60
            return f"Pause Ende 🛑 ({pause_duration(minutes)})"
        return "Pause Ende 🛑"

    elif scan_number == 4:
        if dt_time(12, 51) <= current_time <= dt_time(13, 10):
            return "Mittagspause ende ☀️"
        return "Willkommen zurück! 🌟"

    elif scan_number == 5:
        if dt_time(13, 0) <= current_time <= dt_time(14, 30):
            return "Willkommen zurück nach der Pause ☀️"
        return "Willkommen zurück! 🌟"

    elif scan_number == 6:
        if prev_scan:
            minutes = (datetime.now() - prev_scan).total_seconds() / 60
            return f"Pause Ende 🛑 ({pause_duration(minutes)})"
        return "Pause Ende 🛑"

    elif scan_number == 7:
        if dt_time(16, 0) <= current_time <= dt_time(18, 0):
            return "Feierabend! Bis morgen! 🎉"
        return "Arbeitszeit beendet ⛔"

    return "Unbekannter Scan 🔄"

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/log", methods=["POST"])
def log_scan():
    data = request.get_json()
    rfid_tag = data.get("rfid_tag", "").strip()

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM users WHERE rfid_tag = ?", (rfid_tag,))
    user = cursor.fetchone()

    if not user:
        conn.close()
        return jsonify({"message": "Unbekannte Person! Bitte registrieren."})

    name = user[0]
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    logs_today = get_today_logs(rfid_tag)
    scan_number = len(logs_today) + 1
    current_time = datetime.now().time()

    prev_scan_time = logs_today[-1] if logs_today else None
    message = get_message(scan_number, current_time, prev_scan_time)

    cursor.execute("INSERT INTO logs (name, rfid_tag, timestamp) VALUES (?, ?, ?)", (name, rfid_tag, timestamp))
    conn.commit()
    conn.close()

    logging.info(f"{name} ({rfid_tag}) - Scan #{scan_number}: {message}")
    return jsonify({"message": f"Hallo {name}! {message}"})

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"]
        rfid_tag = request.form["rfid_tag"]
        beruf = request.form["beruf"]
        email = request.form["email"]

        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        try:
            cursor.execute("INSERT INTO users (name, rfid_tag, beruf, email) VALUES (?, ?, ?, ?)",
                           (name, rfid_tag, beruf, email))
            conn.commit()
        except sqlite3.IntegrityError:
            conn.close()
            return "RFID-Code bereits registriert!"
        conn.close()
        return redirect("/")
    return render_template("register.html")

@app.route("/logs")
def logs():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT logs.name, logs.rfid_tag, users.beruf, users.email, logs.timestamp
        FROM logs
        LEFT JOIN users ON logs.rfid_tag = users.rfid_tag
        ORDER BY logs.id DESC
    """)
    logs = cursor.fetchall()
    conn.close()
    return render_template("logs.html", logs=logs)

@app.route("/users")
def users():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, rfid_tag, beruf, email FROM users")
    users = cursor.fetchall()
    conn.close()
    return render_template("users.html", users=users)

@app.route("/delete_user/<int:user_id>", methods=["POST"])
def delete_user(user_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM users WHERE id = ?", (user_id,))
    conn.commit()
    conn.close()
    return redirect("/users")

@app.route("/logo.png")
def logo():
    return send_from_directory("static", "logo.png")

if __name__ == "__main__":
    setup_database()
    app.run(debug=True, use_reloader=False)
