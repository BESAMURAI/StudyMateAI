"""
Database Manager Module
=======================

Manages local database for storing user progress, session data, and study analytics.
Uses SQLite for lightweight local storage.
"""

import sqlite3
import json
import os
from datetime import datetime
from typing import Dict, List, Optional, Tuple

class DatabaseManager:
    """Manages local SQLite database for StudyMate AI"""
    
    def __init__(self, db_path: str = "studymate.db"):
        """Initialize database manager"""
        self.db_path = db_path
        self.init_database()
        print(f"[Database] Initialized database at {self.db_path}")
    
    def init_database(self):
        """Initialize database tables"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Sessions table - track study sessions
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    start_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    end_time TIMESTAMP,
                    duration_minutes INTEGER,
                    documents_processed INTEGER DEFAULT 0,
                    questions_asked INTEGER DEFAULT 0,
                    study_materials_generated INTEGER DEFAULT 0,
                    session_notes TEXT
                )
            """)
            
            # Documents table - track processed documents
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS documents (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    filename TEXT NOT NULL,
                    filepath TEXT,
                    pages INTEGER,
                    word_count INTEGER,
                    processing_method TEXT,
                    upload_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_accessed TIMESTAMP,
                    access_count INTEGER DEFAULT 0,
                    study_score INTEGER DEFAULT 0
                )
            """)
            
            # Questions table - track user questions and AI responses
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS questions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id INTEGER,
                    question TEXT NOT NULL,
                    answer TEXT,
                    response_time_seconds REAL,
                    user_rating INTEGER,  -- 1-5 rating of answer quality
                    question_type TEXT,   -- factual, analytical, etc.
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (session_id) REFERENCES sessions (id)
                )
            """)
            
            # Study materials table - track generated flashcards, quizzes, etc.
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS study_materials (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id INTEGER,
                    material_type TEXT NOT NULL,  -- flashcard, quiz, summary
                    content TEXT NOT NULL,
                    generation_method TEXT,       -- ai, rule-based
                    creation_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_accessed TIMESTAMP,
                    user_rating INTEGER,
                    times_reviewed INTEGER DEFAULT 0,
                    FOREIGN KEY (session_id) REFERENCES sessions (id)
                )
            """)
            
            # User preferences table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS user_preferences (
                    key TEXT PRIMARY KEY,
                    value TEXT,
                    updated_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Study analytics table - track learning patterns
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS study_analytics (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    date TEXT NOT NULL,  -- YYYY-MM-DD format
                    total_study_time INTEGER DEFAULT 0,  -- minutes
                    documents_processed INTEGER DEFAULT 0,
                    questions_asked INTEGER DEFAULT 0,
                    materials_generated INTEGER DEFAULT 0,
                    avg_question_response_time REAL,
                    most_studied_topics TEXT,  -- JSON array
                    difficult_concepts TEXT,   -- JSON array
                    created_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # SRS Flashcards table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS srs_flashcards (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    document_id INTEGER,
                    question TEXT NOT NULL,
                    answer TEXT NOT NULL,
                    repetitions INTEGER DEFAULT 0,
                    interval INTEGER DEFAULT 0,
                    ease_factor REAL DEFAULT 2.5,
                    next_review TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_reviewed TIMESTAMP,
                    creation_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (document_id) REFERENCES documents (id)
                )
            """)
            
            # Quiz History table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS quiz_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    total_questions INTEGER NOT NULL,
                    correct_answers INTEGER NOT NULL,
                    score_percentage REAL NOT NULL
                )
            """)
            
            # Quiz Attempts table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS quiz_attempts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    quiz_history_id INTEGER,
                    question_text TEXT NOT NULL,
                    question_type TEXT NOT NULL,
                    user_answer TEXT,
                    correct_answer TEXT,
                    score REAL,
                    feedback TEXT,
                    FOREIGN KEY (quiz_history_id) REFERENCES quiz_history (id)
                )
            """)
            
            conn.commit()
            print("[Database] Tables initialized successfully")
    
    # Session management
    
    def start_session(self) -> int:
        """Start a new study session"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("INSERT INTO sessions (start_time) VALUES (?)", 
                          (datetime.now(),))
            session_id = cursor.lastrowid
            conn.commit()
            
            print(f"[Database] Started session {session_id}")
            return session_id
    
    def end_session(self, session_id: int, session_notes: str = ""):
        """End a study session"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Get session start time to calculate duration
            cursor.execute("SELECT start_time FROM sessions WHERE id = ?", (session_id,))
            result = cursor.fetchone()
            
            if result:
                start_time = datetime.fromisoformat(result[0])
                end_time = datetime.now()
                duration = int((end_time - start_time).total_seconds() / 60)  # minutes
                
                cursor.execute("""
                    UPDATE sessions 
                    SET end_time = ?, duration_minutes = ?, session_notes = ?
                    WHERE id = ?
                """, (end_time, duration, session_notes, session_id))
                
                conn.commit()
                print(f"[Database] Ended session {session_id} (duration: {duration} minutes)")
    
    def update_session_stats(self, session_id: int, documents: int = 0, 
                           questions: int = 0, materials: int = 0):
        """Update session statistics"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE sessions 
                SET documents_processed = documents_processed + ?,
                    questions_asked = questions_asked + ?,
                    study_materials_generated = study_materials_generated + ?
                WHERE id = ?
            """, (documents, questions, materials, session_id))
            conn.commit()
    
    # Document tracking
    
    def add_document(self, filename: str, filepath: str = "", pages: int = 0,
                    word_count: int = 0, processing_method: str = "") -> int:
        """Add a processed document to the database"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Check if document already exists
            cursor.execute("SELECT id FROM documents WHERE filename = ?", (filename,))
            result = cursor.fetchone()
            
            if result:
                # Update existing document
                doc_id = result[0]
                cursor.execute("""
                    UPDATE documents 
                    SET last_accessed = ?, access_count = access_count + 1
                    WHERE id = ?
                """, (datetime.now(), doc_id))
            else:
                # Add new document
                cursor.execute("""
                    INSERT INTO documents (filename, filepath, pages, word_count, processing_method)
                    VALUES (?, ?, ?, ?, ?)
                """, (filename, filepath, pages, word_count, processing_method))
                doc_id = cursor.lastrowid
            
            conn.commit()
            return doc_id
    
    def get_document_stats(self) -> Dict:
        """Get statistics about processed documents"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT 
                    COUNT(*) as total_docs,
                    SUM(pages) as total_pages,
                    SUM(word_count) as total_words,
                    AVG(access_count) as avg_access,
                    MAX(upload_time) as last_upload
                FROM documents
            """)
            
            result = cursor.fetchone()
            
            if result and result[0] > 0:
                return {
                    "total_documents": result[0],
                    "total_pages": result[1] or 0,
                    "total_words": result[2] or 0,
                    "average_access": round(result[3] or 0, 1),
                    "last_upload": result[4]
                }
            else:
                return {
                    "total_documents": 0,
                    "total_pages": 0,
                    "total_words": 0,
                    "average_access": 0,
                    "last_upload": None
                }
                
    def get_all_documents(self) -> List[Dict]:
        """Get a list of all processed documents with their details and stats"""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id, filename, filepath, pages, word_count, processing_method, upload_time, last_accessed, access_count, study_score
                FROM documents
                ORDER BY upload_time DESC
            """)
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
    
    # Question and answer tracking
    
    def log_question(self, session_id: int, question: str, answer: str,
                    response_time: float = 0, question_type: str = "") -> int:
        """Log a question and answer"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO questions (session_id, question, answer, response_time_seconds, question_type)
                VALUES (?, ?, ?, ?, ?)
            """, (session_id, question, answer, response_time, question_type))
            
            question_id = cursor.lastrowid
            conn.commit()
            return question_id
    
    def rate_answer(self, question_id: int, rating: int):
        """Rate the quality of an AI answer (1-5)"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE questions SET user_rating = ? WHERE id = ?
            """, (rating, question_id))
            conn.commit()
    
    def get_question_stats(self) -> Dict:
        """Get statistics about questions asked"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT 
                    COUNT(*) as total_questions,
                    AVG(response_time_seconds) as avg_response_time,
                    AVG(user_rating) as avg_rating,
                    question_type,
                    COUNT(*) as type_count
                FROM questions 
                WHERE user_rating IS NOT NULL
                GROUP BY question_type
                ORDER BY type_count DESC
            """)
            
            results = cursor.fetchall()
            
            # Overall stats
            cursor.execute("""
                SELECT COUNT(*), AVG(response_time_seconds), AVG(user_rating)
                FROM questions
            """)
            overall = cursor.fetchone()
            
            question_types = []
            if results:
                for row in results:
                    if row[3]:  # question_type is not null
                        question_types.append({
                            "type": row[3],
                            "count": row[4],
                            "avg_rating": round(row[2] or 0, 1)
                        })
            
            return {
                "total_questions": overall[0] or 0,
                "average_response_time": round(overall[1] or 0, 2),
                "average_rating": round(overall[2] or 0, 1),
                "question_types": question_types
            }
    
    # Study materials tracking
    
    def save_study_material(self, session_id: int, material_type: str,
                           content: str, generation_method: str = "") -> int:
        """Save generated study material"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO study_materials (session_id, material_type, content, generation_method)
                VALUES (?, ?, ?, ?)
            """, (session_id, material_type, content, generation_method))
            
            material_id = cursor.lastrowid
            conn.commit()
            return material_id
    
    def get_study_materials(self, material_type: str = None, limit: int = 10) -> List[Dict]:
        """Get saved study materials"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            if material_type:
                cursor.execute("""
                    SELECT id, material_type, content, generation_method, creation_time, user_rating
                    FROM study_materials 
                    WHERE material_type = ?
                    ORDER BY creation_time DESC
                    LIMIT ?
                """, (material_type, limit))
            else:
                cursor.execute("""
                    SELECT id, material_type, content, generation_method, creation_time, user_rating
                    FROM study_materials 
                    ORDER BY creation_time DESC
                    LIMIT ?
                """, (limit,))
            
            results = cursor.fetchall()
            
            materials = []
            for row in results:
                materials.append({
                    "id": row[0],
                    "type": row[1],
                    "content": row[2],
                    "generation_method": row[3],
                    "created": row[4],
                    "rating": row[5]
                })
            
            return materials
    
    def review_study_material(self, material_id: int):
        """Mark a study material as reviewed"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE study_materials 
                SET last_accessed = ?, times_reviewed = times_reviewed + 1
                WHERE id = ?
            """, (datetime.now(), material_id))
            conn.commit()
    
    # Analytics and insights
    
    def update_daily_analytics(self):
        """Update daily study analytics"""
        today = datetime.now().strftime("%Y-%m-%d")
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Get today's session data
            cursor.execute("""
                SELECT 
                    COALESCE(SUM(duration_minutes), 0) as total_time,
                    COALESCE(SUM(documents_processed), 0) as docs,
                    COALESCE(SUM(questions_asked), 0) as questions,
                    COALESCE(SUM(study_materials_generated), 0) as materials
                FROM sessions 
                WHERE DATE(start_time) = ?
            """, (today,))
            
            session_data = cursor.fetchone()
            
            # Get average response time for today
            cursor.execute("""
                SELECT AVG(response_time_seconds)
                FROM questions q
                JOIN sessions s ON q.session_id = s.id
                WHERE DATE(s.start_time) = ?
            """, (today,))
            
            avg_response_time = cursor.fetchone()[0] or 0
            
            # Insert or update today's analytics
            cursor.execute("""
                INSERT OR REPLACE INTO study_analytics 
                (date, total_study_time, documents_processed, questions_asked, 
                 materials_generated, avg_question_response_time)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (today, session_data[0], session_data[1], session_data[2], 
                  session_data[3], avg_response_time))
            
            conn.commit()
    
    def get_analytics_summary(self, days: int = 7) -> Dict:
        """Get analytics summary for the past N days"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT 
                    SUM(total_study_time) as total_time,
                    SUM(documents_processed) as total_docs,
                    SUM(questions_asked) as total_questions,
                    SUM(materials_generated) as total_materials,
                    AVG(avg_question_response_time) as avg_response_time,
                    COUNT(*) as active_days
                FROM study_analytics 
                WHERE date >= date('now', '-{} days')
            """.format(days))
            
            result = cursor.fetchone()
            
            if result and result[0] is not None:
                return {
                    "period_days": days,
                    "total_study_time": result[0] or 0,
                    "documents_processed": result[1] or 0,
                    "questions_asked": result[2] or 0,
                    "materials_generated": result[3] or 0,
                    "avg_response_time": round(result[4] or 0, 2),
                    "active_study_days": result[5] or 0,
                    "avg_daily_time": round((result[0] or 0) / max(result[5], 1), 1)
                }
            else:
                return {
                    "period_days": days,
                    "total_study_time": 0,
                    "documents_processed": 0,
                    "questions_asked": 0,
                    "materials_generated": 0,
                    "avg_response_time": 0,
                    "active_study_days": 0,
                    "avg_daily_time": 0
                }
    
    # User preferences
    
    def set_preference(self, key: str, value: str):
        """Set a user preference"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT OR REPLACE INTO user_preferences (key, value, updated_time)
                VALUES (?, ?, ?)
            """, (key, value, datetime.now()))
            conn.commit()
    
    def get_preference(self, key: str, default: str = None) -> Optional[str]:
        """Get a user preference"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT value FROM user_preferences WHERE key = ?", (key,))
            result = cursor.fetchone()
            
            return result[0] if result else default
    
    # Utility methods
    
    def get_database_info(self) -> Dict:
        """Get information about the database"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Get table sizes
            tables = ['sessions', 'documents', 'questions', 'study_materials', 'study_analytics']
            table_info = {}
            
            for table in tables:
                cursor.execute(f"SELECT COUNT(*) FROM {table}")
                count = cursor.fetchone()[0]
                table_info[table] = count
            
            # Get database file size
            try:
                db_size = os.path.getsize(self.db_path)
                db_size_mb = round(db_size / (1024 * 1024), 2)
            except:
                db_size_mb = 0
            
            return {
                "database_path": self.db_path,
                "database_size_mb": db_size_mb,
                "table_counts": table_info,
                "total_records": sum(table_info.values())
            }
    
    # SRS Flashcards Methods

    def add_srs_flashcard(self, question: str, answer: str, document_id: Optional[int] = None) -> int:
        """Add a flashcard to the Spaced Repetition System (SRS)"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO srs_flashcards (document_id, question, answer, next_review)
                VALUES (?, ?, ?, ?)
            """, (document_id, question, answer, datetime.now()))
            card_id = cursor.lastrowid
            conn.commit()
            return card_id

    def get_due_srs_flashcards(self) -> List[Dict]:
        """Get all SRS flashcards that are due for review"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id, document_id, question, answer, repetitions, interval, ease_factor, next_review, last_reviewed
                FROM srs_flashcards
                WHERE next_review <= ?
                ORDER BY next_review ASC
            """, (datetime.now(),))
            results = cursor.fetchall()
            
            cards = []
            for row in results:
                cards.append({
                    "id": row[0],
                    "document_id": row[1],
                    "question": row[2],
                    "answer": row[3],
                    "repetitions": row[4],
                    "interval": row[5],
                    "ease_factor": row[6],
                    "next_review": row[7],
                    "last_reviewed": row[8]
                })
            return cards

    def get_all_srs_flashcards(self) -> List[Dict]:
        """Get all SRS flashcards"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id, document_id, question, answer, repetitions, interval, ease_factor, next_review, last_reviewed
                FROM srs_flashcards
                ORDER BY creation_time DESC
            """)
            results = cursor.fetchall()
            
            cards = []
            for row in results:
                cards.append({
                    "id": row[0],
                    "document_id": row[1],
                    "question": row[2],
                    "answer": row[3],
                    "repetitions": row[4],
                    "interval": row[5],
                    "ease_factor": row[6],
                    "next_review": row[7],
                    "last_reviewed": row[8]
                })
            return cards

    def update_srs_flashcard(self, card_id: int, rating: int) -> Tuple[int, int]:
        """
        Update SRS flashcard tracking details using the SM-2 algorithm
        
        Rating scale (0-5):
        0: Total blackout, complete failure to recall
        1: Incorrect response; the correct one seemed easy to remember
        2: Incorrect response; where the correct one seemed easy to recall
        3: Correct response recalled with serious difficulty
        4: Correct response after a hesitation
        5: Perfect response
        """
        import datetime as dt
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT repetitions, interval, ease_factor
                FROM srs_flashcards
                WHERE id = ?
            """, (card_id,))
            row = cursor.fetchone()
            if not row:
                return (0, 0)
                
            repetitions, interval, ease_factor = row
            
            # SM-2 calculation
            if rating >= 3:  # Correct response
                if repetitions == 0:
                    new_interval = 1
                elif repetitions == 1:
                    new_interval = 6
                else:
                    new_interval = int(round(interval * ease_factor))
                new_repetitions = repetitions + 1
            else:  # Incorrect response
                new_interval = 1
                new_repetitions = 0
                
            # Update Ease Factor
            new_ease_factor = ease_factor + (0.1 - (5 - rating) * (0.08 + (5 - rating) * 0.02))
            if new_ease_factor < 1.3:
                new_ease_factor = 1.3
                
            now = datetime.now()
            new_next_review = now + dt.timedelta(days=new_interval)
            
            cursor.execute("""
                UPDATE srs_flashcards
                SET repetitions = ?, interval = ?, ease_factor = ?, next_review = ?, last_reviewed = ?
                WHERE id = ?
            """, (new_repetitions, new_interval, new_ease_factor, new_next_review, now, card_id))
            conn.commit()
            
            return (new_interval, new_repetitions)

    def get_srs_stats(self) -> Dict:
        """Get SRS statistics"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Total count
            cursor.execute("SELECT COUNT(*) FROM srs_flashcards")
            total = cursor.fetchone()[0]
            
            # Due count
            cursor.execute("SELECT COUNT(*) FROM srs_flashcards WHERE next_review <= ?", (datetime.now(),))
            due = cursor.fetchone()[0]
            
            # Mastered (interval > 21 days or ease_factor > 2.8)
            cursor.execute("SELECT COUNT(*) FROM srs_flashcards WHERE interval > 21")
            mastered = cursor.fetchone()[0]
            
            # Learning (interval <= 6 days)
            cursor.execute("SELECT COUNT(*) FROM srs_flashcards WHERE interval <= 6")
            learning = cursor.fetchone()[0]
            
            return {
                "total_cards": total,
                "due_cards": due,
                "mastered_cards": mastered,
                "learning_cards": learning
            }

    # Quiz History Methods

    def save_quiz_result(self, total_questions: int, correct_answers: int, score_percentage: float, 
                         attempts: List[Dict]) -> int:
        """Save a quiz result and all its individual questions/answers"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Insert into quiz_history
            cursor.execute("""
                INSERT INTO quiz_history (total_questions, correct_answers, score_percentage)
                VALUES (?, ?, ?)
            """, (total_questions, correct_answers, score_percentage))
            history_id = cursor.lastrowid
            
            # Insert into quiz_attempts
            for attempt in attempts:
                cursor.execute("""
                    INSERT INTO quiz_attempts (quiz_history_id, question_text, question_type, user_answer, correct_answer, score, feedback)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    history_id,
                    attempt['question_text'],
                    attempt['question_type'],
                    attempt.get('user_answer', ''),
                    attempt.get('correct_answer', ''),
                    attempt.get('score', 0.0),
                    attempt.get('feedback', '')
                ))
                
            conn.commit()
            return history_id

    def get_quiz_stats(self) -> Dict:
        """Get summary quiz statistics"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            cursor.execute("SELECT COUNT(*), AVG(score_percentage), MAX(score_percentage) FROM quiz_history")
            row = cursor.fetchone()
            
            if row and row[0] > 0:
                total_quizzes = row[0]
                avg_score = round(row[1] or 0.0, 1)
                max_score = round(row[2] or 0.0, 1)
            else:
                total_quizzes = 0
                avg_score = 0.0
                max_score = 0.0
                
            # Get recent 5 quizzes
            cursor.execute("""
                SELECT id, timestamp, total_questions, correct_answers, score_percentage
                FROM quiz_history
                ORDER BY timestamp DESC
                LIMIT 5
            """)
            recent_rows = cursor.fetchall()
            
            recent_quizzes = []
            for r in recent_rows:
                recent_quizzes.append({
                    "id": r[0],
                    "timestamp": r[1],
                    "total_questions": r[2],
                    "correct_answers": r[3],
                    "score_percentage": r[4]
                })
                
            return {
                "total_quizzes": total_quizzes,
                "average_score": avg_score,
                "highest_score": max_score,
                "recent_quizzes": recent_quizzes
            }

    def get_weekly_metrics(self) -> Dict:
        """Get dynamic study metrics from the past 7 days"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Fetch sessions time
            cursor.execute("""
                SELECT COALESCE(SUM(duration_minutes), 0), COUNT(DISTINCT DATE(start_time))
                FROM sessions
                WHERE start_time >= date('now', '-7 days')
            """)
            session_row = cursor.fetchone()
            study_time_minutes = session_row[0]
            active_days = session_row[1]
            
            # Fetch questions count
            cursor.execute("SELECT COUNT(*) FROM questions WHERE timestamp >= date('now', '-7 days')")
            questions_asked = cursor.fetchone()[0]
            
            # Fetch quiz counts
            cursor.execute("""
                SELECT COUNT(*), COALESCE(AVG(score_percentage), 0.0) 
                FROM quiz_history 
                WHERE timestamp >= date('now', '-7 days')
            """)
            quiz_row = cursor.fetchone()
            quizzes_taken = quiz_row[0]
            avg_quiz_score = round(quiz_row[1], 1)
            
            # Fetch documents count
            cursor.execute("SELECT COUNT(*) FROM documents")
            docs_count = cursor.fetchone()[0]
            
            # Fetch SRS counts
            srs_stats = self.get_srs_stats()
            
            return {
                "study_time_minutes": study_time_minutes,
                "active_days": active_days,
                "questions_asked": questions_asked,
                "quizzes_taken": quizzes_taken,
                "avg_quiz_score": avg_quiz_score,
                "total_documents": docs_count,
                "total_flashcards": srs_stats["total_cards"],
                "due_flashcards": srs_stats["due_cards"]
            }

    def cleanup_old_data(self, days_to_keep: int = 90):
        """Clean up old data beyond the specified days"""
        cutoff_date = datetime.now() - datetime.timedelta(days=days_to_keep)
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Delete old sessions and related data
            cursor.execute("DELETE FROM sessions WHERE start_time < ?", (cutoff_date,))
            deleted_sessions = cursor.rowcount
            
            # Delete old analytics data
            cursor.execute("DELETE FROM study_analytics WHERE date < ?", 
                          (cutoff_date.strftime("%Y-%m-%d"),))
            deleted_analytics = cursor.rowcount
            
            conn.commit()
            
            print(f"[Database] Cleaned up {deleted_sessions} old sessions and {deleted_analytics} analytics records")

