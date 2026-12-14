import streamlit as st
from src.memory import get_student_context
from src.agent import run_agent

from database.database import (
    init_db,
    add_student,
    get_student_by_email,
    get_courses,
    get_preferences,
    add_course,
    update_course,
    delete_course,
    add_preferences,
    update_preferences,
    add_schedule,
    update_schedule,
    get_schedule,
    delete_schedule,
    check_schedule_conflict
)

# ==========================================
# CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Erasmus AI Assistant",
    page_icon="🎓",
    layout="wide"
)

# Initialize database
init_db()

# Session state
if "student" not in st.session_state:
    st.session_state.student = None


# ==========================================
# SIDEBAR
# ==========================================

st.sidebar.title("Erasmus Assistant")
st.sidebar.caption("Your academic Erasmus companion")

st.sidebar.divider()

st.sidebar.subheader("Student access")

email = st.sidebar.text_input(
    "Enter your email",
    placeholder="example@email.com"
)

if st.sidebar.button("Load my profile", use_container_width=True):

    if email.strip():

        student = get_student_by_email(email.strip())

        if student:
            st.session_state.student = dict(student)
            st.sidebar.success("Profile loaded!")
        else:
            st.sidebar.error("No student found with this email.")

    else:
        st.sidebar.warning("Please enter your email.")


st.sidebar.divider()

section = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "My Profile",
        "My Courses",
        "Preferences",
        "My Schedule",
        "AI Assistant"
    ]
)

if st.session_state.student:
    st.sidebar.success(
        f"Logged in as {st.session_state.student['name']}"
    )

    if st.sidebar.button("Log out", use_container_width=True):
        st.session_state.student = None
        st.rerun()


# ==========================================
# HEADER
# ==========================================

st.title("Erasmus AI Assistant")

st.write(
    "Manage your academic exchange, organize your courses "
    "and keep all your Erasmus information in one place."
)

st.divider()


# ==========================================
# DASHBOARD
# ==========================================

if section == "Dashboard":

    st.header("Dashboard")

    if st.session_state.student:

        student = st.session_state.student

        courses = get_courses(student["id"])
        preferences = get_preferences(student["id"])

        total_ects = sum(course["ects"] for course in courses)

        col1, col2, col3 = st.columns(3)

        col1.metric("Registered courses", len(courses))
        col2.metric("Total ECTS", total_ects)

        required_ects = (
            preferences["required_ects"] if preferences else 0
        )

        col3.metric("Required ECTS", required_ects)

        st.subheader(f"Welcome back, {student['name']}!")

        st.write(
            f"Home university: {student['home_university']}"
        )

        st.write(
            f"Host university: {student['host_university']}"
        )

        st.info(
            "Your academic information is saved in the database."
        )

    else:

        st.info(
            "Welcome! Please load your profile or register "
            "as a new student using the My Profile section."
        )


# ==========================================
# STUDENT PROFILE
# ==========================================

elif section == "My Profile":

    st.header("Student Profile")

    if st.session_state.student:

        student = st.session_state.student

        st.subheader("Your personal information")

        st.write(f"**Name:** {student['name']}")
        st.write(f"**Email:** {student['email']}")
        st.write(f"**Home university:** {student['home_university']}")
        st.write(f"**Host university:** {student['host_university']}")

    else:

        st.subheader("Register a new student")

        with st.form("student_registration"):

            name = st.text_input("Full name")
            new_email = st.text_input("Email")
            home_university = st.text_input("Home university")
            host_university = st.text_input("Host university")

            submitted = st.form_submit_button("Register student")

            if submitted:

                if not all([
                    name.strip(),
                    new_email.strip(),
                    home_university.strip(),
                    host_university.strip()
                ]):

                    st.error("Please complete all fields.")

                else:

                    existing_student = get_student_by_email(
                        new_email.strip()
                    )

                    if existing_student:

                        st.error(
                            "A student with this email already exists. "
                            "Load the existing profile from the sidebar."
                        )

                    else:

                        student_id = add_student(
                            name.strip(),
                            new_email.strip(),
                            home_university.strip(),
                            host_university.strip()
                        )

                        st.session_state.student = {
                            "id": student_id,
                            "name": name.strip(),
                            "email": new_email.strip(),
                            "home_university": home_university.strip(),
                            "host_university": host_university.strip()
                        }

                        st.success("Student registered successfully!")
                        st.rerun()



# ==========================================
# COURSES
# ==========================================

