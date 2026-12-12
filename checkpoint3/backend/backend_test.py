# This file was made to test queries and modifications of the database
# before the frontend of the app was implemented.
# It continues to be useful now that the frontend is implemented
# because it allows for programmatic testing as opposed to the manual
# testing that is more naturally done with the frontend.

import sqlite3
from sqlite3 import Error
import time

# Identity function here to facilitate easier conversion to endpoint code
def jsonify(obj):
    return obj

# There are several functions that simply create the various entities
# Validation is done in Python, but the program fails gracefully
# in case there is an unexpected error.
# The names are prefixed with create_ and end with the name of the relation
# The order of the arguments mostly, but does not exactly follow the order
# of the attributes as defined in the schema file (unchanged from Checkpoint 2)
def create_user(username, password):
    if "/" in username: # Could add unicode check, other invalid chars
        return jsonify({"error": "Username cannot contain '/'"}), 400
    if len(username) < 1 or len(username) > 20 or len(password) < 1 or len(password) > 20:
        return jsonify({"error": "Username and password must be 1-20 characters"}), 400
    query = "SELECT EXISTS (SELECT * FROM user WHERE username = ?)"
    insert = "INSERT INTO user(username, password, jointime) VALUES(?, ?, ?)"
    cur = _conn.cursor()
    if cur.execute(query, [username]).fetchone()[0]:
        return jsonify({"error": "Username already taken"}), 409
    # otherwise success
    cur.execute(insert, [username, password, int(time.time())])

def create_forumthread(forumthreadname, originalposter, internallinkid):
    if len(forumthreadname) < 1 or len(forumthreadname) > 40:
        return jsonify({"error": "Forum thread name must be 1-40 characters"}), 400
    # In a real application jwt would be used to verify identity
    valid_user = "SELECT EXISTS (SELECT * FROM user WHERE username = ?)"
    valid_internallink = "SELECT EXISTS (SELECT * FROM internallink WHERE internallinkid = ?)"
    insert = """INSERT INTO forumthread(forumthreadid,
            forumthreadname, originalposter, createtime, internallinkid)
            VALUES(1 + (SELECT MAX(forumthreadid) FROM forumthread), ?, ?, ?, ?)"""
    cur = _conn.cursor()
    if not cur.execute(valid_user, [originalposter]).fetchone()[0]:
        return jsonify({"error": "User does not exist"}), 400
    if not cur.execute(valid_internallink, [internallinkid]).fetchone()[0]:
        return jsonify({"error": "Internal link does not exist"}), 400
    cur.execute(insert, [forumthreadname, originalposter, int(time.time()), internallinkid])

def create_message(forumthreadid, content, poster):
    if len(content) < 1 or len(content) > 255:
        return jsonify({"error": "Content must be 1-255 characters"}), 400
    valid_forumthread = "SELECT EXISTS (SELECT * FROM forumthread WHERE forumthreadid = ?)"
    valid_user = "SELECT EXISTS (SELECT * FROM user WHERE username = ?)"
    insert = """INSERT INTO message(messageid,
            forumthreadid, content, poster, posttime)
            VALUES(1 + (SELECT MAX(messageid) FROM message), ?, ?, ?, ?)"""
    cur = _conn.cursor()
    if not cur.execute(valid_forumthread, [forumthreadid]).fetchone()[0]:
        return jsonify({"error": "Forum thread does not exist"}), 400
    if not cur.execute(valid_user, [poster]).fetchone()[0]:
        return jsonify({"error": "User does not exist"}), 400
    cur.execute(insert, [forumthreadid, content, poster, int(time.time())])

def create_follows(follower, followinguser):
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
    cur.execute(insert, [follower, followinguser, int(time.time())])

def create_block(blocker, blocking):
    if blocker == blocking:
        return jsonify({"error": "User may not follow self"}), 400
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
    cur.execute(delete, [blocker, blocking])
    cur.execute(insert, [blocker, blocking, int(time.time())])