def test_database_manager():
    """Test the database manager functionality"""
    
    # Use test database
    test_db = "test_studymate.db"
    db = DatabaseManager(test_db)
    
    print("Database Manager Test")
    print("====================")
    
    # Test session management
    session_id = db.start_session()
    print(f"Started session: {session_id}")
    
    # Test document tracking
    doc_id = db.add_document("test.pdf", "/path/to/test.pdf", 10, 500, "pdfplumber")
    print(f"Added document: {doc_id}")
    
    # Test question logging
    question_id = db.log_question(session_id, "What is AI?", "Artificial Intelligence is...", 2.5, "factual")
    print(f"Logged question: {question_id}")
    
    # Test study material saving
    material_id = db.save_study_material(session_id, "flashcard", "Q: What is AI? A: Artificial Intelligence", "rule-based")
    print(f"Saved study material: {material_id}")
    
    # Test analytics
    db.update_session_stats(session_id, 1, 1, 1)
    db.update_daily_analytics()
    
    # Get stats
    doc_stats = db.get_document_stats()
    print(f"Document stats: {doc_stats}")
    
    question_stats = db.get_question_stats()
    print(f"Question stats: {question_stats}")
    
    analytics = db.get_analytics_summary(7)
    print(f"Analytics summary: {analytics}")
    
    # End session
    db.end_session(session_id, "Test session completed")
    print("Session ended")
    
    # Database info
    db_info = db.get_database_info()
    print(f"Database info: {db_info}")
    
    # Cleanup test database
    import os
    if os.path.exists(test_db):
        os.remove(test_db)
        print("Test database cleaned up")

if __name__ == "__main__":
    test_database_manager()