elif section == "My Courses":

    st.header("My Courses")

    if st.session_state.student:

        student_id = st.session_state.student["id"]

        courses = get_courses(student_id)

        # ----------------------------------
        # ADD A NEW COURSE
        # ----------------------------------

        st.subheader("Add a new course")

        with st.form("add_course_form"):

            course_name = st.text_input("Course name")

            university = st.text_input("University")

            course_type = st.selectbox(
                "Course type",
                ["destination", "origin"]
            )

            ects = st.number_input(
                "ECTS",
                min_value=0.0,
                value=6.0,
                step=0.5
            )

            description = st.text_area("Description")

            submitted = st.form_submit_button("Add course")

            if submitted:

                if not course_name.strip() or not university.strip():

                    st.error("Please complete the course name and university.")

                else:

                    add_course(
                        student_id,
                        course_name.strip(),
                        university.strip(),
                        course_type,
                        ects,
                        description.strip() or None
                    )

                    st.success("Course added successfully!")
                    st.rerun()

        st.divider()

        # ----------------------------------
        # DISPLAY REGISTERED COURSES
        # ----------------------------------

        st.subheader("Your registered courses")

        if courses:

            for course in courses:

                with st.expander(
                    f"{course['course_name']} - {course['ects']} ECTS"
                ):

                    st.write(f"**University:** {course['university']}")
                    st.write(f"**Type:** {course['course_type']}")
                    st.write(f"**ECTS:** {course['ects']}")
                    st.write(f"**Description:** {course['description']}")

            st.divider()

            # ----------------------------------
            # EDIT A COURSE
            # ----------------------------------

            st.subheader("Edit a course")

            course_ids = [course["id"] for course in courses]

            selected_course_id = st.selectbox(
                "Select a course to edit",
                course_ids,
                format_func=lambda course_id: next(
                    course["course_name"]
                    for course in courses
                    if course["id"] == course_id
                )
            )

            selected_course = next(
                course for course in courses
                if course["id"] == selected_course_id
            )

            with st.form("edit_course_form"):

                new_name = st.text_input(
                    "Course name",
                    value=selected_course["course_name"]
                )

                new_university = st.text_input(
                    "University",
                    value=selected_course["university"] or ""
                )

                course_types = ["destination", "origin"]

                new_type = st.selectbox(
                    "Course type",
                    course_types,
                    index=course_types.index(selected_course["course_type"])
                )

                new_ects = st.number_input(
                    "ECTS",
                    min_value=0.0,
                    value=float(selected_course["ects"]),
                    step=0.5
                )

                new_description = st.text_area(
                    "Description",
                    value=selected_course["description"] or ""
                )

                update_submitted = st.form_submit_button("Save changes")

                if update_submitted:

                    if not new_name.strip() or not new_university.strip():

                        st.error("Course name and university are required.")

                    else:

                        update_course(
                            selected_course_id,
                            new_name.strip(),
                            new_university.strip(),
                            new_type,
                            new_ects,
                            new_description.strip() or None
                        )

                        st.success("Course updated successfully!")
                        st.rerun()

            st.divider()

            # ----------------------------------
            # DELETE A COURSE
            # ----------------------------------

            st.subheader("Delete a course")

            if st.button("Delete selected course", type="secondary"):

                delete_course(selected_course_id)

                st.success("Course deleted successfully!")
                st.rerun()

        else:

            st.info("You have not registered any courses yet.")

    else:

        st.warning("Please load or register your student profile first.")


# ==========================================
# PREFERENCES
# ==========================================

elif section == "Preferences":

    st.header("My Preferences")

    if st.session_state.student:

        student_id = st.session_state.student["id"]

        # Retrieve the student's current preferences
        preferences = get_preferences(student_id)

        st.write(
            "Tell us about your academic preferences. "
            "This information will help the AI assistant "
            "find suitable courses for your Erasmus exchange."
        )

        # Use saved preferences as default values
        if preferences:

            current_ects = float(preferences["required_ects"])
            current_language = preferences["preferred_language"]
            current_notes = preferences["additional_notes"] or ""

        else:

            current_ects = 30.0
            current_language = "English"
            current_notes = ""

        # ----------------------------------
        # PREFERENCES FORM
        # ----------------------------------

        with st.form("preferences_form"):

            st.subheader("Academic requirements")

            required_ects = st.number_input(
                "How many ECTS credits do you need?",
                min_value=0.0,
                value=current_ects,
                step=0.5
            )

            preferred_language = st.text_input(
                "Preferred language",
                value=current_language
            )

            st.subheader("Additional preferences")

            additional_notes = st.text_area(
                "Tell us about your preferences",
                value=current_notes,
                placeholder=(
                    "For example: I prefer courses with fewer exams, "
                    "less compulsory laboratory work and practical projects."
                )
            )

            submitted = st.form_submit_button("Save preferences")

            if submitted:

                if not preferred_language.strip():

                    st.error("Please enter your preferred language.")

                else:

                    if preferences:

                        # Update existing preferences
                        update_preferences(
                            student_id,
                            required_ects,
                            preferred_language.strip(),
                            additional_notes.strip() or None
                        )

                        st.success("Preferences updated successfully!")

                    else:

                        # Create preferences for the first time
                        add_preferences(
                            student_id,
                            required_ects,
                            preferred_language.strip(),
                            additional_notes.strip() or None
                        )

                        st.success("Preferences saved successfully!")

                    st.rerun()

    else:

        st.warning(
            "Please load or register your student profile first."
        )


