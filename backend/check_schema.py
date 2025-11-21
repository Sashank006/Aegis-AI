import sqlite3

DB_FILE = "aegis_ai.db"
TABLE_NAME = "users"

try:
    con = sqlite3.connect(DB_FILE)
    cur = con.cursor()
    cur.execute(f"PRAGMA table_info({TABLE_NAME})")
    columns = cur.fetchall()
    con.close()

    if columns:
        print(f"✅ Columns in '{TABLE_NAME}' table:")
        for col in columns:
            # col[1] is the column name in the result
            print(f"- {col[1]}")
    else:
        print(f"Could not find the '{TABLE_NAME}' table.")

except Exception as e:
    print(f"An error occurred: {e}")