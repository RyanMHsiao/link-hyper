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

@app.route('/sendMessage/<int:forumID>', methods=['POST'])
@jwt_required()
def sendMessage(forumID):
    poster = get_jwt_identity()
    data = request.get_json(silent=True) or {}
    content = (data.get('content') or '').strip()

    if len(content) < 1:
        return jsonify({"error": "Message cannot be empty"}), 400

    valid_user = "SELECT EXISTS (SELECT * FROM user WHERE username = ?)"
    valid_forum = "SELECT EXISTS (SELECT * FROM forumthread WHERE forumthreadid = ?)"
    insert = """
        INSERT INTO message(messageid, forumthreadid, content, poster, posttime)
        VALUES(COALESCE((SELECT MAX(messageid) FROM message), 0) + 1, ?, ?, ?, ?)
    """
    cur = _conn.cursor()
    if not cur.execute(valid_user, [poster]).fetchone()[0]:
        return jsonify({"error": "User does not exist"}), 400
    if not cur.execute(valid_forum, [forumID]).fetchone()[0]:
        return jsonify({"error": "Forum does not exist"}), 400
    with _conn:
        cur.execute(insert, [forumID, content, poster, int(time.time())])
    return jsonify({"status": "sent"}), 200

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

@app.route('/searchVertexCanonList', methods=['GET'])
@jwt_required()
def searchVertexCanonList():
    cur = _conn.cursor()
    params = build_search_parameters(request.args, [], page_size=10)

    query = """
        WITH matched_canons AS (
            SELECT
                vertexcanonid,
                vertexcanonname,
                vertexes,
                last_vertex,
                createtime,
                last_catalog_time
            FROM vertexcanonlist
            ORDER BY COALESCE(last_catalog_time, createtime) DESC, createtime DESC, vertexcanonid DESC
            LIMIT :fetch_limit OFFSET :offset
        )
        SELECT
            vertexcanonid,
            vertexcanonname,
            vertexes,
            last_vertex,
            createtime,
            last_catalog_time
        FROM matched_canons
    """

    rows = cur.execute(query, params).fetchall()
    has_next = len(rows) > 10
    page_rows = rows[:10]

    canons = [
        {
            "id": row[0],
            "vertexcanonname": row[1],
            "vertexes": row[2],
            "lastVertex": row[3] or "(No vertexes)",
            "createdAt": formatTime(row[4]),
            "lastCatalogTime": formatTime(row[5]),
        }
        for row in page_rows
    ]

    return jsonify({
        "last": not has_next,
        "results": canons,
    }), 200

@app.route('/searchVertexCanonVertexes/<int:vertexcanonid>', methods=['GET'])
@jwt_required()
def searchVertexCanonVertexes(vertexcanonid):
    cur = _conn.cursor()
    params = build_search_parameters(request.args, [], page_size=10)
    params["vertexcanonid"] = vertexcanonid

    query = """
        WITH matched_vertexes AS (
            SELECT
                vertexid,
                vertexcanonid,
                vertexname,
                cataloguer,
                cataloguetime,
                content
            FROM vertex
            WHERE vertexcanonid = :vertexcanonid
            ORDER BY cataloguetime DESC, vertexid DESC
            LIMIT :fetch_limit OFFSET :offset
        )
        SELECT
            vertexid,
            vertexcanonid,
            vertexname,
            cataloguer,
            cataloguetime,
            content
        FROM matched_vertexes
    """

    rows = cur.execute(query, params).fetchall()
    has_next = len(rows) > 10
    page_rows = rows[:10]

    vertexes = [
        {
            "vertexid": row[0],
            "vertexcanonid": row[1],
            "vertexname": row[2],
            "cataloguer": row[3],
            "cataloguetime": formatTime(row[4]),
            "content": row[5] or "",
        }
        for row in page_rows
    ]

    return jsonify({
        "last": not has_next,
        "results": vertexes,
    }), 200

