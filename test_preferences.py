from database.database import (
    init_db,
    add_preferences,
    get_preferences,
    update_preferences
)

init_db()

student_id = 2

# Add preferences
add_preferences(
    student_id=student_id,
    required_ects=30,
    preferred_language="English",
    additional_notes="Prefer courses with fewer exams"
)

# Retrieve preferences
preferences = get_preferences(student_id)

print("Student preferences:")
print(dict(preferences))

# Update preferences
updated = update_preferences(
    student_id=student_id,
    required_ects=31.5,
    preferred_language="English",
    additional_notes="Prefer courses with fewer exams and mandatory labs"
)

print("\nPreferences updated:", updated)

# Retrieve updated preferences
preferences = get_preferences(student_id)

print("\nUpdated preferences:")
print(dict(preferences))