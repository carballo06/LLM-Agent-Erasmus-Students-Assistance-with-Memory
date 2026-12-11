import os
from openai import OpenAI


def generate_response(user_message, student_context):
    """
    Generates an AI response using OpenAI GPT.

    The student's stored information is included as context
    so the assistant can provide personalized answers.
    """

    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        raise ValueError(
            "OPENAI_API_KEY is not configured."
        )

    client = OpenAI(api_key=api_key)

    instructions = f"""
    You are an intelligent Erasmus university assistant.

    Your job is to help students with:
    - Course selection and recognition.
    - ECTS requirements.
    - University information.
    - Timetable organization.
    - Academic planning.

    Use the following information about the student
    to personalize your answers:

    {student_context}

    Important rules:
    - Answer clearly and helpfully.
    - Use the student's information when relevant.
    - Do not invent courses, schedules or university rules.
    - If information is missing, ask the student.
    - Answer in the same language as the student's question.
    """

    response = client.responses.create(
        model="gpt-6.2-sol",
        instructions=instructions,
        input=user_message
    )

    return response.output_text