@app.route('/createVertex/<int:vertexcanonid>', methods=['POST'])
@jwt_required()
def createVertex(vertexcanonid):
    cataloguer = get_jwt_identity()
    data = request.get_json(silent=True) or {}
    vertexname = (data.get('vertexname') or '').strip()
    content = data.get('content', '')

    if len(vertexname) < 1 or len(vertexname) > 40:
        return jsonify({"error": "Vertex name must have 1-40 characters"}), 400
    if len(content) > 255:
        return jsonify({"error": "Content must have at most 255 characters"}), 400

    valid_user = "SELECT EXISTS (SELECT * FROM user WHERE username = ?)"
    valid_canon = "SELECT EXISTS (SELECT * FROM vertexcanon WHERE vertexcanonid = ?)"
    insert = """
        INSERT INTO vertex(vertexid, vertexcanonid, vertexname, cataloguer, cataloguetime, metadata, content)
        VALUES(COALESCE((SELECT MAX(vertexid) FROM vertex), 0) + 1, ?, ?, ?, ?, '', ?)
    """
    cur = _conn.cursor()
    if not cur.execute(valid_user, [cataloguer]).fetchone()[0]:
        return jsonify({"error": "User does not exist"}), 400
    if not cur.execute(valid_canon, [vertexcanonid]).fetchone()[0]:
        return jsonify({"error": "Vertex canon does not exist"}), 400
    with _conn:
        cur.execute(insert, [vertexcanonid, vertexname, cataloguer, int(time.time()), content])
    return jsonify({"status": "created"}), 201

@app.route('/getVertex/<int:vertexid>', methods=['GET'])
@jwt_required()
def getVertex(vertexid):
    username = get_jwt_identity()
    cur = _conn.cursor()

    query = """
        SELECT
            v.vertexid,
            v.vertexcanonid,
            v.vertexname,
            v.cataloguer,
            v.cataloguetime,
            v.content,
            EXISTS (
                SELECT 1
                FROM favorites f
                WHERE f.username = ? AND f.vertexid = v.vertexid
            )
        FROM vertex v
        WHERE v.vertexid = ?
    """
    row = cur.execute(query, [username, vertexid]).fetchone()
    if row is None:
        return jsonify({"error": "Vertex does not exist"}), 404

    return jsonify({
        "vertexid": row[0],
        "vertexcanonid": row[1],
        "vertexname": row[2],
        "cataloguer": row[3],
        "cataloguetime": formatTime(row[4]),
        "content": row[5] or "",
        "isFavorited": bool(row[6]),
    }), 200

@app.route('/favoriteVertex/<int:vertexid>', methods=['POST'])
@jwt_required()
def favoriteVertex(vertexid):
    username = get_jwt_identity()
    valid_user = "SELECT EXISTS (SELECT * FROM user WHERE username = ?)"
    valid_vertex = "SELECT EXISTS (SELECT * FROM vertex WHERE vertexid = ?)"
    already_fav = "SELECT EXISTS (SELECT * FROM favorites WHERE username = ? AND vertexid = ?)"
    insert = "INSERT INTO favorites(username, vertexid, favoritetime) VALUES(?, ?, ?)"
    cur = _conn.cursor()
    if not cur.execute(valid_user, [username]).fetchone()[0]:
        return jsonify({"error": "User does not exist"}), 400
    if not cur.execute(valid_vertex, [vertexid]).fetchone()[0]:
        return jsonify({"error": "Vertex does not exist"}), 400
    if cur.execute(already_fav, [username, vertexid]).fetchone()[0]:
        return jsonify({"error": "Already favorited vertex"}), 400
    with _conn:
        cur.execute(insert, [username, vertexid, int(time.time())])
    return jsonify({"status": "favorited"}), 200

@app.route('/unfavoriteVertex/<int:vertexid>', methods=['POST'])
@jwt_required()
def unfavoriteVertex(vertexid):
    username = get_jwt_identity()
    valid_user = "SELECT EXISTS (SELECT * FROM user WHERE username = ?)"
    already_fav = "SELECT EXISTS (SELECT * FROM favorites WHERE username = ? AND vertexid = ?)"
    delete = "DELETE FROM favorites WHERE username = ? AND vertexid = ?"
    cur = _conn.cursor()
    if not cur.execute(valid_user, [username]).fetchone()[0]:
        return jsonify({"error": "User does not exist"}), 400
    if not cur.execute(already_fav, [username, vertexid]).fetchone()[0]:
        return jsonify({"error": "Not favorited vertex"}), 400
    with _conn:
        cur.execute(delete, [username, vertexid])
    return jsonify({"status": "unfavorited"}), 200

