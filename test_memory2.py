
from database.database import get_student_by_email
from src.memory import get_student_memory, get_student_context

# Find the student
student = get_student_by_email("claudia2@example.com")

if student is None:
    print("Student not found.")

else:
    student_id = student["id"]

    print("\n========== STUDENT MEMORY ==========\n")

    memory = get_student_memory(student_id)
    print(memory)

    print("\n========== STUDENT CONTEXT ==========\n")

    context = get_student_context(student_id)
    print(context)
