from database.database import get_student_by_email

student = get_student_by_email("claudia2@example.com")

if student:
    print("Student found!")
    print(dict(student))
else:
    print("Student not found.")
