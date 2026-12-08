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

@app.route('/currentUser', methods=['GET'])
@jwt_required()
def currentUser():
    return jsonify({"username": get_jwt_identity()}), 200

# TODO update this to be more like the OtherUser.jsx
@app.route('/inspectForum/<int:forumthreadid>', methods=['GET'])
def inspectForum(forumthreadid):
    cur = _conn.cursor()
    response = jsonify({'none': 'todo'})
    return response

def escape_like_keyword(kw):
    if not kw:
        return ""
    escaped = (
        kw.replace("\\", "\\\\")
          .replace("%", "\\%")
          .replace("_", "\\_")
    )
    return escaped

# Function that takes a list of searchable fields and creates
# named parameters to be put into an SQL statement.
# Designed for SQL statements that get a list of items based on
# whether specific fields are text matches.
# Search functions are also used in cases of listing with no condition
def build_search_parameters(args, searchable_fields, page_size=10):
    offset_raw = args.get('offset', '0')
    try:
        offset = max(0, int(offset_raw))
    except ValueError:
        offset = 0

    params = {
        "fetch_limit": page_size + 1,
        "offset": offset,
    }

    for field in searchable_fields:
        raw_val = args.get(field, '')
        is_strict = args.get(f"strict{field}", '') == 'true'
        escaped = escape_like_keyword(raw_val)
        if is_strict:
            pattern = escaped
        elif escaped == '':
            pattern = '%'
        else:
            pattern = f"%{escaped}%"

        params[f"{field}_pattern"] = pattern

    return params

# For the user-facing general search function
@app.route('/searchPublicTupleData', methods=['GET'])
@jwt_required()
def searchPublicTupleData():
    cur = _conn.cursor()

    offset_raw = request.args.get('offset', '0')
    try:
        offset = max(0, int(offset_raw))
    except ValueError:
        offset = 0

    raw_keywords = [request.args.get(f"kw{i}", "") for i in range(5)]

    params = {
        "fetch_limit": 11,
        "offset": offset,
    }
    for i, kw in enumerate(raw_keywords):
        params[f"kw{i}_active"] = 1 if kw != "" else 0
        params[f"kw{i}_pat"] = f"%{escape_like_keyword(kw)}%"
        params[f"kw{i}_len"] = len(kw) if kw != "" else 0

    query = """
        WITH scored AS (
            SELECT
                rel,
                id1,
                id2,
                data,
                (
                    CASE WHEN :kw0_active = 1 AND data LIKE :kw0_pat ESCAPE '\\' THEN 1 ELSE 0 END +
                    CASE WHEN :kw1_active = 1 AND data LIKE :kw1_pat ESCAPE '\\' THEN 1 ELSE 0 END +
                    CASE WHEN :kw2_active = 1 AND data LIKE :kw2_pat ESCAPE '\\' THEN 1 ELSE 0 END +
                    CASE WHEN :kw3_active = 1 AND data LIKE :kw3_pat ESCAPE '\\' THEN 1 ELSE 0 END +
                    CASE WHEN :kw4_active = 1 AND data LIKE :kw4_pat ESCAPE '\\' THEN 1 ELSE 0 END
                ) AS match_count,
                (
                    CASE WHEN :kw0_active = 1 AND data LIKE :kw0_pat ESCAPE '\\' THEN :kw0_len ELSE 0 END +
                    CASE WHEN :kw1_active = 1 AND data LIKE :kw1_pat ESCAPE '\\' THEN :kw1_len ELSE 0 END +
                    CASE WHEN :kw2_active = 1 AND data LIKE :kw2_pat ESCAPE '\\' THEN :kw2_len ELSE 0 END +
                    CASE WHEN :kw3_active = 1 AND data LIKE :kw3_pat ESCAPE '\\' THEN :kw3_len ELSE 0 END +
                    CASE WHEN :kw4_active = 1 AND data LIKE :kw4_pat ESCAPE '\\' THEN :kw4_len ELSE 0 END
                ) AS matched_chars
            FROM PublicTupleData
        )
        SELECT rel, id1, id2
        FROM scored
        WHERE (
            :kw0_active + :kw1_active + :kw2_active + :kw3_active + :kw4_active = 0
            OR match_count > 0
        )
        ORDER BY match_count DESC, matched_chars DESC, LENGTH(data) ASC, rel ASC, id1 ASC, id2 ASC
        LIMIT :fetch_limit OFFSET :offset
    """

    rows = cur.execute(query, params).fetchall()
    has_next = len(rows) > 10
    page_rows = rows[:10]

    results = [
        {
            "rel": row[0],
            "id1": row[1],
            "id2": row[2],
        }
        for row in page_rows
    ]

    return jsonify({
        "last": not has_next,
        "results": results,
    }), 200
