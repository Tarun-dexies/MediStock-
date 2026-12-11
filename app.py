from flask import Flask, render_template, request, session, redirect, url_for
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "medistock_secret_key"

# Temporary user storage (replace with DynamoDB later)
users = {}

# Home Page
@app.route("/")
def home():
    return render_template("index.html")

# User Registration
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        email = request.form["email"]
        password = request.form["password"]
        role = request.form["role"]

        hashed_password = generate_password_hash(password)

        users[email] = {
            "username": username,
            "password": hashed_password,
            "role": role
        }

        return render_template("success.html")

    return render_template("register.html")
# User Login
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        if email in users:
            if check_password_hash(users[email]["password"], password):
                session["user"] = email
                session["role"] = users[email]["role"]
                return redirect(url_for("dashboard"))

        return "Invalid Email or Password"

    return render_template("login.html")

# Dashboard
@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect(url_for("login"))

    return render_template("dashboard.html")
# Admin Access
@app.route("/admin")
def admin():
    if "user" not in session:
        return redirect(url_for("login"))

    if session["role"] != "Administrator":
        return render_template("403.html")

    return "<h2>Welcome Administrator</h2>"
# Pharmacy Staff Access
@app.route("/staff")
def staff():
    if "user" not in session:
        return redirect(url_for("login"))

    if session["role"] != "Pharmacy Staff":
        return render_template("403.html")

    return "<h2>Welcome Pharmacy Staff</h2>"
# Logout
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

if __name__ == "__main__":
    app.run(debug=True)