# ==========================================
# SCHEDULE
# ==========================================

elif section == "My Schedule":

    st.header("My Schedule")

    if st.session_state.student:

        student_id = st.session_state.student["id"]

        courses = get_courses(student_id)
        schedule = get_schedule(student_id)

        # ----------------------------------
        # ADD A NEW CLASS
        # ----------------------------------

        st.subheader("Add a class to your timetable")

        if not courses:

            st.info(
                "You need to register some courses in My Courses first."
            )

        else:

            with st.form("add_schedule_form"):

                course_ids = [course["id"] for course in courses]

                selected_course_id = st.selectbox(
                    "Select course",
                    course_ids,
                    format_func=lambda course_id: next(
                        course["course_name"]
                        for course in courses
                        if course["id"] == course_id
                    )
                )

                day = st.selectbox(
                    "Day of the week",
                    [
                        "Monday",
                        "Tuesday",
                        "Wednesday",
                        "Thursday",
                        "Friday",
                        "Saturday",
                        "Sunday"
                    ]
                )

                col1, col2 = st.columns(2)

                with col1:
                    start_time = st.time_input(
                        "Start time",
                        value=__import__("datetime").time(9, 0)
                    )

                with col2:
                    end_time = st.time_input(
                        "End time",
                        value=__import__("datetime").time(10, 0)
                    )

                classroom = st.text_input("Classroom")

                submitted = st.form_submit_button("Add class")

                if submitted:

                    if end_time <= start_time:

                        st.error(
                            "The end time must be later than the start time."
                        )

                    else:

                        start = start_time.strftime("%H:%M")
                        end = end_time.strftime("%H:%M")

                        conflicts = check_schedule_conflict(
                            student_id,
                            day,
                            start,
                            end
                        )

                        if conflicts:

                            st.error(
                                "Schedule conflict detected! "
                                "This class overlaps with:"
                            )

                            for conflict in conflicts:

                                st.write(
                                    f"- {conflict['course_name']}: "
                                    f"{conflict['start_time']} - "
                                    f"{conflict['end_time']}"
                                )

                        else:

                            add_schedule(
                                selected_course_id,
                                day,
                                start,
                                end,
                                classroom.strip() or None
                            )

                            st.success("Class added successfully!")
                            st.rerun()

        st.divider()

        # ----------------------------------
        # DISPLAY TIMETABLE
        # ----------------------------------

        st.subheader("Your weekly timetable")

        if schedule:

            days = [
                "Monday", "Tuesday", "Wednesday",
                "Thursday", "Friday", "Saturday", "Sunday"
            ]

            # Display Monday to Friday in five columns
            weekday_columns = st.columns(5)

            for i, day in enumerate(days[:5]):

                with weekday_columns[i]:

                    st.markdown(f"### {day}")

                    day_classes = [
                        entry for entry in schedule
                        if entry["day_of_week"] == day
                    ]

                    if day_classes:

                        for entry in day_classes:

                            with st.container(border=True):

                                st.markdown(
                                    f"**{entry['start_time']} - "
                                    f"{entry['end_time']}**"
                                )

                                st.write(entry["course_name"])

                                st.caption(
                                    f"Room: {entry['classroom'] or 'Not specified'}"
                                )

                    else:
                        st.caption("No classes")

            # Display Saturday and Sunday
            st.divider()
            weekend_columns = st.columns(2)

            for i, day in enumerate(days[5:]):

                with weekend_columns[i]:

                    st.markdown(f"### {day}")

                    day_classes = [
                        entry for entry in schedule
                        if entry["day_of_week"] == day
                    ]

                    if day_classes:

                        for entry in day_classes:

                            with st.container(border=True):

                                st.markdown(
                                    f"**{entry['start_time']} - "
                                    f"{entry['end_time']}**"
                                )

                                st.write(entry["course_name"])

                                st.caption(
                                    f"Room: {entry['classroom'] or 'Not specified'}"
                                )

                    else:
                        st.caption("No classes")

            st.divider()

            # ----------------------------------
            # EDIT A CLASS
            # ----------------------------------

            st.divider()

            st.subheader("Edit a timetable entry")

            schedule_ids = [entry["id"] for entry in schedule]

            selected_edit_id = st.selectbox(
                "Select a class to edit",
                schedule_ids,
                format_func=lambda schedule_id: next(
                    f"{entry['course_name']} - "
                    f"{entry['day_of_week']} "
                    f"{entry['start_time']}-{entry['end_time']}"
                    for entry in schedule
                    if entry["id"] == schedule_id
                ),
                key="edit_schedule_selection"
            )

            selected_entry = next(
                entry for entry in schedule
                if entry["id"] == selected_edit_id
            )

            with st.form("edit_schedule_form"):

                course_ids = [course["id"] for course in courses]

                course_options = {
                    course["id"]: course["course_name"]
                    for course in courses
                }

                current_course_id = selected_entry["course_id"]

                new_course_id = st.selectbox(
                    "Course",
                    course_ids,
                    index=course_ids.index(current_course_id),
                    format_func=lambda course_id: course_options[course_id]
                )

                days = [
                    "Monday", "Tuesday", "Wednesday",
                    "Thursday", "Friday", "Saturday", "Sunday"
                ]

                new_day = st.selectbox(
                    "Day",
                    days,
                    index=days.index(selected_entry["day_of_week"])
                )

                col1, col2 = st.columns(2)

                with col1:
                    new_start_time = st.time_input(
                        "Start time",
                        value=__import__("datetime").time.fromisoformat(
                            selected_entry["start_time"]
                        )
                    )

                with col2:
                    new_end_time = st.time_input(
                        "End time",
                        value=__import__("datetime").time.fromisoformat(
                            selected_entry["end_time"]
                        )
                    )

                new_classroom = st.text_input(
                    "Classroom",
                    value=selected_entry["classroom"] or ""
                )

                update_submitted = st.form_submit_button(
                    "Save timetable changes"
                )

                if update_submitted:

                    if new_end_time <= new_start_time:

                        st.error(
                            "The end time must be later than the start time."
                        )

                    else:

                        new_start = new_start_time.strftime("%H:%M")
                        new_end = new_end_time.strftime("%H:%M")

                        conflicts = check_schedule_conflict(
                            student_id,
                            new_day,
                            new_start,
                            new_end,
                            exclude_schedule_id=selected_edit_id
                        )

                        if conflicts:

                            st.error(
                                "Schedule conflict detected! "
                                "This class overlaps with:"
                            )

                            for conflict in conflicts:
                                st.write(
                                    f"- {conflict['course_name']}: "
                                    f"{conflict['start_time']} - "
                                    f"{conflict['end_time']}"
                                )

                        else:

                            update_schedule(
                                selected_edit_id,
                                new_course_id,
                                new_day,
                                new_start,
                                new_end,
                                new_classroom.strip() or None
                            )

                            st.success(
                                "Timetable entry updated successfully!"
                            )

                            st.rerun()

            # ----------------------------------
            # DELETE A CLASS
            # ----------------------------------

            st.subheader("Delete a timetable entry")

            schedule_ids = [entry["id"] for entry in schedule]

            selected_schedule_id = st.selectbox(
                "Select a class to delete",
                schedule_ids,
                format_func=lambda schedule_id: next(
                    f"{entry['course_name']} - "
                    f"{entry['day_of_week']} "
                    f"{entry['start_time']}-{entry['end_time']}"
                    for entry in schedule
                    if entry["id"] == schedule_id
                )
            )

            if st.button("Delete class"):

                delete_schedule(selected_schedule_id)

                st.success("Timetable entry deleted successfully!")
                st.rerun()

        else:

            st.info(
                "Your timetable is empty. Add your first class above."
            )

    else:

        st.warning(
            "Please load or register your student profile first."
        )


