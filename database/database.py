import sqlite3
from pathlib import Path


# Path to the database file
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "erasmus_database.db"


def get_connection():
    """
    Creates and returns a connection to the SQLite database.
    """

    connection = sqlite3.connect(DB_PATH)

    # Allows us to access columns by their names
    connection.row_factory = sqlite3.Row

    # Enables foreign key constraints
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


def init_db():
    """
    Creates the database tables if they do not already exist.
    """

    connection = get_connection()
    cursor = connection.cursor()

    # 1. Students table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE,
            home_university TEXT,
            host_university TEXT
        )
    """)

    # 2. Courses table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS courses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            course_name TEXT NOT NULL,
            university TEXT,
            course_type TEXT NOT NULL,
            ects REAL NOT NULL DEFAULT 0,
            description TEXT,

            FOREIGN KEY (student_id)
                REFERENCES students(id)
                ON DELETE CASCADE,

            CHECK (course_type IN ('origin', 'destination')),
            CHECK (ects >= 0)
        )
    """)

    # 3. Preferences table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS preferences (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL UNIQUE,
            required_ects REAL DEFAULT 30,
            preferred_language TEXT DEFAULT 'English',
            additional_notes TEXT,

            FOREIGN KEY (student_id)
                REFERENCES students(id)
                ON DELETE CASCADE
        )
    """)

    # 4. Schedules table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS schedules (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            course_id INTEGER NOT NULL,
            day_of_week TEXT NOT NULL,
            start_time TEXT NOT NULL,
            end_time TEXT NOT NULL,
            classroom TEXT,

            FOREIGN KEY (course_id)
                REFERENCES courses(id)
                ON DELETE CASCADE,

            CHECK (day_of_week IN (
                'Monday', 'Tuesday', 'Wednesday',
                'Thursday', 'Friday', 'Saturday', 'Sunday'
            )),
            CHECK (start_time < end_time)
        )
    """)

    connection.commit()
    connection.close()


def add_student(name, email, home_university, host_university):
    """
    Adds a new student to the database.
    Returns the ID of the newly created student.
    """

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO students (name, email, home_university, host_university)
        VALUES (?, ?, ?, ?)
    """, (name, email, home_university, host_university))

    student_id = cursor.lastrowid

    connection.commit()
    connection.close()

    return student_id


def get_student(student_id):
    """
    Retrieves a student from the database using their ID.
    """

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT * FROM students
        WHERE id = ?
    """, (student_id,))

    student = cursor.fetchone()

    connection.close()

    return student


def get_student_by_email(email):
    """
    Retrieves a student from the database using their email.
    """

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT * FROM students
        WHERE email = ?
    """, (email,))

    student = cursor.fetchone()

    connection.close()

    return student

def add_course(student_id, course_name, university, course_type, ects, description=None):
    """
    Adds a course associated with a student.
    """

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO courses (
            student_id, course_name, university,
            course_type, ects, description
        )
        VALUES (?, ?, ?, ?, ?, ?)
    """, (student_id, course_name, university,
          course_type, ects, description))

    course_id = cursor.lastrowid

    connection.commit()
    connection.close()

    return course_id


def get_courses(student_id):
    """
    Retrieves all courses belonging to a student.
    """

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT * FROM courses
        WHERE student_id = ?
    """, (student_id,))

    courses = cursor.fetchall()

    connection.close()

    return courses


def delete_course(course_id):
    """
    Deletes a course using its ID.
    """

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        DELETE FROM courses
        WHERE id = ?
    """, (course_id,))

    connection.commit()

    deleted = cursor.rowcount > 0

    connection.close()

    return deleted


def update_course(course_id, course_name, university, course_type,
                  ects, description=None):
    """
    Updates an existing course using its ID.
    Returns True if the course was updated, False otherwise.
    """

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        UPDATE courses
        SET course_name = ?,
            university = ?,
            course_type = ?,
            ects = ?,
            description = ?
        WHERE id = ?
    """, (course_name, university, course_type,
          ects, description, course_id))

    connection.commit()

    updated = cursor.rowcount > 0

    connection.close()

    return updated


def add_preferences(student_id, required_ects=30,
                    preferred_language="English",
                    additional_notes=None):
    """
    Adds preferences for a student.
    """

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO preferences (
            student_id, required_ects,
            preferred_language, additional_notes
        )
        VALUES (?, ?, ?, ?)
    """, (student_id, required_ects,
          preferred_language, additional_notes))

    connection.commit()
    connection.close()


