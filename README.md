RFID Web App

A Flask-based web application for RFID-driven access and attendance tracking. It stores users and scan logs in a local SQLite database and provides a simple web UI for registering users, viewing logs, and handling scan events.

Features

Register and manage RFID users (name, RFID tag, position, email).

Track arrivals, breaks, and departures via RFID scans.

Context-aware messages (e.g., on-time vs. late arrival, break events).

Web UI with Jinja2 templates (index, users list, registration, logs).

Logging to access.log.

Local SQLite storage (rfid_users.db).

Project Structure
rfid_web_app/
├── .idea/.gitignore
├── .idea/.name
├── .idea/inspectionProfiles/profiles_settings.xml
├── .idea/misc.xml
├── .idea/modules.xml
├── .idea/rfid_web_app.iml
├── .idea/workspace.xml
├── access.log
├── app2.py
├── rfid_users.db
├── static/logo.png
├── templates/index.html
├── templates/logs.html
├── templates/register.html
└── templates/users.html

File-by-file Overview
app2.py (Flask application)

Main entry point of the web app.

Responsible for:

Initializing the Flask app and SQLite connection.

Creating the database tables on first run (if they don’t exist).

Defining HTTP routes (views and a small JSON API).

Handling scan events posted from the UI (/log) and writing to access.log.

Rendering HTML templates and serving the app logo.

Key routes (autodetected):

GET / → index: Render the main page (templates/index.html) with navigation and an RFID input.

POST /log → log_scan: JSON API endpoint. Accepts a JSON payload like { "rfid_tag": "<RFID>" }, looks up the user, records the event in the DB, and responds with JSON used by the frontend to display a status/message.

GET, POST /register → register: Show and process the “new user” form. On POST, saves the user to the DB.

GET /logs → logs: Render a table of historical scan events.

GET /users → users: List all registered users with a per-row delete button.

POST /delete_user/<int:user_id> → delete_user: Delete the specified user.

GET /logo.png → logo: Serve the app logo from /static/logo.png.

Tip: Consider adding a requirements.txt and a .env/config for paths and settings.

rfid_users.db (SQLite database)

Holds two tables (introspected from the DB):

users

id INTEGER (PRIMARY KEY, AUTOINCREMENT)

rfid_tag TEXT (UNIQUE)

name TEXT

beruf TEXT (position/job title)

email TEXT

logs

id INTEGER (PRIMARY KEY, AUTOINCREMENT)

name TEXT

rfid_tag TEXT

timestamp TEXT

The app writes new scan entries into logs and uses users to map RFID tags to people.

access.log

Runtime log file. Contains server startup messages and per-request lines (e.g., GET /, POST /log) as well as human-readable scan messages. Useful for troubleshooting and auditing.

Templates (Jinja2)
templates/index.html

Title: RFID Terminal (German UI).

Purpose: main screen to input/scan RFID codes.

JavaScript sends fetch("/log", { method: "POST", headers: {"Content-Type":"application/json"}, body: JSON.stringify({ rfid_tag: rfid }) }).

Navigation links to /register, /logs, /users.

templates/register.html

Title: Registrierung neuer Benutzer.

Purpose: user registration form.

Fields: name, rfid_tag, beruf, email.

POST submits to /register to create a new user.

templates/users.html

Title/Header: Benutzerverwaltung / Benutzerliste.

Purpose: list all users in a table.

Each row includes a Delete button:

POST to /delete_user/<user_id> (with a confirmation dialog).

Displays the columns based on user tuple order (id and fields from the users table).

templates/logs.html

Title: Protokolle anzeigen.

Purpose: view historical scan logs in a table.

Iterates over logs and renders five columns (commonly: id, timestamp, name, rfid tag, and a computed/derived message presented by the view).

Static assets
static/logo.png

Served at /logo.png by the logo route.

Displayed in the UI as the app’s logo.

IDE metadata
.idea/ (PyCharm)

Project files for JetBrains IDEs.

Not required at runtime; usually excluded via .gitignore.

How It Works (Flow)

A user opens / and enters/scans an RFID code.

The page sends { rfid_tag: "<value>" } to POST /log.

The server looks up the RFID in users, writes an entry into logs with a timestamp, and returns a JSON response used by the front-end to display a status message.

Admin pages:

/register to add new users.

/users to list/delete users.

/logs to review scan history.

Quickstart
# 1) Install dependencies
pip install flask

# 2) Run the app
python app2.py

# 3) Open in your browser
http://127.0.0.1:5000/


Python 3.8+ recommended. SQLite comes with Python.

Recommended Additions (for production-readiness)

requirements.txt (e.g., Flask>=2.2).

.gitignore (exclude .idea/, __pycache__/, *.db, *.log if you don’t want to commit them).

Config/ENV: move constants (paths, secrets, flags) out of code.

Auth: protect admin endpoints if the app is accessible beyond localhost.

Migrations: consider Alembic for schema changes.
