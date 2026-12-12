import random
import sqlite3
from sqlite3 import Error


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

def randomize_message(conn):
    read_cur = conn.cursor()
    write_cur = conn.cursor()
    rows = read_cur.execute("SELECT messageid FROM message ORDER BY messageid")
    for (key,) in read_cur:
        write_cur.execute("UPDATE message SET content = ? WHERE messageid = ?", [random_phrase(), key])

def randomize_vertex(conn):
    read_cur = conn.cursor()
    write_cur = conn.cursor()
    rows = read_cur.execute("SELECT vertexid FROM vertex ORDER BY vertexid")
    for (key,) in read_cur:
        write_cur.execute("UPDATE vertex SET content = ? WHERE vertexid = ?", [random_phrase(), key])

def randomize_arc(conn):
    read_cur = conn.cursor()
    write_cur = conn.cursor()
    rows = read_cur.execute("SELECT arcid FROM arc ORDER BY arcid")
    for (key,) in read_cur:
        write_cur.execute("UPDATE arc SET arcdescription = ? WHERE arcid = ?", [random_phrase(), key])

random_words = ["good", "new", "first", "last", "long", "great", "little", "own", "other", "old", "right", "big", "high", "different", "small", "large", "next", "early", "young", "important", "few", "public", "bad", "same", "able", "happy", "sure", "clear", "hard", "whole", "low", "strong", "free", "true", "full", "special", "easy", "human", "local", "late", "short", "single", "simple", "recent", "wrong", "main", "current", "useful", "popular", "serious", "common", "likely", "ready", "private", "fine", "real", "open", "legal", "cold", "hot", "dead", "central", "safe", "nice", "dark", "bright", "left", "modern", "poor", "rich", "light", "various", "close", "clean", "strong", "busy", "quiet", "familiar", "foreign", "excellent", "difficult", "similar", "expensive", "wide", "narrow", "deep", "flat", "mental", "physical", "smart", "interesting", "boring", "funny", "lucky", "angry", "calm", "honest", "friendly", "helpful", "healthy"]
def random_phrase(n=10):
    return " ".join(random.choice(random_words) for i in range(n))

def main():
    random.seed(111)
    # Arbitrarily chose 100 adjectives

    database = r"Checkpoint3-dbase.sqlite3"

    # create a database connection
    conn = openConnection(database)
    with conn:
        cur = conn.cursor()
        randomize_message(conn)
        randomize_vertex(conn)
        randomize_arc(conn)
        conn.commit()

    closeConnection(conn, database)


if __name__ == '__main__':
    main()
