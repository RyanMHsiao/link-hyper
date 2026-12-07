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
app.config["JWT_COOKIE_CSRF_PROTECT"] = False # For development purposes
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

@app.route('/inspectForum/<int:forumthreadid>', methods=['GET'])
def inspectForum(forumthreadid):
    cur = _conn.cursor()
    response = jsonify({'none': 'todo'})
    return response

@app.route('/listForums', methods=['GET'])
def listForumsList():
    cur = _conn.cursor()
    query = """
        SELECT
            ft.forumthreadid,
            ft.forumthreadname,
            COUNT(DISTINCT m.poster),
            (SELECT m2.content
                FROM message m2
                WHERE m2.forumthreadid = ft.forumthreadid
                ORDER BY m2.posttime DESC, m2.messageid DESC
                LIMIT 1),
            ft.createtime,
            MAX(m.posttime)
        FROM forumthread ft
        LEFT JOIN message m ON m.forumthreadid = ft.forumthreadid
        GROUP BY ft.forumthreadid, ft.forumthreadname, ft.createtime
        ORDER BY COALESCE(MAX(m.posttime), ft.createtime) DESC, ft.createtime DESC, ft.forumthreadid DESC
    """
    rows = cur.execute(query).fetchall()

    listReturn = []
    for row in rows:
        listReturn.append({
            'id': row[0],
            'forumName': row[1],
            'users': row[2],
            'lastMessage': row[3] if row[3] is not None else "No messages",
            'createdAt': formatTime(row[4])
        })

    return jsonify(listReturn)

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

# OtherUser endpoints
@app.route('/getUser/<username>', methods=['GET'])
@jwt_required()
def getUser(username):
    current_user = get_jwt_identity()
    cur = _conn.cursor()

    query = """
        SELECT
            u.username,
            u.jointime,
            EXISTS (
                SELECT 1
                FROM follows f
                WHERE f.follower = ? AND f.followinguser = u.username
            ),
            EXISTS (
                SELECT 1
                FROM block b
                WHERE b.blocker = ? AND b.blocking = u.username
            )
        FROM user u
        WHERE u.username = ?
    """
    row = cur.execute(query, [current_user, current_user, username]).fetchone()

    if row is None:
        return jsonify({"error": "User does not exist"}), 404

    return jsonify({
        "username": row[0],
        "jointime": formatTime(row[1]),
        "isFollowing": bool(row[2]),
        "isBlocked": bool(row[3]),
        "isSelf": current_user == row[0]
    }), 200

@app.route('/follow/<followinguser>', methods=['POST'])
@jwt_required()
def followUser(followinguser):
    follower = get_jwt_identity()
    if follower == followinguser:
        return jsonify({"error": "User may not follow self"}), 400
    valid_users = """SELECT (SELECT EXISTS (SELECT * FROM user WHERE username = ?))
            AND (SELECT EXISTS (SELECT * FROM user WHERE username = ?))"""
    already_follows = "SELECT EXISTS (SELECT * FROM follows WHERE follower = ? AND followinguser = ?)"
    blocked = "SELECT EXISTS (SELECT * FROM block WHERE blocker = ? AND blocking = ?)"
    insert = "INSERT INTO follows(follower, followinguser, followtime) VALUES(?, ?, ?)"
    cur = _conn.cursor()
    if not cur.execute(valid_users, [follower, followinguser]).fetchone()[0]:
        return jsonify({"error": "User does not exist"}), 400
    if cur.execute(blocked, [follower, followinguser]).fetchone()[0]:
        return jsonify({"error": "Cannot follow blocked user"}), 400
    if cur.execute(already_follows, [follower, followinguser]).fetchone()[0]:
        return jsonify({"error": "Already following user"}), 400
    with _conn:
        cur.execute(insert, [follower, followinguser, int(time.time())])
    return jsonify({"status": "followed"}), 200

@app.route('/unfollow/<followinguser>', methods=['POST'])
@jwt_required()
def unfollowUser(followinguser):
    follower = get_jwt_identity()
    if follower == followinguser:
        return jsonify({"error": "User may not unfollow self"}), 400
    valid_users = """SELECT (SELECT EXISTS (SELECT * FROM user WHERE username = ?))
            AND (SELECT EXISTS (SELECT * FROM user WHERE username = ?))"""
    already_follows = "SELECT EXISTS (SELECT * FROM follows WHERE follower = ? AND followinguser = ?)"
    delete = "DELETE FROM follows WHERE follower = ? AND followinguser = ?"
    cur = _conn.cursor()
    if not cur.execute(valid_users, [follower, followinguser]).fetchone()[0]:
        return jsonify({"error": "User does not exist"}), 400
    if not cur.execute(already_follows, [follower, followinguser]).fetchone()[0]:
        return jsonify({"error": "Not following user"}), 400
    with _conn:
        cur.execute(delete, [follower, followinguser])
    return jsonify({"status": "unfollowed"}), 200

@app.route('/block/<blocking>', methods=['POST'])
@jwt_required()
def blockUser(blocking):
    blocker = get_jwt_identity()
    if blocker == blocking:
        return jsonify({"error": "User may not block self"}), 400
    valid_users = """SELECT (SELECT EXISTS (SELECT * FROM user WHERE username = ?))
            AND (SELECT EXISTS (SELECT * FROM user WHERE username = ?))"""
    already_blocks = "SELECT EXISTS (SELECT * FROM block WHERE blocker = ? AND blocking = ?)"
    delete = "DELETE FROM follows WHERE follower = ? AND followinguser = ?"
    insert = "INSERT INTO block(blocker, blocking, blocktime) VALUES(?, ?, ?)"
    cur = _conn.cursor()
    if not cur.execute(valid_users, [blocker, blocking]).fetchone()[0]:
        return jsonify({"error": "User does not exist"}), 400
    if cur.execute(already_blocks, [blocker, blocking]).fetchone()[0]:
        return jsonify({"error": "Already blocking user"}), 400
    with _conn:
        cur.execute(delete, [blocker, blocking])
        cur.execute(insert, [blocker, blocking, int(time.time())])
    return jsonify({"status": "blocked"}), 200

@app.route('/unblock/<blocking>', methods=['POST'])
@jwt_required()
def unblockUser(blocking):
    blocker = get_jwt_identity()
    if blocker == blocking:
        return jsonify({"error": "User may not unblock self"}), 400
    valid_users = """SELECT (SELECT EXISTS (SELECT * FROM user WHERE username = ?))
            AND (SELECT EXISTS (SELECT * FROM user WHERE username = ?))"""
    already_blocks = "SELECT EXISTS (SELECT * FROM block WHERE blocker = ? AND blocking = ?)"
    delete = "DELETE FROM block WHERE blocker = ? AND blocking = ?"
    cur = _conn.cursor()
    if not cur.execute(valid_users, [blocker, blocking]).fetchone()[0]:
        return jsonify({"error": "User does not exist"}), 400
    if not cur.execute(already_blocks, [blocker, blocking]).fetchone()[0]:
        return jsonify({"error": "Not blocking user"}), 400
    with _conn:
        cur.execute(delete, [blocker, blocking])
    return jsonify({"status": "unblocked"}), 200

if __name__ == '__main__':
    app.run(host="0.0.0.0", port=5000)
