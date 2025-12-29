
from flask import Flask, request, jsonify
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3

app = Flask(__name__)
app.secret_key = "dev-key"
CORS(app)

def get_db():
    return sqlite3.connect("database.db")

def init_db():
    db = get_db()
    db.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY AUTOINCREMENT, email TEXT UNIQUE, password TEXT)")
    db.execute("CREATE TABLE IF NOT EXISTS workouts (id INTEGER PRIMARY KEY AUTOINCREMENT, email TEXT, name TEXT, type TEXT)")
    db.commit()

init_db()

@app.route("/register", methods=["POST"])
def register():
    data = request.json
    email = data["email"]
    password = generate_password_hash(data["password"])
    db = get_db()
    try:
        db.execute("INSERT INTO users (email, password) VALUES (?, ?)", (email, password))
        db.commit()
        return jsonify({"message": "User registered"})
    except sqlite3.IntegrityError:
        return jsonify({"error": "User already exists"}), 400

@app.route("/login", methods=["POST"])
def login():
    data = request.json
    email = data["email"]
    password = data["password"]
    db = get_db()
    user = db.execute("SELECT password FROM users WHERE email=?", (email,)).fetchone()
    if user and check_password_hash(user[0], password):
        return jsonify({"success": True})
    return jsonify({"success": False}), 401

@app.route("/workouts", methods=["GET","POST"])
def workouts():
    db = get_db()
    if request.method=="GET":
        email = request.args.get("email")
        rows = db.execute("SELECT id,name,type FROM workouts WHERE email=?", (email,)).fetchall()
        return jsonify({"workouts":[{"id":r[0],"name":r[1],"type":r[2]} for r in rows]})
    else:
        data = request.json
        db.execute("INSERT INTO workouts (email,name,type) VALUES (?,?,?)", (data["email"], data["name"], data["type"]))
        db.commit()
        return jsonify({"message":"Workout added"})

if __name__=="__main__":
    app.run(debug=True)
