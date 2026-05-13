import os
import pandas as pd
import whisper
import spacy
import json

from flask import Flask, render_template, redirect, url_for, request, flash
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user
from werkzeug.security import generate_password_hash, check_password_hash

# Import your custom engine
from animation_engine import build_scene

# --------------- APP SETUP ----------------
app = Flask(__name__)
app.secret_key = "voiceanimate_secret"

# ---------------- CONFIG ----------------
UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# Load Models (This may take a moment in the terminal)
print("--- Loading AI Models, please wait... ---")
whisper_model = whisper.load_model("tiny")
nlp = spacy.load("en_core_web_sm")
print("--- Models Loaded Successfully! ---")

# ---------------- LOGIN SETUP ----------------
login_manager = LoginManager(app)
login_manager.login_view = "login"
users = {}

class User(UserMixin):
    def __init__(self, id, username, password):
        self.id = id
        self.username = username
        self.password = password

@login_manager.user_loader
def load_user(user_id):
    return users.get(user_id)

# ---------------- NLP LOGIC ----------------
def extract_entities_actions(text):
    doc = nlp(text.lower())
    entities = []
    actions = []
    
    for token in doc:
        # Identify Animals (Nouns)
        if token.pos_ in ("NOUN", "PROPN"):
            entities.append(token.lemma_)
        # Identify Actions (Verbs)
        if token.pos_ == "VERB":
            actions.append(token.lemma_)
            
    # Create pairs (e.g., [('rabbit', 'hop')])
    results = []
    for ent in entities:
        if actions:
            for act in actions:
                results.append((ent, act))
        else:
            results.append((ent, "idle"))
    return results

# ---------------- ROUTES ----------------

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        for user in users.values():
            if user.username == username and check_password_hash(user.password, password):
                login_user(user)
                return redirect(url_for("dashboard"))
        flash("Invalid username or password")
    return render_template("login.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        uid = str(len(users) + 1)
        users[uid] = User(uid, username, generate_password_hash(password))
        return redirect(url_for("login"))
    return render_template("register.html")

@app.route("/dashboard")
@login_required
def dashboard():
    return render_template("dashboard.html", animations=None)
def make_web_safe(filename):
    # Replaces spaces with underscores and makes everything lowercase
    return filename.replace(" ", "_").lower()
@app.route("/upload", methods=["POST"])
@login_required
def upload():
    audio = request.files.get("audio")
    if not audio:
        return redirect(url_for("dashboard"))

    # Save the uploaded file
    file_path = os.path.join(app.config["UPLOAD_FOLDER"], audio.filename)
    audio.save(file_path)
    
    # --- 1. DEFINE TRANSCRIPTION HERE ---
    # This line MUST come before you use the variable
    result = whisper_model.transcribe(file_path)
    transcription = result["text"] 
    
    # --- 2. USE TRANSCRIPTION HERE ---
    pairs = extract_entities_actions(transcription)
    
    # --- 3. PROCESS ANIMATIONS ---
    animations_to_show = build_scene(pairs)

    # Clean up filenames for the web
    for anim in animations_to_show:
        anim['gif'] = anim['gif'].replace(" ", "_").lower()

    return render_template(
        "dashboard.html", 
        transcription=transcription, 
        animations=animations_to_show
    )
    
@app.route("/logout")
def logout():
    logout_user()
    return redirect(url_for("login"))
print(f"Checking lion file: {os.path.exists('static/animations/lion_roaring.gif')}")
if __name__ == "__main__":
    # The 'host' parameter helps ensure it visible in VS Code
    app.run(host='127.0.0.1', port=5000, debug=True)