from flask import Flask, jsonify, request, redirect, send_from_directory
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import set_access_cookies, create_access_token, JWTManager, jwt_required, get_jwt_identity, unset_jwt_cookies, decode_token
from flask_cors import CORS
from flask_admin import Admin
from flask_admin.contrib.sqla import ModelView #viewclass for sqlaclhemy
from flask_admin.base import MenuLink
from dotenv import load_dotenv
from flask_bcrypt import Bcrypt
import os
from flask_socketio import SocketIO, join_room, leave_room, send, emit
import random, string

# copied from cse 108 project, these are the ones we used
#pip install flask-jwt-extended
#pip install flask-cors
#pip install python-dotenv
#pip install flask_sqlalchemy
#pip install flask_bcrypt
#pip install flask-socketio
#pip install gevent
#pip install simple-websocket

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///example.sqlite"
db = SQLAlchemy(app)
CORS(app, supports_credentials=True, origins=["http://localhost:5173"])

admin = Admin(app, name="User Info Admin")
#Key will be utilized from .env file
load_dotenv()
app.config["SECRET_KEY"] = os.getenv("REGULAR_SECRET") #our internal Flask-Admin secret key, we need both or else it throws a runtime error when we try to create users and likely more
app.config["JWT_SECRET_KEY"] = os.getenv("JWT_SECRET") # store in secrets manager
app.config["JWT_TOKEN_LOCATION"] = ["cookies"]
app.config["JWT_COOKIE_SECURE"] = False # True in production
app.config["JWT_COOKIE_CSRF_PROTECT"] = True
jwt = JWTManager(app)

def formatTime(theTime):
    if theTime is None:
        return 'TBD'
    return theTime.strftime("%Y/%M/%D")

#Login to the website
@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    user = User.query.filter_by(username=username).first()
    if user == None or user.password != password:
        access_token = create_access_token(identity=str(user.id))
        response = jsonify({'access_token': access_token, 'userType': 'student'})
        set_access_cookies(response, access_token)
        return response

#Logout of the website
@app.route('/logOut', methods=['GET', 'POST'])
def logout():
    response = redirect('http://localhost:5173/')
    unset_jwt_cookies(response)
    return response

#Return list of users a user follows
@app.route('/listFollowing', methods=['GET'])
@jwt_required()
def listFollowerList():
    userId = get_jwt_identity()
    following = follows.query.filter_by(follower=userId).all()

    listReturn = []
    for userF in following:
        listReturn.append({
            'user': userF.user,
            'timestamp': f"{formatTime(userF.followtime)}"

        })

    return jsonify(listReturn)

#Return list of followers of a user
@app.route('/listFollower', methods=['GET'])
@jwt_required()
def listFollowerList():
    userId = get_jwt_identity()
    follower = follows.query.filter_by(following=userId).all()

    listReturn = []
    for userF in follower:
        listReturn.append({
            'user': userF.user,
            'timestamp': f"{formatTime(userF.followtime)}"

        })

    return jsonify(listReturn)

#Return list of blocked users
@app.route('/block', methods=['GET'])
@jwt_required()
def listFollowerList():
    userId = get_jwt_identity()
    follower = block.query.filter_by(blocker=userId).all()

    listReturn = []
    for userF in follower:
        listReturn.append({
            'user': userF.blocking,
            'timestamp': f"{formatTime(userF.blocktime)}"

        })

    return jsonify(listReturn)
