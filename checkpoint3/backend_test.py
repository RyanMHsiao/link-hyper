import sqlite3
from sqlite3 import Error

def create_PublicTuple_views(_conn):
    print("++++++++++++++++++++++++++++++++++")
    print("Create PublicTuple views")
    cur = _conn.cursor()

    # PublicTupleKey: path, rel, id1, id2
    # Excludes user (because that table has password) and block
    create_PublicTupleKey = """CREATE VIEW PublicTupleKey AS
            SELECT '/forumthread/' || forumthreadid AS path, 'forumthread' AS rel, forumthreadid AS id1, NULL AS id2 FROM forumthread
            UNION ALL
            SELECT '/message/' || messageid AS path, 'message' AS rel, messageid AS id1, NULL AS id2 FROM message
            UNION ALL
            SELECT '/follows/' || follower || '/' || followinguser AS path, 'follows' AS rel, follower AS id1, followinguser AS id2 FROM follows
            UNION ALL
            SELECT '/likes/' || username || '/' || messageid AS path, 'likes' AS rel, username AS id1, messageid AS id2 FROM likes
            UNION ALL
            SELECT '/favorites/' || username || '/' || vertexid AS path, 'favorites' AS rel, username AS id1, vertexid AS id2 FROM favorites
            UNION ALL
            SELECT '/vertexcanon/' || vertexcanonid AS path, 'vertexcanon' AS rel, vertexcanonid AS id1, NULL AS id2 FROM vertexcanon
            UNION ALL
            SELECT '/vertex/' || vertexid AS path, 'vertex' AS rel, vertexid AS id1, NULL AS id2 FROM vertex
            UNION ALL
            SELECT '/arccanon/' || arccanonid AS path, 'arccanon' AS rel, arccanonid AS id1, NULL AS id2 FROM arccanon
            UNION ALL
            SELECT '/arc/' || arcid AS path, 'arc' AS rel, arcid AS id1, NULL AS id2 FROM arc
            UNION ALL
            SELECT '/internallink/' || internallinkid AS path, 'internallink' AS rel, internallinkid AS id1, NULL AS id2 FROM internallink;
            """
    # PublicTupleSummary: path, summary, epochtime
    # Human-readable text, like what could appear in a notification
    create_PublicTupleSummary = """CREATE VIEW PublicTupleSummary AS
            SELECT '/forumthread/' || f.forumthreadid AS path,
                   'Thread "' || f.forumthreadname || '" by ' || f.originalposter || ' on link (' || v_from.vertexname || ', ' || a.arcname || ', ' || v_to.vertexname || ')' AS summary,
                   f.createtime AS epochtime
            FROM forumthread f
            JOIN internallink il ON f.internallinkid = il.internallinkid
            JOIN arc a ON il.arcid = a.arcid
            JOIN vertex v_from ON il.fromvertexid = v_from.vertexid
            JOIN vertex v_to ON il.tovertexid = v_to.vertexid
            UNION ALL
            SELECT '/message/' || m.messageid AS path,
                   'Message by ' || m.poster || ' in thread "' || f.forumthreadname || '": "' || m.content || '"' AS summary,
                   m.posttime AS epochtime
            FROM message m
            JOIN forumthread f ON m.forumthreadid = f.forumthreadid
            UNION ALL
            SELECT '/follows/' || follower || '/' || followinguser AS path,
                   follower || ' followed ' || followinguser AS summary,
                   followtime AS epochtime
            FROM follows
            UNION ALL
            SELECT '/likes/' || l.username || '/' || l.messageid AS path,
                   l.username || ' liked message "' || SUBSTR(m.content, 1, 30) || '" by ' || m.poster || ' in thread "' || f.forumthreadname || '"' AS summary,
                   l.liketime AS epochtime
            FROM likes l
            JOIN message m ON l.messageid = m.messageid
            JOIN forumthread f ON m.forumthreadid = f.forumthreadid
            UNION ALL
            SELECT '/favorites/' || fav.username || '/' || fav.vertexid AS path,
                   fav.username || ' favorited vertex "' || v.vertexname || '" in canon "' || vc.vertexcanonname || '"' AS summary,
                   fav.favoritetime AS epochtime
            FROM favorites fav
            JOIN vertex v ON fav.vertexid = v.vertexid
            JOIN vertexcanon vc ON v.vertexcanonid = vc.vertexcanonid
            UNION ALL
            SELECT '/vertexcanon/' || vertexcanonid AS path,
                   'Vertex canon "' || vertexcanonname || '" by ' || creator AS summary,
                   createtime AS epochtime
            FROM vertexcanon
            UNION ALL
            SELECT '/vertex/' || v.vertexid AS path,
                   'Vertex "' || v.vertexname || '" catalogued by ' || v.cataloguer || ' in canon "' || vc.vertexcanonname || '"' AS summary,
                   v.cataloguetime AS epochtime
            FROM vertex v
            JOIN vertexcanon vc ON v.vertexcanonid = vc.vertexcanonid
            UNION ALL
            SELECT '/arccanon/' || arccanonid AS path,
                   'Arc canon "' || arccanonname || '" by ' || creator AS summary,
                   createtime AS epochtime
            FROM arccanon
            UNION ALL
            SELECT '/arc/' || a.arcid AS path,
                   'Arc "' || a.arcname || '" (' || a.arcdescription || ') by ' || a.creator || ' in canon "' || ac.arccanonname || '"' AS summary,
                   a.createtime AS epochtime
            FROM arc a
            JOIN arccanon ac ON a.arccanonid = ac.arccanonid
            UNION ALL
            SELECT '/internallink/' || il.internallinkid AS path,
                   'Link by ' || il.creator || ': "' || v_from.vertexname || '", ' || a.arcname || ', "' || v_to.vertexname || '"' AS summary,
                   il.createtime AS epochtime
            FROM internallink il
            JOIN arc a ON il.arcid = a.arcid
            JOIN vertex v_from ON il.fromvertexid = v_from.vertexid
            JOIN vertex v_to ON il.tovertexid = v_to.vertexid;
            """
    # PublicTupleData: path, data
    # data contains all the attributes in a semi-readable but not extractable format
    # Usecase is as a quick display format for any data
    create_PublicTupleData = """CREATE VIEW PublicTupleData AS
            SELECT '/forumthread/' || forumthreadid AS path,
                   '"forumthreadid": ' || forumthreadid || ', "forumthreadname": "' || forumthreadname || '", "originalposter": "' || originalposter || '", "createtime": "' || createtime || '", "internallinkid": ' || internallinkid AS data
            FROM forumthread
            UNION ALL
            SELECT '/message/' || messageid AS path,
                   '"messageid": ' || messageid || ', "forumthreadid": ' || forumthreadid || ', "content": "' || content || '", "poster": "' || poster || '", "posttime": "' || posttime || '"' AS data
            FROM message
            UNION ALL
            SELECT '/follows/' || follower || '/' || followinguser AS path,
                   '"follower": "' || follower || '", "followinguser": "' || followinguser || '", "followtime": "' || followtime || '"' AS data
            FROM follows
            UNION ALL
            SELECT '/likes/' || username || '/' || messageid AS path,
                   '"username": "' || username || '", "messageid": ' || messageid || ', "liketime": "' || liketime || '"' AS data
            FROM likes
            UNION ALL
            SELECT '/favorites/' || username || '/' || vertexid AS path,
                   '"username": "' || username || '", "vertexid": ' || vertexid || ', "favoritetime": "' || favoritetime || '"' AS data
            FROM favorites
            UNION ALL
            SELECT '/vertexcanon/' || vertexcanonid AS path,
                   '"vertexcanonid": ' || vertexcanonid || ', "vertexcanonname": "' || vertexcanonname || '", "creator": "' || creator || '", "createtime": "' || createtime || '"' AS data
            FROM vertexcanon
            UNION ALL
            SELECT '/vertex/' || vertexid AS path,
                   '"vertexid": ' || vertexid || ', "vertexcanonid": ' || vertexcanonid || ', "vertexname": "' || vertexname || '", "cataloguer": "' || cataloguer || '", "cataloguetime": "' || cataloguetime || '", "metadata": ' || COALESCE('"' || metadata || '"', 'null') || ', "content": ' || COALESCE('"' || content || '"', 'null') AS data
            FROM vertex
            UNION ALL
            SELECT '/arccanon/' || arccanonid AS path,
                   '"arccanonid": ' || arccanonid || ', "arccanonname": "' || arccanonname || '", "creator": "' || creator || '", "createtime": "' || createtime || '"' AS data
            FROM arccanon
            UNION ALL
            SELECT '/arc/' || arcid AS path,
                   '"arcid": ' || arcid || ', "arccanonid": ' || arccanonid || ', "arcname": "' || arcname || '", "arcdescription": "' || arcdescription || '", "creator": "' || creator || '", "createtime": "' || createtime || '"' AS data
            FROM arc
            UNION ALL
            SELECT '/internallink/' || internallinkid AS path,
                   '"internallinkid": ' || internallinkid || ', "arcid": ' || arcid || ', "fromvertexid": ' || fromvertexid || ', "tovertexid": ' || tovertexid || ', "creator": "' || creator || '", "createtime": "' || createtime || '"' AS data
            FROM internallink;
            """

    cur.execute(create_PublicTupleKey)
    cur.execute(create_PublicTupleSummary)
    cur.execute(create_PublicTupleData)

    _conn.commit()
    print("++++++++++++++++++++++++++++++++++")

