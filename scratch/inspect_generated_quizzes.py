import sqlite3
db_path = 'c:/Users/junai/Documents/StudyMateAI/studymate.db'
with sqlite3.connect(db_path) as conn:
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM study_materials WHERE material_type='quiz' ORDER BY creation_time DESC LIMIT 5")
    rows = cursor.fetchall()
    print("Found generated quizzes:", len(rows))
    for r in rows:
        print("--- ID:", r['id'], "Created:", r['creation_time'])
        print(r['content'])
        print("="*60)