@app.route('/searchReadableInternalLink', methods=['GET'])
@jwt_required()
def searchReadableInternalLink():
    cur = _conn.cursor()
    params = build_search_parameters(
        request.args,
        ['fromvertexid', 'tovertexid'],
        page_size=10,
    )

    query = """
        WITH matched_links AS (
            SELECT
                internallinkid,
                arcid,
                arcname,
                fromvertexid,
                fromvertexname,
                tovertexid,
                tovertexname,
                creator,
                createtime
            FROM ReadableInternalLink
            WHERE fromvertexid LIKE :fromvertexid_pattern ESCAPE '\\'
              AND tovertexid LIKE :tovertexid_pattern ESCAPE '\\'
            ORDER BY createtime DESC, internallinkid DESC
            LIMIT :fetch_limit OFFSET :offset
        )
        SELECT
            internallinkid,
            arcid,
            arcname,
            fromvertexid,
            fromvertexname,
            tovertexid,
            tovertexname,
            creator,
            createtime
        FROM matched_links
    """

    rows = cur.execute(query, params).fetchall()
    has_next = len(rows) > 10
    page_rows = rows[:10]

    links = [
        {
            "internallinkid": row[0],
            "arcid": row[1],
            "arcname": row[2],
            "fromvertexid": row[3],
            "fromvertexname": row[4],
            "tovertexid": row[5],
            "tovertexname": row[6],
            "creator": row[7],
            "createtime": formatTime(row[8]),
        }
        for row in page_rows
    ]

    return jsonify({
        "last": not has_next,
        "results": links,
    }), 200

@app.route('/searchArcCanonList', methods=['GET'])
@jwt_required()
def searchArcCanonList():
    cur = _conn.cursor()
    params = build_search_parameters(request.args, [], page_size=10)

    query = """
        WITH matched_canons AS (
            SELECT
                arccanonid,
                arccanonname,
                arcs,
                last_arc,
                createtime,
                last_arc_time
            FROM arccanonlist
            ORDER BY COALESCE(last_arc_time, createtime) DESC, createtime DESC, arccanonid DESC
            LIMIT :fetch_limit OFFSET :offset
        )
        SELECT
            arccanonid,
            arccanonname,
            arcs,
            last_arc,
            createtime,
            last_arc_time
        FROM matched_canons
    """

    rows = cur.execute(query, params).fetchall()
    has_next = len(rows) > 10
    page_rows = rows[:10]

    canons = [
        {
            "id": row[0],
            "arccanonname": row[1],
            "arcs": row[2],
            "lastArc": row[3] or "(No arcs)",
            "createdAt": formatTime(row[4]),
            "lastArcTime": formatTime(row[5]),
        }
        for row in page_rows
    ]

    return jsonify({
        "last": not has_next,
        "results": canons,
    }), 200

@app.route('/searchArcCanonArcs/<int:arccanonid>', methods=['GET'])
@jwt_required()
def searchArcCanonArcs(arccanonid):
    cur = _conn.cursor()
    params = build_search_parameters(request.args, [], page_size=10)
    params["arccanonid"] = arccanonid

    query = """
        WITH matched_arcs AS (
            SELECT
                arcid,
                arccanonid,
                arcname,
                arcdescription,
                creator,
                createtime
            FROM arc
            WHERE arccanonid = :arccanonid
            ORDER BY createtime DESC, arcid DESC
            LIMIT :fetch_limit OFFSET :offset
        )
        SELECT
            arcid,
            arccanonid,
            arcname,
            arcdescription,
            creator,
            createtime
        FROM matched_arcs
    """

    rows = cur.execute(query, params).fetchall()
    has_next = len(rows) > 10
    page_rows = rows[:10]

    arcs = [
        {
            "arcid": row[0],
            "arccanonid": row[1],
            "arcname": row[2],
            "arcdescription": row[3] or "",
            "creator": row[4],
            "createtime": formatTime(row[5]),
        }
        for row in page_rows
    ]

    return jsonify({
        "last": not has_next,
        "results": arcs,
    }), 200


