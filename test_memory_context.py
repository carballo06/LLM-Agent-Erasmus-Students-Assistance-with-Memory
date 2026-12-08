from database.database import get_connection
from src.memory import get_student_context

# Find an existing student
connection = get_connection()
cursor = connection.cursor()

cursor.execute("SELECT id FROM students LIMIT 1")
student = cursor.fetchone()

connection.close()

if student is None:
    print("No students found in the database.")
else:
    student_id = student["id"]

    # Retrieve the student's context
    context = get_student_context(student_id)

    print("STUDENT CONTEXT")
    print("====================")
    print(context)
