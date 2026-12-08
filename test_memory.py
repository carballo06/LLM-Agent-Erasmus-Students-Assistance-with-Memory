from src.memory import get_student_memory

# Retrieve student memory
student_id = 2

memory = get_student_memory(student_id)

# Display the result
if memory:
    print("STUDENT MEMORY")
    print("-------------------------")

    print("\nStudent information:")
    print(memory["student"])

    print("\nCourses:")
    for course in memory["courses"]:
        print(course)

    print("\nPreferences:")
    print(memory["preferences"])

else:
    print("Student not found")