def get_preferences(student_id):
    """
    Retrieves the preferences of a student.
    """

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT * FROM preferences
        WHERE student_id = ?
    """, (student_id,))

    preferences = cursor.fetchone()

    connection.close()

    return preferences


def update_preferences(student_id, required_ects,
                       preferred_language, additional_notes):
    """
    Updates the preferences of a student.
    """

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        UPDATE preferences
        SET required_ects = ?,
            preferred_language = ?,
            additional_notes = ?
        WHERE student_id = ?
    """, (required_ects, preferred_language,
          additional_notes, student_id))

    connection.commit()

    updated = cursor.rowcount > 0

    connection.close()

    return updated


def add_schedule(course_id, day_of_week, start_time, end_time, classroom=None):
    """
    Adds a timetable entry to a course.
    Returns the ID of the new schedule entry.
    """

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO schedules (
            course_id, day_of_week, start_time, end_time, classroom
        )
        VALUES (?, ?, ?, ?, ?)
    """, (course_id, day_of_week, start_time, end_time, classroom))

    schedule_id = cursor.lastrowid

    connection.commit()
    connection.close()

    return schedule_id


def get_schedule(student_id):
    """
    Retrieves all timetable entries belonging to a student.
    """

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            schedules.id,
            schedules.course_id,
            courses.course_name,
            schedules.day_of_week,
            schedules.start_time,
            schedules.end_time,
            schedules.classroom
        FROM schedules
        JOIN courses ON schedules.course_id = courses.id
        WHERE courses.student_id = ?
        ORDER BY
            CASE schedules.day_of_week
                WHEN 'Monday' THEN 1
                WHEN 'Tuesday' THEN 2
                WHEN 'Wednesday' THEN 3
                WHEN 'Thursday' THEN 4
                WHEN 'Friday' THEN 5
                WHEN 'Saturday' THEN 6
                WHEN 'Sunday' THEN 7
            END,
            schedules.start_time
    """, (student_id,))

    schedule = cursor.fetchall()

    connection.close()

    return schedule


def delete_schedule(schedule_id):
    """
    Deletes a timetable entry using its ID.
    """

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        DELETE FROM schedules
        WHERE id = ?
    """, (schedule_id,))

    connection.commit()

    deleted = cursor.rowcount > 0

    connection.close()

    return deleted


def update_schedule(schedule_id, course_id, day_of_week,
                    start_time, end_time, classroom=None):
    """
    Updates an existing timetable entry.
    Returns True if the entry was updated, False otherwise.
    """

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        UPDATE schedules
        SET course_id = ?,
            day_of_week = ?,
            start_time = ?,
            end_time = ?,
            classroom = ?
        WHERE id = ?
    """, (course_id, day_of_week, start_time,
          end_time, classroom, schedule_id))

    connection.commit()

    updated = cursor.rowcount > 0

    connection.close()

    return updated


def check_schedule_conflict(student_id, day_of_week, start_time, end_time,
                            exclude_schedule_id=None):
    """
    Checks whether a timetable entry overlaps
    with another class belonging to the same student.

    An existing schedule entry can be excluded when updating a class.
    """

    connection = get_connection()
    cursor = connection.cursor()

    query = """
        SELECT
            courses.course_name,
            schedules.start_time,
            schedules.end_time
        FROM schedules
        JOIN courses ON schedules.course_id = courses.id
        WHERE courses.student_id = ?
          AND schedules.day_of_week = ?
          AND schedules.start_time < ?
          AND schedules.end_time > ?
    """

    params = [student_id, day_of_week, end_time, start_time]

    if exclude_schedule_id is not None:
        query += " AND schedules.id != ?"
        params.append(exclude_schedule_id)

    cursor.execute(query, params)

    conflicts = cursor.fetchall()

    connection.close()

    return conflicts

if __name__ == "__main__":
    init_db()
    print("Database initialized successfully!")
