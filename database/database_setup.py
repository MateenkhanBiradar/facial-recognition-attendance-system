import sqlite3
import os
import pickle
import logging

logger = logging.getLogger(__name__)

class DatabaseManager:
    def __init__(self, db_path='attendance.db'):
        self.db_path = db_path
        self.init_database()

    def init_database(self):
        """Initialize database with required tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Create students table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS students (
                roll_number TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                email TEXT,
                face_encoding BLOB,
                registration_date DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Create attendance_sessions table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS attendance_sessions (
                session_id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_name TEXT NOT NULL,
                date DATE NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Create attendance_records table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS attendance_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id INTEGER,
                roll_number TEXT,
                status TEXT CHECK(status IN ('present', 'absent')),
                marked_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (session_id) REFERENCES attendance_sessions(session_id),
                FOREIGN KEY (roll_number) REFERENCES students(roll_number),
                UNIQUE(session_id, roll_number)
            )
        ''')

        conn.commit()
        conn.close()

    def register_student(self, roll_number, name, email, face_encoding):
        """Register a new student with face encoding"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Convert face encoding to bytes for storage
        encoding_bytes = pickle.dumps(face_encoding)

        try:
            cursor.execute('''
                INSERT INTO students (roll_number, name, email, face_encoding)
                VALUES (?, ?, ?, ?)
            ''', (roll_number, name, email, encoding_bytes))
            conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False  # Roll number already exists
        finally:
            conn.close()

    def get_all_students(self):
        """Get all registered students with their face encodings"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute('SELECT roll_number, name, email, face_encoding FROM students')
        students = []

        for row in cursor.fetchall():
            roll_number, name, email, encoding_bytes = row
            face_encoding = pickle.loads(encoding_bytes) if encoding_bytes else None
            students.append({
                'roll_number': roll_number,
                'name': name,
                'email': email,
                'face_encoding': face_encoding
            })

        conn.close()
        return students

    def create_attendance_session(self, session_name, date):
        """Create a new attendance session"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute('''
            INSERT INTO attendance_sessions (session_name, date)
            VALUES (?, ?)
        ''', (session_name, date))

        session_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return session_id

    def mark_attendance(self, session_id, attendance_data):
        """Mark attendance for a session
        attendance_data: dict with roll_number as key and status as value
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        for roll_number, status in attendance_data.items():
            cursor.execute('''
                INSERT OR REPLACE INTO attendance_records (session_id, roll_number, status)
                VALUES (?, ?, ?)
            ''', (session_id, roll_number, status))

        conn.commit()
        conn.close()

    def get_session_attendance(self, session_id):
        """Get attendance records for a specific session"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute('''
            SELECT ar.roll_number, s.name, ar.status
            FROM attendance_records ar
            JOIN students s ON ar.roll_number = s.roll_number
            WHERE ar.session_id = ?
        ''', (session_id,))

        records = cursor.fetchall()
        conn.close()

        return [{'roll_number': r[0], 'name': r[1], 'status': r[2]} for r in records]

    def get_all_sessions(self):
        """Get all attendance sessions ordered by date"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute('''
            SELECT session_id, session_name, date, created_at
            FROM attendance_sessions
            ORDER BY date ASC, created_at ASC
        ''')

        sessions = cursor.fetchall()
        conn.close()

        return [{'session_id': s[0], 'session_name': s[1], 'date': s[2], 'created_at': s[3]} for s in sessions]

    def get_student_attendance_for_session(self, roll_number, session_id):
        """Get attendance record for a specific student in a specific session"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute('''
            SELECT status, marked_at
            FROM attendance_records
            WHERE roll_number = ? AND session_id = ?
        ''', (roll_number, session_id))

        record = cursor.fetchone()
        conn.close()

        if record:
            return {'status': record[0], 'marked_at': record[1]}
        return None

    def get_all_student_attendance(self, roll_number):
        """Get all attendance records for a specific student across all sessions"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute('''
            SELECT ar.session_id, asess.session_name, asess.date, ar.status, ar.marked_at
            FROM attendance_records ar
            JOIN attendance_sessions asess ON ar.session_id = asess.session_id
            WHERE ar.roll_number = ?
            ORDER BY asess.date ASC, asess.created_at ASC
        ''', (roll_number,))

        records = cursor.fetchall()
        conn.close()

        return [{
            'session_id': r[0],
            'session_name': r[1],
            'date': r[2],
            'status': r[3],
            'marked_at': r[4]
        } for r in records]

    def check_session_exists(self, session_name, date):
        """Check if a session already exists for given name and date"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute('''
            SELECT session_id FROM attendance_sessions
            WHERE session_name = ? AND date = ?
        ''', (session_name, date))

        result = cursor.fetchone()
        conn.close()

        return result[0] if result else None

    def delete_student(self, roll_number):
        """Delete a student and all their attendance records"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        try:
            # First delete attendance records (due to foreign key constraints)
            cursor.execute('DELETE FROM attendance_records WHERE roll_number = ?', (roll_number,))

            # Then delete the student
            cursor.execute('DELETE FROM students WHERE roll_number = ?', (roll_number,))

            # Check if student was actually deleted
            deleted_count = cursor.rowcount

            conn.commit()
            conn.close()

            return deleted_count > 0

        except Exception as e:
            conn.rollback()
            conn.close()
            logger.error(f"Error deleting student {roll_number}: {str(e)}")
            return False