# Return list of vertexes by people someone follows
@app.route('/getFollowingVertex', methods=['GET'])
@jwt_required()
def returnFollowingVertex():
    cur = _conn.cursor()
    params = build_search_parameters(request.args, [], page_size=50)
    params["username"] = get_jwt_identity()

    query = """
    SELECT V.vertexname AS 'vertexname', count(*) AS 'count'
    FROM favorites F
    JOIN vertex V ON V.vertexid = F.vertexid
    WHERE F.username IN (
        SELECT O.followinguser
        FROM follows O
        WHERE O.follower = :username
    )
    GROUP BY V.vertexid
    ORDER BY count(*) DESC, V.Vertexname DESC
    LIMIT :fetch_limit OFFSET :offset
    """

    rows = cur.execute(query, params).fetchall()
    has_next = len(rows) > 50
    page_rows = rows[:50]

    messages = [
        {
                "vertexname": row[0],
                "count": row[1]
        }
        for row in page_rows
    ]
    
    return jsonify({
        "last": not has_next,
        "results": messages,
    }), 200

# Return list of vertexes by someone's followers
@app.route('/getFollowerVertex', methods=['GET'])
@jwt_required()
def returnFollowerVertex():
    cur = _conn.cursor()
    params = build_search_parameters(request.args, [], page_size=50)
    params["username"] = get_jwt_identity()

    query = """
    SELECT V.vertexname AS 'vertexname', count(*) AS 'count'
    FROM favorites F
    JOIN vertex V ON V.vertexid = F.vertexid
    WHERE F.username IN (
        SELECT O.follower
        FROM follows O
        WHERE O.followinguser = :username
    )
    GROUP BY V.vertexid
    ORDER BY count(*) DESC, V.Vertexname DESC
    LIMIT :fetch_limit OFFSET :offset
    """

    rows = cur.execute(query, params).fetchall()
    has_next = len(rows) > 50
    page_rows = rows[:50]

    messages = [
        {
                "vertexname": row[0],
                "count": row[1]
        }
        for row in page_rows
    ]
    
    return jsonify({
        "last": not has_next,
        "results": messages,
    }), 200



# Return list of messages from a forum
@app.route('/getMessage/<forumID>', methods=['GET'])
@jwt_required()
def searchMessage(forumID):
    cur = _conn.cursor()
    params = build_search_parameters(request.args, [], page_size=50)
    params["forumID"] = forumID
    params["username"] = get_jwt_identity()

    query = """
        SELECT M.poster AS poster, M.content AS content, M.posttime AS posttime, count(L.messageid) AS likeCount, M.messageid AS messageid
        FROM message M
        LEFT JOIN likes L ON L.messageid = M.messageid
        WHERE M.forumthreadid = :forumID
        GROUP BY M.messageid
        ORDER BY M.posttime DESC
        LIMIT :fetch_limit OFFSET :offset
    """
    userLiked = """
    SELECT L.messageid
    FROM likes L
    JOIN message M ON L.messageid = M.messageid
    WHERE L.username = :username AND M.forumthreadid = :forumID
    """

    rows = cur.execute(query, params).fetchall()
    liked = {r[0] for r in cur.execute(userLiked, params).fetchall()}
    has_next = len(rows) > 50
    page_rows = rows[:50]

    messages = [
        {
            "id": row[4],
            "poster": row[0],
            "content": row[1],
            "posttime": formatTime(row[2]),
            "likeCount": row[3],
            "viewerLiked": row[4] in liked
        }
        for row in page_rows
    ]

    return jsonify({
        "last": not has_next,
        "results": messages,
    }), 200

