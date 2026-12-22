import os
import secrets
from pathlib import Path
from flask import Flask, render_template, request, redirect, session
from dotenv import load_dotenv

load_dotenv(dotenv_path=Path(__file__).resolve().parent / ".env")

from db import Base, engine, SessionLocal
import models
import PyPDF2
import docx
import json
from ai import analyse_resume

app = Flask(__name__, static_folder="statics", static_url_path="/static")
app.secret_key = os.getenv("SECRET_KEY") or secrets.token_hex(32)

Base.metadata.create_all(bind=engine)  

#Home
@app.route("/")
def home():
    if "user" in session:
        return redirect("/dashboard")
    return redirect("/login")

#-------SIGN UP-------
@app.route("/signup", methods=["GET", "POST"])
def signup():
    db = SessionLocal()

    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        # Check if the user already exists
        existing_user = db.query(models.User).filter_by(email=email).first()
        if existing_user:
            return "User already exists. Please log in."

        # Create a new user
        user = models.User(email=email, password=password)
        db.add(user)
        db.commit()

        return redirect("/login")

    return render_template("signup.html")

#-------LOGIN-------
@app.route("/login", methods=["GET", "POST"])
def login():
    db = SessionLocal()

    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        # Check if the user exists
        user = db.query(models.User).filter_by(email=email, password=password).first()

        if user:
            session["user"] = user.email  # Store user email in session
            return redirect("/dashboard")
        else:
            return "Invalid credentials. Please try again."

    return render_template("login.html")

#-------DASHBOARD-------
@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():
    if "user" not in session:
        return redirect("/login")

    result = None

    if request.method == "POST":
        user_goal = request.form.get("role")
        resume_text = request.form.get("resume")
        file = request.files.get("file")

        if file and file.filename:
            try:
                if file.filename.lower().endswith(".pdf"):
                    pdf_reader = PyPDF2.PdfReader(file.stream)
                    resume_text = "".join(
                        (page.extract_text() or "") for page in pdf_reader.pages
                    )
                elif file.filename.lower().endswith(".docx"):
                    document = docx.Document(file.stream)
                    resume_text = "\n".join(
                        paragraph.text for paragraph in document.paragraphs
                    )
            except Exception as exc:
                result = {"error": f"Could not read resume: {exc}"}

        if resume_text and user_goal and not result:
            try:
                result = analyse_resume(resume_text, user_goal)

                # save to database
                db = SessionLocal()
                user = db.query(models.User).filter_by(email=session["user"]).first()
                if user is None:
                    session.pop("user", None)
                    return redirect("/login")

                report = models.Reports(
                    user_id=user.id,
                    resume_text=resume_text,
                    result=json.dumps(result)
                )

                db.add(report)
                db.commit()

            except Exception as exc:
                result = {"error": f"AI Error: {str(exc)}"}

    return render_template("dashbord.html", user=session["user"], result=result)
#History 
@app.route("/history")
def history():
    if "user" not in session:
        return redirect("/login")

    db = SessionLocal()
    user = db.query(models.User).filter_by(email=session["user"]).first()
    if user is None:
        session.pop("user", None)
        return redirect("/login")

    reports = db.query(models.Reports).filter_by(user_id=user.id).all()

    # convert JSON string > dict
    parsed_reports = []
    for r in reports:
        try:
            parsed_result = json.loads(str(r.result))
        except Exception:
            parsed_result = []

        parsed_reports.append({
            "resume": r.resume_text,
            "result": parsed_result
        })

    return render_template("history.html", reports=parsed_reports)

# logout
@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect("/login")


if __name__ == "__main__":
    app.run(debug=True)