@app.route('/createArc/<int:arccanonid>', methods=['POST'])
@jwt_required()
def createArc(arccanonid):
    creator = get_jwt_identity()
    data = request.get_json(silent=True) or {}
    arcname = (data.get('arcname') or '').strip()
    arcdescription = (data.get('arcdescription') or '').strip()

    if len(arcname) < 1 or len(arcname) > 40:
        return jsonify({"error": "Arc name must have 1-40 characters"}), 400
    if len(arcdescription) > 255:
        return jsonify({"error": "Arc description must have at most 255 characters"}), 400

    valid_user = "SELECT EXISTS (SELECT * FROM user WHERE username = ?)"
    valid_canon = "SELECT EXISTS (SELECT * FROM arccanon WHERE arccanonid = ?)"
    insert = """
        INSERT INTO arc(arcid, arccanonid, arcname, arcdescription, creator, createtime)
        VALUES(COALESCE((SELECT MAX(arcid) FROM arc), 0) + 1, ?, ?, ?, ?, ?)
    """
    cur = _conn.cursor()
    if not cur.execute(valid_user, [creator]).fetchone()[0]:
        return jsonify({"error": "User does not exist"}), 400
    if not cur.execute(valid_canon, [arccanonid]).fetchone()[0]:
        return jsonify({"error": "Arc canon does not exist"}), 400
    with _conn:
        cur.execute(insert, [arccanonid, arcname, arcdescription, creator, int(time.time())])
    return jsonify({"status": "created"}), 201


@app.route('/getArc/<int:arcid>', methods=['GET'])
@jwt_required()
def getArc(arcid):
    cur = _conn.cursor()
    query = """
        SELECT
            a.arcid,
            a.arccanonid,
            a.arcname,
            a.arcdescription,
            a.creator,
            a.createtime
        FROM arc a
        WHERE a.arcid = ?
    """
    row = cur.execute(query, [arcid]).fetchone()
    if row is None:
        return jsonify({"error": "Arc does not exist"}), 404

    return jsonify({
        "arcid": row[0],
        "arccanonid": row[1],
        "arcname": row[2],
        "arcdescription": row[3] or "",
        "creator": row[4],
        "createtime": formatTime(row[5]),
    }), 200


@app.route('/searchArcInternalLinks/<int:arcid>', methods=['GET'])
@jwt_required()
def searchArcInternalLinks(arcid):
    cur = _conn.cursor()
    params = build_search_parameters(request.args, [], page_size=10)
    params["arcid"] = arcid

    query = """
        WITH matched_links AS (
            SELECT
                internallinkid,
                arcid,
                arcname,
                fromvertexid,
                fromvertexname,
                tovertexid,
                tovertexname,
                creator,
                createtime
            FROM ReadableInternalLink
            WHERE arcid = :arcid
            ORDER BY createtime DESC, internallinkid DESC
            LIMIT :fetch_limit OFFSET :offset
        )
        SELECT
            internallinkid,
            arcid,
            arcname,
            fromvertexid,
            fromvertexname,
            tovertexid,
            tovertexname,
            creator,
            createtime
        FROM matched_links
    """

    rows = cur.execute(query, params).fetchall()
    has_next = len(rows) > 10
    page_rows = rows[:10]

    links = [
        {
            "internallinkid": row[0],
            "arcid": row[1],
            "arcname": row[2],
            "fromvertexid": row[3],
            "fromvertexname": row[4],
            "tovertexid": row[5],
            "tovertexname": row[6],
            "creator": row[7],
            "createtime": formatTime(row[8]),
        }
        for row in page_rows
    ]

    return jsonify({
        "last": not has_next,
        "results": links,
    }), 200


