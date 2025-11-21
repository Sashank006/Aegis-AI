import sqlite3
NEW_HASH = "$2b$12$whFOeNfzjholP5R27WQIN.12V5LjbdzoX0ZiA1PXo1i6iJ5khdRJG"

DB_FILE = "aegis_ai.db"
USER_EMAIL = "worker@cityofchicago.org"

if "PASTE" in NEW_HASH:
    print("❌ ERROR: Please open update_db.py and replace the placeholder with the real hash.")
else:
    try:
        con = sqlite3.connect(DB_FILE)
        cur = con.cursor()
        cur.execute("UPDATE users SET password_hash = ? WHERE email = ?", (NEW_HASH, USER_EMAIL))
        con.commit()
        # Check if any row was actually changed
        if con.total_changes > 0:
            print("✅ Database updated successfully!")
        else:
            print("⚠️  Warning: The user email was not found, so nothing was updated.")
        con.close()
    except Exception as e:
        print(f"An error occurred: {e}")