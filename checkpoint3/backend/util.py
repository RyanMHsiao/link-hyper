import sqlite3
from sqlite3 import Error
import time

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

def formatTime(theTime):
    if theTime is None:
        return 'TBD'
    return time.strftime("%Y/%m/%d", time.localtime(theTime))

def escapeLikeKeyword(kw):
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
def buildSearchParameters(args, searchable_fields, page_size=10):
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
        escaped = escapeLikeKeyword(raw_val)
        if is_strict:
            pattern = escaped
        elif escaped == '':
            pattern = '%'
        else:
            pattern = f"%{escaped}%"

        params[f"{field}_pattern"] = pattern

    return params
