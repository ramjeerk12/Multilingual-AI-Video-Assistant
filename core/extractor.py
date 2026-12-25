
from core.llm import get_llm


def extract_information(transcript, output_language, task):

    llm = get_llm()

    instructions = {
        "action_items": """
Extract all specific tasks or actions mentioned.
Include the responsible person and deadline only if stated.
If no action items exist, say None found.
""",

        "decisions": """
Extract important decisions explicitly made in the video.
Do not treat suggestions as final decisions.
If no decisions exist, say None found.
""",

        "questions": """
Extract important unanswered questions discussed in the video.
Do not invent questions.
If none exist, say None found.
"""
    }

    prompt = f"""
You are an accurate information extraction assistant.

Task:
{instructions[task]}

Output language: {output_language}

Rules:
- Use only the provided transcript.
- Do not invent facts.
- Do not guess missing information.
- Use clear bullet points.
- Respond in {output_language}.

Transcript:
{transcript[:25000]}
"""

    response = llm.invoke(prompt)

    return str(response.content).strip()


def extract_action_items(transcript, output_language="English"):

    return extract_information(
        transcript,
        output_language,
        "action_items"
    )


def extract_key_decisions(transcript, output_language="English"):

    return extract_information(
        transcript,
        output_language,
        "decisions"
    )


def extract_questions(transcript, output_language="English"):

    return extract_information(
        transcript,
        output_language,
        "questions"
    )
