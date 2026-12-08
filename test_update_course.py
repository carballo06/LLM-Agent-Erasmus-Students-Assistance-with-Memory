from database.database import (
    init_db,
    get_connection,
    add_course,
    get_courses,
    update_course,
    delete_course
)

# Make sure the database exists
init_db()

# Find an existing student
connection = get_connection()
cursor = connection.cursor()

cursor.execute("SELECT id FROM students LIMIT 1")
student = cursor.fetchone()

connection.close()

if student is None:
    print("ERROR: There are no students in the database.")
else:
    student_id = student["id"]

    # Create a temporary course
    course_id = add_course(
        student_id,
        "Test course",
        "Gdansk University of Technology",
        "destination",
        5,
        "Original description"
    )

    # Modify the course
    result = update_course(
        course_id,
        "Updated test course",
        "UPV",
        "origin",
        6,
        "Updated description"
    )

    print("Was the course updated?", result)

    # Retrieve the course and check its new values
    courses = get_courses(student_id)
    updated_course = next(
        (course for course in courses if course["id"] == course_id),
        None
    )

    if updated_course:
        print("\nUpdated course:")
        print(dict(updated_course))

        assert updated_course["course_name"] == "Updated test course"
        assert updated_course["university"] == "UPV"
        assert updated_course["course_type"] == "origin"
        assert updated_course["ects"] == 6
        assert updated_course["description"] == "Updated description"

        print("\nTEST PASSED: The course was updated correctly!")
    else:
        print("ERROR: The course could not be found.")

    # Delete the temporary course
    delete_course(course_id)
