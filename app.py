from decimal import Decimal
from flask import Flask, render_template, request, session, redirect, url_for
from werkzeug.security import generate_password_hash, check_password_hash
import boto3 
from boto3.dynamodb.conditions import Key
dynamodb = boto3.resource(
    "dynamodb",
    region_name="ap-southeast-2"   # Replace with your AWS region
)

users_table = dynamodb.Table("MediStock_Users")
inventory_table = dynamodb.Table("MediStock_Inventory")
app = Flask(__name__)
app.secret_key = "medistock_secret_key"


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

        users_table.put_item(
    Item={
        "email": email,
        "username": username,
        "password": hashed_password,
        "role": role
    }
)

        return render_template("success.html")

    return render_template("register.html")
# User Login
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        response = users_table.get_item(Key = {"email":email})
        user = response.get("Item")
        if user and check_password_hash(user["password"], password):
                session["user"] = email
                session["role"] = user["role"]
                return redirect(url_for("dashboard"))

        return "Invalid Email or Password"

    return render_template("login.html")

# Dashboard
@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect(url_for("login"))

    return render_template("dashboard.html")

#Add Medicine
@app.route("/add_medicine", methods=["GET", "POST"])
def add_medicine():

    if "user" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":

        medicine_id = request.form["medicine_id"]
        medicine_name = request.form["medicine_name"]
        category = request.form["category"]
        quantity = int(request.form["quantity"])
        price = Decimal(request.form["price"])
        expiry_date = request.form["expiry_date"]

        inventory_table.put_item(
            Item={
                "medicine_id": medicine_id,
                "medicine_name": medicine_name,
                "category": category,
                "quantity": quantity,
                "price": Decimal(request.form["price"]),
                "expiry_date": expiry_date
            }
        )

        return "<h2>✅ Medicine Added Successfully!</h2><br><a href='/add_medicine'>Add Another</a>"

    return render_template("add_medicine.html")

#View Medicine
@app.route("/view_medicines")
def view_medicines():

    if "user" not in session:
        return redirect(url_for("login"))

    response = inventory_table.scan()

    medicines = response.get("Items", [])

    return render_template(
        "view_medicines.html",
        medicines=medicines
    )

#Reduce Stock
@app.route("/reduce_stock/<medicine_id>", methods=["GET", "POST"])
def reduce_stock(medicine_id):

    if "user" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":

        reduce_by = int(request.form["reduce_by"])

        response = inventory_table.get_item(
            Key={"medicine_id": medicine_id}
        )

        medicine = response.get("Item")

        if medicine:
            new_quantity = max(0, int(medicine["quantity"]) - reduce_by)

            inventory_table.update_item(
                Key={"medicine_id": medicine_id},
                UpdateExpression="SET quantity = :q",
                ExpressionAttributeValues={
                    ":q": new_quantity
                }
            )

        return redirect(url_for("view_medicines"))

    return render_template(
        "reduce_stock.html",
        medicine_id=medicine_id
    )

#Delete Medicine
@app.route("/delete_medicine/<medicine_id>")
def delete_medicine(medicine_id):

    if "user" not in session:
        return redirect(url_for("login"))

    inventory_table.delete_item(
        Key={
            "medicine_id": medicine_id
        }
    )

    return redirect(url_for("view_medicines"))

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