# ==========================================
# AI ASSISTANT
# ==========================================


elif section == "AI Assistant":
    st.title("AI Erasmus Assistant")

    st.write(
        "Ask me about your courses, ECTS, preferences or university timetable."
    )

    # Initialize chat history
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    # Display previous messages
    for message in st.session_state.chat_history:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Receive a new question
    user_message = st.chat_input("Write your question here...")

    if user_message:

        # Display and save the user's question
        st.session_state.chat_history.append({
            "role": "user",
            "content": user_message
        })

        with st.chat_message("user"):
            st.markdown(user_message)

        # Generate the assistant's answer
        with st.chat_message("assistant"):

            with st.spinner("Thinking..."):

                try:
                    if st.session_state.student is None:
                        raise ValueError(
                            "Please log in before using the AI Assistant."
                        )

                    student_id = st.session_state.student["id"]

                    student_context = get_student_context(student_id)

                    if student_context is None:
                        raise ValueError(
                            "Student information could not be found."
                        )

                    answer = run_agent(
                        user_message,
                        st.session_state.student["id"],
                        student_context
                    )

                    st.markdown(answer)

                    st.session_state.chat_history.append({
                        "role": "assistant",
                        "content": answer
                    })

                except Exception as e:
                    st.error(f"An error occurred: {e}")


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "Erasmus AI Assistant | Academic management and intelligent memory"
)