@app.route('/searchReadableFavorites', methods=['GET'])
@jwt_required()
def searchReadableFavorites():
    cur = _conn.cursor()
    params = build_search_parameters(request.args, [], page_size=10)
    params["username"] = get_jwt_identity()

    query = """
        WITH matched_favs AS (
            SELECT
                username,
                vertexid,
                vertexname,
                vertexcanonid,
                cataloguer,
                favoritetime
            FROM ReadableFavorites
            WHERE username = :username
            ORDER BY favoritetime DESC, vertexid DESC
            LIMIT :fetch_limit OFFSET :offset
        )
        SELECT
            username,
            vertexid,
            vertexname,
            vertexcanonid,
            cataloguer,
            favoritetime
        FROM matched_favs
    """

    rows = cur.execute(query, params).fetchall()
    has_next = len(rows) > 10
    page_rows = rows[:10]

    favs = [
        {
            "username": row[0],
            "vertexid": row[1],
            "vertexname": row[2],
            "vertexcanonid": row[3],
            "cataloguer": row[4],
            "favoritetime": formatTime(row[5]),
        }
        for row in page_rows
    ]

    return jsonify({
        "last": not has_next,
        "results": favs,
    }), 200


@app.route('/createInternalLink/<int:arcid>/<int:fromvertexid>/<int:tovertexid>', methods=['POST'])
@jwt_required()
def createInternalLink(arcid, fromvertexid, tovertexid):
    creator = get_jwt_identity()
    valid_user = "SELECT EXISTS (SELECT * FROM user WHERE username = ?)"
    valid_arc = "SELECT EXISTS (SELECT * FROM arc WHERE arcid = ?)"
    valid_from = "SELECT EXISTS (SELECT * FROM vertex WHERE vertexid = ?)"
    valid_to = "SELECT EXISTS (SELECT * FROM vertex WHERE vertexid = ?)"
    insert = """
        INSERT INTO internallink(internallinkid, arcid, fromvertexid, tovertexid, creator, createtime)
        VALUES(COALESCE((SELECT MAX(internallinkid) FROM internallink), 0) + 1, ?, ?, ?, ?, ?)
    """
    cur = _conn.cursor()
    if not cur.execute(valid_user, [creator]).fetchone()[0]:
        return jsonify({"error": "User does not exist"}), 400
    if not cur.execute(valid_arc, [arcid]).fetchone()[0]:
        return jsonify({"error": "Arc does not exist"}), 400
    if not cur.execute(valid_from, [fromvertexid]).fetchone()[0] or not cur.execute(valid_to, [tovertexid]).fetchone()[0]:
        return jsonify({"error": "Vertex does not exist"}), 400
    with _conn:
        cur.execute(insert, [arcid, fromvertexid, tovertexid, creator, int(time.time())])
    return jsonify({"status": "created"}), 201


