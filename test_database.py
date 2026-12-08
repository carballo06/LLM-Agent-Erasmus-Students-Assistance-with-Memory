from database.database import (
    init_db,
    add_student,
    get_student,
    add_course,
    get_courses,
    delete_course
)

init_db()

# Create a student
student_id = add_student(
    name="Claudia",
    email="claudia2@example.com",
    home_university="UPV",
    host_university="Gdansk University of Technology"
)

print("Student ID:", student_id)

# Retrieve student
student = get_student(student_id)
print("\nStudent:")
print(dict(student))

# Add courses
course1 = add_course(
    student_id,
    "Quantum Mechanics",
    "UPV",
    "origin",
    6,
    "Advanced quantum mechanics"
)

course2 = add_course(
    student_id,
    "Nanotechnology",
    "Gdansk University of Technology",
    "destination",
    6,
    "Introduction to nanotechnology"
)

# Retrieve courses
courses = get_courses(student_id)

print("\nCourses:")

for course in courses:
    print(dict(course))

# Delete one course
deleted = delete_course(course1)

print("\nCourse deleted:", deleted)

