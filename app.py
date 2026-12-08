from flask import Flask, render_template, request
import mysql.connector

import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

# MySQL Connection
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password=os.getenv("DB_PASSWORD"),
    database="cafe_db"
)

# Display Contact Us page
@app.route("/")
def home():
    return render_template("index.html")
@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/services")
def services():
    return render_template("services.html")


@app.route("/contact")
def contact():
    return render_template("contact.html")

@app.route("/menu")
def menu():
    return render_template("menu.html")

@app.route("/order")
def order():
    return render_template("order.html")

# Save form data
@app.route("/submit", methods=["POST"])
def submit():

    name = request.form["name"]
    username = request.form["username"]
    email = request.form["email"]
    password = request.form["password"]

    cursor = db.cursor()

    sql = """
    INSERT INTO contact (name, username, email, password)
    VALUES (%s, %s, %s, %s)
    """

    values = (name, username, email, password)

    cursor.execute(sql, values)
    db.commit()

    cursor.close()

    return render_template("submitted.html")

# Save order data
@app.route("/place_order", methods=["POST"])
def place_order():

    import json

    name = request.form["name"]

    orders = json.loads(request.form["orders"])

    cursor = db.cursor()

    sql = """
    INSERT INTO orders
    (customer_name, item_name, quantity, price, total)
    VALUES (%s, %s, %s, %s, %s)
    """

    receipt_orders = []
    grand_total = 0

    for order in orders:

        item_name = order["name"]
        quantity = int(order["quantity"])
        price = float(order["price"])

        item_total = quantity * price

        values = (
            name,
            item_name,
            quantity,
            price,
            item_total
        )

        cursor.execute(sql, values)

        receipt_orders.append({
            "name": item_name,
            "quantity": quantity,
            "price": price,
            "total": item_total
        })

        grand_total += item_total

    db.commit()

    cursor.close()

    return render_template(
        "confirmation.html",
        customer_name=name,
        orders=receipt_orders,
        grand_total=grand_total
    )
@app.route("/confirmation")
def confirmation():

    return render_template(
        "confirmation.html",
        customer_name=request.args.get("name"),
        orders=[],
        grand_total=0
    )
if __name__ == "__main__":
    app.run(debug=True)