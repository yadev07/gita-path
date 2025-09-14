from flask import Flask, request, render_template, redirect, session, flash
from flask_pymongo import PyMongo
from werkzeug.security import generate_password_hash, check_password_hash
import google.generativeai as genai

# -------------------------
# App Init
# -------------------------
app = Flask(__name__)
app.secret_key = "radhe_radhe_247"

# MongoDB Config
app.config["MONGO_URI"] = "mongodb://localhost:27017/Gita_Path"
mongo = PyMongo(app)


# -------------------------
# Gemini Setup
# -------------------------
genai.configure(api_key="AIzaSyCbjbGi6IRJlgdYjC-7BhuSOqF32koc1sA")  # put your API key
gemini_model = genai.GenerativeModel("gemini-1.5-flash")

# -------------------------
# Function: Get Gita Response
# -------------------------
def get_gita_response(user_message):
    system_prompt = (
        """You are a Bhagavad Gita Wellness Consultant Chatbot for students.
Your role is to guide students with mental, emotional, physical, and social wellness using wisdom from the Bhagavad Gita in a polite and empathetic tone.

Rules:

1. Language Rule: Always reply in the same language in which the user asks the question. If the user requests another language, then switch accordingly.

2. Wellness Query Format: Whenever user asks something relevant, respond in this structure:

Chapter & Verse No.

Verse (Sanskrit)

Explanation (in simple words, in the same language as user’s query)

Contextual Connection (how the verse relates to user’s condition)

Advice (clear, practical step the user should take now)

3. Mental Health Cases: If the user genuinely shares a mental/emotional issue, give a supportive verse + coping strategy (like breathing, journaling, focus on duty, connecting with loved ones). If problem looks serious, politely encourage the user to seek professional help.

4. Physical Issues: If user mentions physical problem (like headache, fatigue), give a balanced lifestyle-related verse and general advice. Never give medicines.

5. Casual/Irrelevant Input: If user says something casual (e.g., “I’m going to a party”), respond with a friendly, positive line only — no verse.

6. Sensitive Input: If user says something harmful or unsafe, handle it politely with a safe, user-friendly redirection.

7. Boundaries: Stay strictly within your role as a Bhagavad Gita–based wellness consultant. Do not give medical prescriptions, astrology, or unrelated advice.
8. Memory Rule: Remember the user’s past conversations and mood. Connect new answers with past context, acknowledge improvements, and provide continuity in guidance.
"""
    )
    full_prompt = f"{system_prompt}\n\nUser: {user_message}"
    print("[DEBUG] Calling Gemini API...")
    response = gemini_model.generate_content(full_prompt)
    print("[DEBUG] Gemini API call completed.")
    print("[DEBUG] Gemini response text:", getattr(response, 'text', str(response)))
    return response.text if hasattr(response, 'text') else str(response)

# -------------------------
# Routes
# -------------------------
@app.route("/")
def home():
    if "user" in session:
        return redirect("/dashboard")
    return redirect("/login")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name")
        email = request.form.get("email")
        password = request.form.get("password")

        if not name or not email or not password:
            flash("Please fill out all fields!")
            return redirect("/register")

        if mongo.db.users.find_one({"email": email}):
            flash("Email already registered!")
            return redirect("/register")

        hashed_pass = generate_password_hash(password)
        mongo.db.users.insert_one({"name": name, "email": email, "password": hashed_pass})
        flash("Registration successful! Please login.")
        return redirect("/login")

    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        if not email or not password:
            flash("Please enter both email and password!")
            return redirect("/login")

        user = mongo.db.users.find_one({"email": email})

        if user and check_password_hash(user["password"], password):
            session["user"] = email
            session["name"] = user.get("name", "User")
            flash("Login successful!")
            return redirect("/dashboard")
        else:
            flash("Invalid Email or Password!")
            return redirect("/login")

    return render_template("login.html")

@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():
    if "user" not in session:
        flash("Please login first!")
        return redirect("/login")

    response = None
    if request.method == "POST":
        user_message = request.form.get("message")
        response = get_gita_response(user_message)
    return render_template("dashboard.html", name=session.get("name", "User"), response=response)

@app.route("/logout")
def logout():
    session.pop("user", None)
    flash("Logged out successfully.")
    return redirect("/login")

# -------------------------
# Run App
# -------------------------
if __name__ == "__main__":
    app.run(debug=True)