# Currently unused because forumlist is searched, here as an example
@app.route('/searchForums', methods=['GET'])
@jwt_required()
def searchForums():
    cur = _conn.cursor()

    params = build_search_parameters(
        request.args,
        ['forumthreadname', 'originalposter'],
        page_size=10,
    )

    query = """
        WITH matched_forums AS (
            SELECT forumthreadid, forumthreadname, originalposter, createtime, internallinkid
            FROM forumthread
            WHERE forumthreadname LIKE :forumthreadname_pattern ESCAPE '\\'
              AND originalposter LIKE :originalposter_pattern ESCAPE '\\'
            ORDER BY createtime DESC, forumthreadid DESC
            LIMIT :fetch_limit OFFSET :offset
        )
        SELECT forumthreadid, forumthreadname, originalposter, createtime, internallinkid
        FROM matched_forums
    """

    rows = cur.execute(query, params).fetchall()
    has_next = len(rows) > 10
    page_rows = rows[:10]

    forums = [
        {
            "forumthreadid": row[0],
            "forumthreadname": row[1],
            "originalposter": row[2],
            "createtime": formatTime(row[3]),
            "internallinkid": row[4],
        }
        for row in page_rows
    ]

    return jsonify({
        "last": not has_next,
        "results": forums,
    }), 200

@app.route('/searchForumList', methods=['GET'])
@jwt_required()
def searchForumList():
    cur = _conn.cursor()
    params = build_search_parameters(request.args, [], page_size=10)

    query = """
        WITH matched_forums AS (
            SELECT
                forumthreadid,
                forumthreadname,
                users,
                last_message,
                createtime,
                last_post_time
            FROM forumlist
            ORDER BY COALESCE(last_post_time, createtime) DESC, forumthreadid DESC
            LIMIT :fetch_limit OFFSET :offset
        )
        SELECT
            forumthreadid,
            forumthreadname,
            users,
            last_message,
            createtime,
            last_post_time
        FROM matched_forums
    """

    rows = cur.execute(query, params).fetchall()
    has_next = len(rows) > 10
    page_rows = rows[:10]

    forums = [
        {
            "id": row[0],
            "forumName": row[1],
            "users": row[2],
            "lastMessage": row[3] or "(No messages)",
            "createdAt": formatTime(row[4]),
            "lastPostTime": formatTime(row[5])
        }
        for row in page_rows
    ]

    return jsonify({
        "last": not has_next,
        "results": forums,
    }), 200

@app.route('/searchFollows', methods=['GET'])
@jwt_required()
def searchFollows():
    cur = _conn.cursor()
    params = build_search_parameters(
        request.args,
        ['follower', 'followinguser'],
        page_size=10,
    )

    query = """
        WITH matched_follows AS (
            SELECT follower, followinguser, followtime
            FROM follows
            WHERE follower LIKE :follower_pattern ESCAPE '\\'
            AND followinguser LIKE :followinguser_pattern ESCAPE '\\'
            ORDER BY followtime DESC, follower ASC, followinguser ASC
            LIMIT :fetch_limit OFFSET :offset
        )
        SELECT M.follower, M.followinguser, M.followtime, EXISTS (
            SELECT * 
            FROM follows f
            WHERE f.follower = m.followinguser AND f.followinguser = M.follower

        ) AS followback
        FROM matched_follows M
    """

    rows = cur.execute(query, params).fetchall()
    has_next = len(rows) > 10
    page_rows = rows[:10]

    results = [
        {
            "follower": row[0],
            "followinguser": row[1],
            "followtime": formatTime(row[2]),
            "followback": bool(row[3])
        }
        for row in page_rows
    ]

    return jsonify({
        "last": not has_next,
        "results": results,
    }), 200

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

@app.route('/like/<int:messageId>', methods=['POST'])
@jwt_required()
def likeMessage(messageId):
    follower = get_jwt_identity()
    #Will allow someone to like their own messages, idc
    likeMessage = """
    INSERT OR IGNORE INTO likes(username, messageid, liketime) VALUES(?, ?, ?)
    """
    cur = _conn.cursor()
    with _conn:
        cur.execute(likeMessage, [follower, messageId, int(time.time())])
    return jsonify({"status": "liked"}), 200

@app.route('/unlike/<int:messageId>', methods=['POST'])
@jwt_required()
def unlikeMessage(messageId):
    follower = get_jwt_identity()
    unlikeMessage = """
    DELETE FROM likes WHERE username = ? AND messageid = ?
    """
    cur = _conn.cursor()
    with _conn:
        cur.execute(unlikeMessage, [follower, messageId])
    return jsonify({"status": "unliked"}), 200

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

