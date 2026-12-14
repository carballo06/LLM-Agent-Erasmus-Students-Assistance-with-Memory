
import json

from src.llm import generate_response
from src.tools import (
    get_weekly_schedule,
    get_schedule_for_day,
    detect_schedule_conflicts
)


def run_agent(user_message, student_id, student_context):
    """
    Runs the academic assistant agent.

    The LLM decides whether to answer directly or use a tool.
    """

    # Available tools
    available_tools = {
        "get_weekly_schedule": get_weekly_schedule,
        "get_schedule_for_day": get_schedule_for_day,
        "detect_schedule_conflicts": detect_schedule_conflicts
    }

    # Ask the LLM to decide what action to perform
    decision_prompt = f"""
User question:
{user_message}

You can use the following tools:

1. get_weekly_schedule
   Use it when the student asks about their complete timetable.

2. get_schedule_for_day
   Use it when the student asks about classes on a specific day.
   Required argument: day (in English).

3. detect_schedule_conflicts
   Use it when the student asks whether their classes overlap.

Decide whether to use a tool or answer directly.

Return ONLY a valid JSON object with this structure:

For a tool:
{{
    "action": "tool",
    "tool": "tool_name",
    "arguments": {{"day": "Monday"}}
}}

For a direct answer:
{{
    "action": "respond",
    "answer": "Your answer here"
}}

Do not invent information or tool results.
"""

    decision = generate_response(
        decision_prompt,
        student_context
    )

    if not isinstance(decision, dict):
        return "The AI returned an invalid decision."

    # Answer directly if no tool is needed
    if decision.get("action") == "respond":
        return decision.get(
            "answer",
            "I could not generate an answer."
        )

    # Execute the selected tool
    if decision.get("action") == "tool":

        tool_name = decision.get("tool")
        arguments = decision.get("arguments", {})

        if tool_name not in available_tools:
            return "The requested tool is not available."

        try:
            if tool_name == "get_weekly_schedule":
                tool_result = get_weekly_schedule(student_id)

            elif tool_name == "get_schedule_for_day":
                day = arguments.get("day", "")

                if not day:
                    return "Please specify a day."

                tool_result = get_schedule_for_day(
                    student_id,
                    day
                )

            elif tool_name == "detect_schedule_conflicts":
                tool_result = detect_schedule_conflicts(
                    student_id
                )

        except Exception as error:
            return f"An error occurred while executing the tool: {error}"

        # Ask the LLM to explain the real tool result
        result_prompt = f"""
The student asked:
{user_message}

The following tool was executed:
{tool_name}

Real result from the database:
{json.dumps(tool_result, ensure_ascii=False, default=str)}

Explain this result clearly to the student.

IMPORTANT:
- Use only the information in the tool result.
- Do not invent timetable information.
- If the result is an empty list, explain that no classes or conflicts were found, depending on the tool.
- Answer in the same language as the student.

Return ONLY a valid JSON object:
{{
    "answer": "Your explanation here"
}}
"""

        final_result = generate_response(
            result_prompt,
            student_context
        )

        if isinstance(final_result, dict):
            return final_result.get(
                "answer",
                "I could not generate the final answer."
            )

        return "The AI returned an invalid final answer."

    return "I could not understand the requested action."