def create_likes(username, messageid):
    valid_message = "SELECT EXISTS (SELECT * FROM message WHERE messageid = ?)"
    valid_user = "SELECT EXISTS (SELECT * FROM user WHERE username = ?)"
    already_likes = "SELECT EXISTS (SELECT * FROM likes WHERE username = ? AND messageid = ?)"
    insert = "INSERT INTO likes(username, messageid, liketime) VALUES(?, ?, ?)"
    cur = _conn.cursor()
    if not cur.execute(valid_message, [messageid]).fetchone()[0]:
        return jsonify({"error": "Message does not exist"}), 400
    if not cur.execute(valid_user, [username]).fetchone()[0]:
        return jsonify({"error": "User does not exist"}), 400
    if cur.execute(already_likes, [username, messageid]).fetchone()[0]:
        return jsonify({"error": "Already liked message"}), 400
    cur.execute(insert, [username, messageid, int(time.time())])

def create_favorites(username, vertexid):
    valid_vertex = "SELECT EXISTS (SELECT * FROM vertex WHERE vertexid = ?)"
    valid_user = "SELECT EXISTS (SELECT * FROM user WHERE username = ?)"
    already_favorites = "SELECT EXISTS (SELECT * FROM favorites WHERE username = ? AND vertexid = ?)"
    insert = "INSERT INTO favorites(username, vertexid, favoritetime) VALUES(?, ?, ?)"
    cur = _conn.cursor()
    if not cur.execute(valid_vertex, [vertexid]).fetchone()[0]:
        return jsonify({"error": "Vertex does not exist"}), 400
    if not cur.execute(valid_user, [username]).fetchone()[0]:
        return jsonify({"error": "User does not exist"}), 400
    if cur.execute(already_favorites, [username, vertexid]).fetchone()[0]:
        return jsonify({"error": "Already favorited vertex"}), 400
    cur.execute(insert, [username, vertexid, int(time.time())])

def create_vertexcanon(vertexcanonname, creator):
    if len(vertexcanonname) < 1 or len(vertexcanonname) > 255:
        return jsonify({"error": "Vertex canon name must have 1-255 characters"}), 400
    valid_user = "SELECT EXISTS (SELECT * FROM user WHERE username = ?)"
    insert = """INSERT INTO vertexcanon(vertexcanonid, vertexcanonname, creator, createtime)
            VALUES(1 + (SELECT MAX(vertexcanonid) FROM vertexcanon), ?, ?, ?)"""
    cur = _conn.cursor()
    if not cur.execute(valid_user, [creator]).fetchone()[0]:
        return jsonify({"error": "User does not exist"}), 400
    cur.execute(insert, [vertexcanonname, creator, int(time.time())])

# Order of content and metadata different from schema
# I regret the order and nullability in schema, but I won't change it now
def create_vertex(vertexcanonid, vertexname, cataloguer, content="", metadata=""):
    if len(vertexname) < 1 or len(vertexname) > 40:
        return jsonify({"error": "Vertex name must have 1-40 characters"}), 400
    if len(content) > 255:
        return jsonify({"error": "Content may not have more than 255 characters"}), 400
    if len(metadata) > 255:
        return jsonify({"error": "Metadata may not have more than 255 characters"}), 400
    valid_vertexcanon = "SELECT EXISTS (SELECT * FROM vertexcanon WHERE vertexcanonid = ?)"
    valid_user = "SELECT EXISTS (SELECT * FROM user WHERE username = ?)"
    insert = """INSERT INTO vertex(vertexid, vertexcanonid, vertexname, cataloguer, cataloguetime,
            metadata, content) VALUES(1 + (SELECT MAX(vertexid) FROM vertex), ?, ?, ?, ?, ?, ?)"""
    cur = _conn.cursor()
    if not cur.execute(valid_vertexcanon, [vertexcanonid]).fetchone()[0]:
        return jsonify({"error": "Vertex canon does not exist"}), 400
    if not cur.execute(valid_user, [cataloguer]).fetchone()[0]:
        return jsonify({"error": "User does not exist"}), 400
    cur.execute(insert, [vertexcanonid, vertexname, cataloguer, int(time.time()), metadata, content])