# For testing purposes

def get_PublicTupleKey(_conn, rel, id1, id2=None):
    cur = _conn.cursor()
    query = """SELECT * FROM PublicTupleKey
               WHERE rel = ? AND id1 = ? AND id2 IS ?"""
    return cur.execute(query, [rel, id1, id2]).fetchone()

def get_PublicTupleSummary(_conn, path):
    cur = _conn.cursor()
    query = """SELECT * FROM PublicTupleSummary WHERE path = ?"""
    return cur.execute(query, [path]).fetchone()

def get_PublicTupleData(_conn, path):
    cur = _conn.cursor()
    query = """SELECT * FROM PublicTupleData WHERE path = ?"""
    return cur.execute(query, [path]).fetchone()

# Boilerplate code copied from Lab 9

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

    print("Dropping views:", _dbFile) # Useful for testing
    cur = _conn.cursor()
    cur.execute("DROP VIEW IF EXISTS PublicTupleKey")
    cur.execute("DROP VIEW IF EXISTS PublicTupleSummary")
    cur.execute("DROP VIEW IF EXISTS PublicTupleData")

    print("Close database: ", _dbFile)
    try:
        _conn.close()
        print("success")
    except Error as e:
        print(e)
    print("++++++++++++++++++++++++++++++++++")

def main():
    database = r"db.sqlite"

    # create a database connection
    conn = openConnection(database)
    with conn:
        create_PublicTuple_views(conn)

        # Basic test cases
        test_cases = [
            ("forumthread", 1, None),
            ("message", 1, None),
            ("follows", "user 0", "user 1"), # Doesn't exist, fail gracefully
            ("likes", "user 0", 1),
            ("favorites", "user 0", 1),
            ("vertexcanon", 1, None),
            ("vertex", 1, None),
            ("arccanon", 1, None),
            ("arc", 1, None),
            ("internallink", 1, None),
        ]

        for rel, id1, id2 in test_cases:
            key_row = get_PublicTupleKey(conn, rel, id1, id2)
            print(f"\nKey ({rel}, {id1}, {id2}):", key_row)
            if key_row:
                path = key_row[0]
                print("Summary:", get_PublicTupleSummary(conn, path))
                print("Data:   ", get_PublicTupleData(conn, path))

    closeConnection(conn, database)

if __name__ == '__main__':
    main()
