from database.database import (
    get_student,
    get_courses,
    get_preferences,
    get_schedule
)


def get_student_memory(student_id):
    """
    Retrieves all stored information about a student.

    This includes:
    - Personal information
    - Courses
    - Preferences
    - Timetable
    """

    # Retrieve student information
    student = get_student(student_id)

    # Check if the student exists
    if student is None:
        return None

    # Retrieve all academic information
    courses = get_courses(student_id)
    preferences = get_preferences(student_id)
    schedule = get_schedule(student_id)

    # Organize all information
    student_memory = {
        "student": dict(student),
        "courses": [dict(course) for course in courses],
        "preferences": dict(preferences) if preferences else None,
        "schedule": [dict(entry) for entry in schedule]
    }

    return student_memory


def get_student_context(student_id):
    """
    Converts the student's stored information into a text format
    that can later be provided to an LLM.
    """

    memory = get_student_memory(student_id)

    if memory is None:
        return None

    student = memory["student"]
    courses = memory["courses"]
    preferences = memory["preferences"]
    schedule = memory["schedule"]

    # ----------------------------------
    # PERSONAL INFORMATION
    # ----------------------------------

    context = f"""
STUDENT INFORMATION
Name: {student['name']}
Email: {student['email']}
Home university: {student['home_university']}
Host university: {student['host_university']}
"""

    # ----------------------------------
    # COURSE INFORMATION
    # ----------------------------------

    context += "\nCOURSES\n"

    if courses:

        for course in courses:

            context += f"""
- Course: {course['course_name']}
  University: {course['university']}
  Type: {course['course_type']}
  ECTS: {course['ects']}
  Description: {course['description'] or 'Not specified'}
"""

    else:

        context += "No courses registered yet.\n"

    # ----------------------------------
    # STUDENT PREFERENCES
    # ----------------------------------

    context += "\nSTUDENT PREFERENCES\n"

    if preferences:

        context += f"""
Required ECTS: {preferences['required_ects']}
Preferred language: {preferences['preferred_language']}
Additional notes: {preferences['additional_notes'] or 'None'}
"""

    else:

        context += "No preferences registered yet.\n"

    # ----------------------------------
    # TIMETABLE
    # ----------------------------------

    context += "\nWEEKLY TIMETABLE\n"

    if schedule:

        for entry in schedule:

            context += f"""
- Course: {entry['course_name']}
  Day: {entry['day_of_week']}
  Time: {entry['start_time']} - {entry['end_time']}
  Classroom: {entry['classroom'] or 'Not specified'}
"""

    else:

        context += "No classes registered in the timetable yet.\n"

    return context
