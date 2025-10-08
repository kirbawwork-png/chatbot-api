from flask import Flask, request, jsonify
import mysql.connector
import hashlib
import os

app = Flask(__name__)

# معلومات قاعدة البيانات (ستضعها لاحقًا داخل Render)
DB_CONFIG = {
    "host": os.environ.get("DB_HOST"),
    "user": os.environ.get("DB_USER"),
    "password": os.environ.get("DB_PASS"),
    "database": os.environ.get("DB_NAME"),
    "port": 3306
}

def get_conn():
    return mysql.connector.connect(**DB_CONFIG)

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

@app.route('/')
def home():
    return jsonify({"status": "✅ API is running!"})

@app.route('/register', methods=['POST'])
def register():
    data = request.json
    username = data.get("username")
    email = data.get("email")
    password = data.get("password")
    if not username or not email or not password:
        return jsonify({"error": "Missing fields"}), 400

    conn = get_conn()
    cur = conn.cursor()
    try:
        cur.execute("INSERT INTO accounts (username, email, password) VALUES (%s,%s,%s)",
                    (username, email, hash_password(password)))
        conn.commit()
        return jsonify({"ok": True, "message": "User registered successfully"})
    except mysql.connector.Error as err:
        return jsonify({"ok": False, "error": str(err)})
    finally:
        cur.close(); conn.close()

@app.route('/login', methods=['POST'])
def login():
    data = request.json
    username = data.get("username")
    password = data.get("password")
    conn = get_conn()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT id, username, email FROM accounts WHERE username=%s AND password=%s",
                (username, hash_password(password)))
    user = cur.fetchone()
    cur.close(); conn.close()
    if user:
        return jsonify({"ok": True, "user": user})
    return jsonify({"ok": False, "error": "Invalid credentials"}), 401

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
