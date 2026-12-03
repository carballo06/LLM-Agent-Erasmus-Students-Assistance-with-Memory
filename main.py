
import streamlit as st

# ==========================================
# ERASMUS AI ASSISTANT
# Main application
# ==========================================

st.set_page_config(
    page_title="Erasmus AI Assistant",
    page_icon="🎓",
    layout="wide"
)

# Application header
st.title("🎓 Erasmus AI Assistant")

st.markdown(
    """
    Welcome to **Erasmus AI Assistant**!

    Your intelligent companion for managing academic life
    during your Erasmus exchange.
    """
)

st.divider()

# Student profile
st.sidebar.title("Student Profile")

student_name = st.sidebar.text_input(
    "Your name",
    placeholder="Enter your name..."
)

university = st.sidebar.text_input(
    "University",
    placeholder="Enter your university..."
)

if student_name:
    st.sidebar.success(f"Welcome, {student_name}!")

# Navigation
section = st.sidebar.radio(
    "Navigation",
    ["Home", "My Courses", "My Schedule", "AI Assistant"]
)

# Main sections
if section == "Home":

    st.header("Dashboard")

    col1, col2 = st.columns(2)

    with col1:
        st.info("📚 Course management")
        st.write("Manage your university courses.")

    with col2:
        st.info("🧠 Intelligent memory")
        st.write("Your assistant will remember useful information.")

    st.subheader("Getting started")
    st.write(
        "Start by entering your student information "
        "and exploring the available sections."
    )

elif section == "My Courses":

    st.header("📚 My Courses")
    st.write("Course management will be implemented here.")

elif section == "My Schedule":

    st.header("📅 My Schedule")
    st.write("Your weekly timetable will appear here.")

elif section == "AI Assistant":

    st.header("🤖 AI Assistant")

    st.write(
        "Chat functionality and LLM integration "
        "are currently under development."
    )

    message = st.chat_input("Ask your Erasmus assistant...")

    if message:
        st.chat_message("user").write(message)
        st.chat_message("assistant").write(
            "Thanks for your message! My AI capabilities "
            "will be available soon."
        )

# Footer
st.divider()
st.caption("Erasmus AI Assistant | Initial Development Version")
