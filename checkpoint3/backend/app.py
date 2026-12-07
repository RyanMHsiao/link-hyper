from flask import Flask, jsonify, request, redirect, send_from_directory
from flask_jwt_extended import set_access_cookies, create_access_token, JWTManager, jwt_required, get_jwt_identity, unset_jwt_cookies, decode_token
from flask_cors import CORS
from flask_admin import Admin
from flask_admin.base import MenuLink
from dotenv import load_dotenv
from flask_bcrypt import Bcrypt
import os
from flask_socketio import SocketIO, join_room, leave_room, send, emit
import random, string
import sqlite3
from sqlite3 import Error
import time

app = Flask(__name__)
CORS(app, supports_credentials=True, origins=["http://localhost:5173"])

admin = Admin(app, name="User Info Admin")
load_dotenv()
app.config["SECRET_KEY"] = os.getenv("REGULAR_SECRET")
app.config["JWT_SECRET_KEY"] = os.getenv("JWT_SECRET")
app.config["JWT_TOKEN_LOCATION"] = ["cookies"]
app.config["JWT_COOKIE_SECURE"] = False
app.config["JWT_COOKIE_CSRF_PROTECT"] = True
jwt = JWTManager(app)

database = r"db.sqlite"

def openConnection(_dbFile):
    conn = None
    try:
        conn = sqlite3.connect(_dbFile, check_same_thread=False)
    except Error as e:
        print(e)
    return conn

def closeConnection(_conn, _dbFile):
    try:
        _conn.close()
    except Error as e:
        print(e)

_conn = openConnection(database)

def formatTime(theTime):
    if theTime is None:
        return 'TBD'
    return time.strftime("%Y/%m/%d", time.localtime(theTime))

@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    cur = _conn.cursor()
    user = cur.execute("SELECT * FROM user WHERE username = ?", [username]).fetchone()
    if user is None:
        return jsonify({"error": "Invalid credentials"}), 401
    access_token = create_access_token(identity=str(user[0]))
    response = jsonify({'access_token': access_token, 'userType': 'user'})
    set_access_cookies(response, access_token)
    return response

@app.route('/logOut', methods=['GET', 'POST'])
def logout():
    response = redirect('http://localhost:5173/')
    unset_jwt_cookies(response)
    return response

@app.route('/listFollowing', methods=['GET'])
@jwt_required()
def listFollowingList():
    userId = get_jwt_identity()
    cur = _conn.cursor()
    following = cur.execute("SELECT * FROM follows WHERE follower = ?", [userId]).fetchall()

    listReturn = []
    for userF in following:
        listReturn.append({
            'user': userF[1],
            'timestamp': f"{formatTime(userF[2])}"
        })

    return jsonify(listReturn)

@app.route('/listFollower', methods=['GET'])
@jwt_required()
def listFollowerList():
    userId = get_jwt_identity()
    cur = _conn.cursor()
    follower = cur.execute("SELECT * FROM follows WHERE followinguser = ?", [userId]).fetchall()

    listReturn = []
    for userF in follower:
        listReturn.append({
            'user': userF[0],
            'timestamp': f"{formatTime(userF[2])}"
        })

    return jsonify(listReturn)

@app.route('/block', methods=['GET'])
@jwt_required()
def listBlockedList():
    userId = get_jwt_identity()
    cur = _conn.cursor()
    follower = cur.execute("SELECT * FROM block WHERE blocker = ?", [userId]).fetchall()

    listReturn = []
    for userF in follower:
        listReturn.append({
            'user': userF[1],
            'timestamp': f"{formatTime(userF[2])}"
        })

    return jsonify(listReturn)

if __name__ == '__main__':
    app.run(host="0.0.0.0", port=5000)
