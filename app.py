import os
import json
import sqlite3

from flask import Flask, render_template, request

# Connect to database and set up tables on startup
con = sqlite3.connect("orders.db")
cur = con.cursor()
cur.execute("CREATE TABLE IF NOT EXISTS orders(name TEXT, drink TEXT, flavor TEXT, topping TEXT);")
con.commit()
con.close()

def save_order(order):
    con = sqlite3.connect("orders.db")
    cur = con.cursor()
    cur.execute(
        "INSERT INTO orders(name,drink,flavor,topping) VALUES(?,?,?,?);",
        (order["name"], order["drink"], order["flavor"], order["topping"]),
    )
    con.commit()
    con.close()
    return

def get_orders():
    con = sqlite3.connect("orders.db")
    con.row_factory = sqlite3.Row
    cur = con.cursor()
    cur.execute("SELECT * FROM orders;")
    rows = cur.fetchall()
    con.close()
    return rows

def read_menu(filename):
    if not os.path.exists(filename):
        return []
    f = open(filename, "r", encoding="utf-8")
    temp = f.readlines()
    f.close()
    result = []
    for item in temp:
        new_item = item.strip()
        if new_item:
            result.append(new_item)
    return result

# Initialize Flask with template and static folders mapped to the root directory
app = Flask(__name__, template_folder='.', static_url_path='', static_folder='.')

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/tab")
def tab():
    return render_template("tab.html")

@app.route("/terminal_status")
def terminal_status():
    return render_template("terminal_status.html")

@app.route("/hello/<name>")
def greet(name="Stranger"):
    return render_template("greeting.html", name=name)

@app.route("/order", methods=("GET", "POST"))
def order():
    if request.method == "POST":
        new_order = {"name": request.form["name"],
                     "drink": request.form["drink"],
                     "flavor": request.form["flavor"],
                     "topping": request.form["topping"]
                     }
        save_order(new_order)
        return render_template(
            "print.html", new_order=new_order
        )

    # Dynamically reload menus on GET to capture any filesystem updates
    drinks_list = read_menu("drinks.txt")
    flavors_list = read_menu("flavors.txt")
    toppings_list = read_menu("toppings.txt")

    return render_template("order.html", drinks=drinks_list, flavors=flavors_list, toppings=toppings_list)

@app.route("/list", methods=["GET"])
def list():
    orders = get_orders()
    return render_template("list.html", orders=orders)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
