import sqlite3
db_path = 'c:/Users/junai/Documents/StudyMateAI/studymate.db'
with sqlite3.connect(db_path) as conn:
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = [row[0] for row in cursor.fetchall()]
    print("Tables:", tables)
    
    cursor.execute("PRAGMA table_info(documents)")
    print("documents schema:")
    for col in cursor.fetchall():
        print(dict(col))
        
    cursor.execute("SELECT * FROM documents")
    docs = cursor.fetchall()
    print("Documents count:", len(docs))
    for d in docs:
        print(dict(d))