def create_arccanon(arccanonname, creator):
    if len(arccanonname) < 1 or len(arccanonname) > 255:
        return jsonify({"error": "Arc canon name must have 1-255 characters"}), 400
    valid_user = "SELECT EXISTS (SELECT * FROM user WHERE username = ?)"
    insert = """INSERT INTO arccanon(arccanonid, arccanonname, creator, createtime)
            VALUES(1 + (SELECT MAX(arccanonid) FROM arccanon), ?, ?, ?)"""
    cur = _conn.cursor()
    if not cur.execute(valid_user, [creator]).fetchone()[0]:
        return jsonify({"error": "User does not exist"}), 400
    cur.execute(insert, [arccanonname, creator, int(time.time())])

# Order changed for similar reasons to create_vertex
def create_arc(arccanonid, arcname, creator, arcdescription=""):
    if len(arcname) < 1 or len(arcname) > 40:
        return jsonify({"error": "Vertex name must have 1-40 characters"}), 400
    if len(arcdescription) > 255:
        return jsonify({"error": "Description may not have more than 255 characters"}), 400
    valid_arccanon = "SELECT EXISTS (SELECT * FROM arccanon WHERE arccanonid = ?)"
    valid_user = "SELECT EXISTS (SELECT * FROM user WHERE username = ?)"
    insert = """INSERT INTO arc(arcid, arccanonid, arcname, arcdescription, creator, createtime)
            VALUES(1 + (SELECT MAX(arcid) FROM arc), ?, ?, ?, ?, ?)"""
    cur = _conn.cursor()
    if not cur.execute(valid_arccanon, [arccanonid]).fetchone()[0]:
        return jsonify({"error": "Arc canon does not exist"}), 400
    if not cur.execute(valid_user, [creator]).fetchone()[0]:
        return jsonify({"error": "User does not exist"}), 400
    cur.execute(insert, [arccanonid, arcname, arcdescription, creator, int(time.time())])

# The openConnection and closeConnection functions are copied from the lab

def openConnection(_dbFile):
    print("++++++++++++++++++++++++++++++++++")
    print("Open database: ", _dbFile)
    conn = None
    try:
        conn = sqlite3.connect(_dbFile)
        print("success")
    except Error as e:
        print(e)
    print("++++++++++++++++++++++++++++++++++")

    return conn

def closeConnection(_conn, _dbFile):
    print("++++++++++++++++++++++++++++++++++")

    print("Close database: ", _dbFile)
    try:
        _conn.close()
        print("success")
    except Error as e:
        print(e)
    print("++++++++++++++++++++++++++++++++++")

# The tests for all the functions are run in this function
# It expects a database file named "db.sqlite"
# This name is used to avoid confusion with the version to be submitted,
# which is Checkpoint3-dbase.sqlite3
# The functions generally return None on success
def main():
    database = r"db.sqlite"

    # create a database connection
    global _conn
    _conn = openConnection(database)
    with _conn:
        print(create_user("user 0", "insecure"))
        print(create_user("uniqueuser", ""))
        print(create_user("uniqueuser", "insecure"))
        print(create_forumthread("weird thread", "uniqueuser", 3))
        print(create_message(4, "Hello forums!", "uniqueuser"))
        print(create_follows("uniqueuser", "user 1"))
        print(create_block("uniqueuser", "user 1"))
        print(create_likes("uniqueuser", 30))
        print(create_favorites("uniqueuser", 11))
        print(create_vertexcanon("uniqueuser's stuff", "uniqueuser"))
        print(create_vertex(7, "uniqueuser musing", "uniqueuser", "This is a short piece of content", "{}"))
        print(create_arccanon("uniqueuser's arcs", "uniqueuser"))
        print(create_arc(7, "uniqueuser inspires", "uniqueuser", "From vertex inspires to vertex"))

    closeConnection(_conn, database)

if __name__ == '__main__':
    main()