@app.route('/getReadableInternalLink/<int:internallinkid>', methods=['GET'])
@jwt_required()
def getReadableInternalLink(internallinkid):
    cur = _conn.cursor()
    query = """
        SELECT
            internallinkid,
            arcid,
            arcname,
            fromvertexid,
            fromvertexname,
            tovertexid,
            tovertexname
        FROM ReadableInternalLink
        WHERE internallinkid = ?
    """
    row = cur.execute(query, [internallinkid]).fetchone()
    if row is None:
        return jsonify({"error": "Internal link does not exist"}), 404

    return jsonify({
        "internallinkid": row[0],
        "arcid": row[1],
        "arcname": row[2],
        "fromvertexid": row[3],
        "fromvertexname": row[4],
        "tovertexid": row[5],
        "tovertexname": row[6],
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

@app.route('/createVertexCanon/<vertexcanonname>', methods=['POST'])
@jwt_required()
def createVertexCanon(vertexcanonname):
    creator = get_jwt_identity()
    if len(vertexcanonname) < 1 or len(vertexcanonname) > 255:
        return jsonify({"error": "Vertex canon name must have 1-255 characters"}), 400
    valid_user = "SELECT EXISTS (SELECT * FROM user WHERE username = ?)"
    insert = """INSERT INTO vertexcanon(vertexcanonid, vertexcanonname, creator, createtime)
            VALUES(COALESCE((SELECT MAX(vertexcanonid) FROM vertexcanon), 0) + 1, ?, ?, ?)"""
    cur = _conn.cursor()
    if not cur.execute(valid_user, [creator]).fetchone()[0]:
        return jsonify({"error": "User does not exist"}), 400
    with _conn:
        cur.execute(insert, [vertexcanonname, creator, int(time.time())])
    return jsonify({"status": "created"}), 201

@app.route('/createArcCanon/<arccanonname>', methods=['POST'])
@jwt_required()
def createArcCanon(arccanonname):
    creator = get_jwt_identity()
    if len(arccanonname) < 1 or len(arccanonname) > 255:
        return jsonify({"error": "Arc canon name must have 1-255 characters"}), 400
    valid_user = "SELECT EXISTS (SELECT * FROM user WHERE username = ?)"
    insert = """INSERT INTO arccanon(arccanonid, arccanonname, creator, createtime)
            VALUES(COALESCE((SELECT MAX(arccanonid) FROM arccanon), 0) + 1, ?, ?, ?)"""
    cur = _conn.cursor()
    if not cur.execute(valid_user, [creator]).fetchone()[0]:
        return jsonify({"error": "User does not exist"}), 400
    with _conn:
        cur.execute(insert, [arccanonname, creator, int(time.time())])
    return jsonify({"status": "created"}), 201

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
    cur.execute("DROP VIEW IF EXISTS vertexcanonlist")
    cur.execute("""
    CREATE VIEW vertexcanonlist AS
    SELECT
        vc.vertexcanonid AS vertexcanonid,
        vc.vertexcanonname AS vertexcanonname,
        COUNT(v.vertexid) AS vertexes,
        (
            SELECT v2.vertexname
            FROM vertex v2
            WHERE v2.vertexcanonid = vc.vertexcanonid
            ORDER BY v2.cataloguetime DESC, v2.vertexid DESC
            LIMIT 1
        ) AS last_vertex,
        vc.createtime AS createtime,
        MAX(v.cataloguetime) AS last_catalog_time
    FROM vertexcanon vc
    LEFT JOIN vertex v ON v.vertexcanonid = vc.vertexcanonid
    GROUP BY vc.vertexcanonid, vc.vertexcanonname, vc.createtime""")
    cur.execute("DROP VIEW IF EXISTS arccanonlist")
    cur.execute("""
    CREATE VIEW arccanonlist AS
    SELECT
        ac.arccanonid AS arccanonid,
        ac.arccanonname AS arccanonname,
        COUNT(a.arcid) AS arcs,
        (
            SELECT a2.arcname
            FROM arc a2
            WHERE a2.arccanonid = ac.arccanonid
            ORDER BY a2.createtime DESC, a2.arcid DESC
            LIMIT 1
        ) AS last_arc,
        ac.createtime AS createtime,
        MAX(a.createtime) AS last_arc_time
    FROM arccanon ac
    LEFT JOIN arc a ON a.arccanonid = ac.arccanonid
    GROUP BY ac.arccanonid, ac.arccanonname, ac.createtime""")
    cur.execute("DROP VIEW IF EXISTS ReadableInternalLink")
    cur.execute("""
    CREATE VIEW ReadableInternalLink AS
    SELECT
        il.internallinkid AS internallinkid,
        il.arcid AS arcid,
        a.arcname AS arcname,
        il.fromvertexid AS fromvertexid,
        vf.vertexname AS fromvertexname,
        il.tovertexid AS tovertexid,
        vt.vertexname AS tovertexname,
        il.creator AS creator,
        il.createtime AS createtime
    FROM internallink il
    JOIN arc a ON a.arcid = il.arcid
    JOIN vertex vf ON vf.vertexid = il.fromvertexid
    JOIN vertex vt ON vt.vertexid = il.tovertexid""")
    _conn.commit()
    cur.execute("DROP VIEW IF EXISTS ReadableFavorites")
    cur.execute("""
    CREATE VIEW ReadableFavorites AS
    SELECT
        f.username AS username,
        f.vertexid AS vertexid,
        v.vertexname AS vertexname,
        v.vertexcanonid AS vertexcanonid,
        v.cataloguer AS cataloguer,
        f.favoritetime AS favoritetime
    FROM favorites f
    JOIN vertex v ON v.vertexid = f.vertexid""")
    app.run(host="0.0.0.0", port=5000)
