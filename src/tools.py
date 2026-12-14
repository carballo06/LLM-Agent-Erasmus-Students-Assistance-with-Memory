
from database.database import get_schedule


def get_weekly_schedule(student_id):
    """
    Retrieves the complete weekly timetable of a student.
    """

    schedule = get_schedule(student_id)

    return [dict(entry) for entry in schedule]


def get_schedule_for_day(student_id, day):
    """
    Retrieves all classes scheduled for a specific day.
    """

    valid_days = [
        "Monday", "Tuesday", "Wednesday",
        "Thursday", "Friday", "Saturday", "Sunday"
    ]

    normalized_day = day.strip().capitalize()

    if normalized_day not in valid_days:
        return {"error": f"Invalid day: {day}"}

    schedule = get_schedule(student_id)

    day_schedule = [
        dict(entry)
        for entry in schedule
        if entry["day_of_week"] == normalized_day
    ]

    return day_schedule


def detect_schedule_conflicts(student_id):
    """
    Detects overlaps between all registered classes.
    """

    schedule = get_schedule(student_id)

    conflicts = []

    for i, first_class in enumerate(schedule):

        for second_class in schedule[i + 1:]:

            if first_class["day_of_week"] == second_class["day_of_week"]:

                if (
                    first_class["start_time"] < second_class["end_time"]
                    and first_class["end_time"] > second_class["start_time"]
                ):

                    conflicts.append({
                        "day": first_class["day_of_week"],
                        "course_1": first_class["course_name"],
                        "time_1": (
                            f"{first_class['start_time']} - "
                            f"{first_class['end_time']}"
                        ),
                        "course_2": second_class["course_name"],
                        "time_2": (
                            f"{second_class['start_time']} - "
                            f"{second_class['end_time']}"
                        )
                    })

    return conflicts