# TODO: Organize this stuff better
# Put initialization stuff into a file, search stuff into a file,
# state change endpoints into a file
if __name__ == '__main__':
    cur = _conn.cursor()
    cur.execute("DROP VIEW IF EXISTS forumlist")
    cur.execute("""
    CREATE VIEW forumlist AS
    SELECT
        ft.forumthreadid AS forumthreadid,
        ft.forumthreadname AS forumthreadname,
        COUNT(DISTINCT m.poster) AS users,
        (SELECT m2.content
            FROM message m2
            WHERE m2.forumthreadid = ft.forumthreadid
            ORDER BY m2.posttime DESC, m2.messageid DESC
            LIMIT 1) AS last_message,
        ft.createtime AS createtime,
        MAX(m.posttime) AS last_post_time
    FROM forumthread ft
    LEFT JOIN message m ON m.forumthreadid = ft.forumthreadid
    GROUP BY ft.forumthreadid, ft.forumthreadname, ft.createtime
    ORDER BY COALESCE(MAX(m.posttime), ft.createtime) DESC, ft.createtime DESC, ft.forumthreadid DESC
    """)
    cur.execute("DROP VIEW IF EXISTS PublicTupleData")
    cur.execute("""
    CREATE VIEW PublicTupleData AS
    SELECT 'forumthread' AS rel,
           CAST(forumthreadid AS TEXT) AS id1,
           CAST(forumthreadname AS TEXT) AS id2,
           'forumthreadid:' || forumthreadid || ';forumthreadname:' || forumthreadname || ';originalposter:' || originalposter || ';internallinkid:' || internallinkid || ';' AS data
    FROM forumthread
    UNION ALL
    SELECT 'message' AS rel,
           CAST(messageid AS TEXT) AS id1,
           CAST(poster AS TEXT) AS id2,
           'messageid:' || messageid || ';forumthreadid:' || forumthreadid || ';content:' || content || ';poster:' || poster || ';' AS data
    FROM message
    UNION ALL
    SELECT 'follows' AS rel,
           CAST(follower AS TEXT) AS id1,
           CAST(followinguser AS TEXT) AS id2,
           'follower:' || follower || ';followinguser:' || followinguser || ';' AS data
    FROM follows
    UNION ALL
    SELECT 'likes' AS rel,
           CAST(username AS TEXT) AS id1,
           CAST(messageid AS TEXT) AS id2,
           'username:' || username || ';messageid:' || messageid || ';' AS data
    FROM likes
    UNION ALL
    SELECT 'favorites' AS rel,
           CAST(username AS TEXT) AS id1,
           CAST(vertexid AS TEXT) AS id2,
           'username:' || username || ';vertexid:' || vertexid || ';' AS data
    FROM favorites
    UNION ALL
    SELECT 'vertexcanon' AS rel,
           CAST(vertexcanonid AS TEXT) AS id1,
           CAST(vertexcanonname AS TEXT) AS id2,
           'vertexcanonid:' || vertexcanonid || ';vertexcanonname:' || vertexcanonname || ';creator:' || creator || ';' AS data
    FROM vertexcanon
    UNION ALL
    SELECT 'vertex' AS rel,
           CAST(vertexid AS TEXT) AS id1,
           CAST(vertexname AS TEXT) AS id2,
           'vertexid:' || vertexid || ';vertexcanonid:' || vertexcanonid || ';vertexname:' || vertexname || ';cataloguer:' || cataloguer || ';metadata:' || COALESCE(metadata, 'null') || ';content:' || COALESCE(content, 'null') || ';' AS data
    FROM vertex
    UNION ALL
    SELECT 'arccanon' AS rel,
           CAST(arccanonid AS TEXT) AS id1,
           CAST(arccanonname AS TEXT) AS id2,
           'arccanonid:' || arccanonid || ';arccanonname:' || arccanonname || ';creator:' || creator || ';' AS data
    FROM arccanon
    UNION ALL
    SELECT 'arc' AS rel,
           CAST(arcid AS TEXT) AS id1,
           CAST(arcname AS TEXT) AS id2,
           'arcid:' || arcid || ';arccanonid:' || arccanonid || ';arcname:' || arcname || ';arcdescription:' || arcdescription || ';creator:' || creator || ';' AS data
    FROM arc
    UNION ALL
    SELECT 'internallink' AS rel,
           CAST(internallinkid AS TEXT) AS id1,
           CAST(creator AS TEXT) AS id2,
           'internallinkid:' || internallinkid || ';arcid:' || arcid || ';fromvertexid:' || fromvertexid || ';tovertexid:' || tovertexid || ';creator:' || creator || ';' AS data
    FROM internallink""")
    _conn.commit()
    app.run(host="0.0.0.0", port=5000)
