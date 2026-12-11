from flask import Flask, render_template, request, session

app = Flask(__name__)
app.secret_key = "medistock_secret_key"


# Home Page
@app.route("/")
def home():
    return "Welcome to MediStock"


# User Registration
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        email = request.form["email"]
        password = request.form["password"]

        return f"Registration Successful for {username}"

    return render_template("register.html")


# User Login
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        # Create session
        session["user"] = email

        return f"Login Successful! Welcome {email}"

    return render_template("login.html")


# Dashboard
@app.route("/dashboard")
def dashboard():
    if "user" in session:
        return f"Welcome to MediStock Dashboard, {session['user']}"
    return "Please login first."


# Logout
@app.route("/logout")
def logout():
    session.pop("user", None)
    return "Logged out successfully."


# Role-Based Authentication
@app.route("/admin")
def admin():
    if "user" not in session:
        return "Please login first."

    role = "Administrator"

    if role == "Administrator":
        return "Welcome Administrator"

    return "Access Denied"


if __name__ == "__main__":
    app.run(debug=True)