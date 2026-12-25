
from core.llm import get_llm


def generate_title(transcript, output_language="English"):

    llm = get_llm()

    prompt = f"""
Generate a short, meaningful title for this video.

Output language: {output_language}

Rules:
- Use the requested language.
- Reflect the actual video content.
- Do not invent information.
- Return only the title.

Transcript:
{transcript[:12000]}
"""

    response = llm.invoke(prompt)

    return str(response.content).strip()


def summarize(transcript, output_language="English"):

    llm = get_llm()

    prompt = f"""
You are an expert video summarization assistant.

Summarize the following transcript in {output_language}.

Rules:
1. Include the main ideas.
2. Include important explanations.
3. Use clear headings and bullet points.
4. Do not invent information.
5. Do not assume missing details.
6. If the transcript is unclear, mention that.
7. Return the summary in {output_language}.

Transcript:
{transcript[:25000]}
"""

    response = llm.invoke(prompt)

    return str(response.content).strip()
