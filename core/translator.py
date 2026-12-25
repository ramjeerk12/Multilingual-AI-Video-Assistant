
from core.llm import get_llm


def split_text(text, max_chars=6000):

    paragraphs = text.split("\n")
    chunks = []
    current = ""

    for paragraph in paragraphs:

        if len(current) + len(paragraph) <= max_chars:
            current += paragraph + "\n"

        else:

            if current.strip():
                chunks.append(current.strip())

            # Split an unusually long paragraph
            while len(paragraph) > max_chars:
                chunks.append(paragraph[:max_chars])
                paragraph = paragraph[max_chars:]

            current = paragraph + "\n"

    if current.strip():
        chunks.append(current.strip())

    return chunks


def translate_transcript(transcript, output_language):

    if not transcript.strip():
        return ""

    if output_language.lower() in ["same", "original"]:
        return transcript

    llm = get_llm()

    chunks = split_text(transcript)

    translated_chunks = []

    print(f"Translating transcript into {output_language}...")

    for i, chunk in enumerate(chunks, start=1):

        print(f"Translating part {i}/{len(chunks)}...")

        prompt = f"""
You are a professional multilingual translator.

Translate the following transcript into: {output_language}

Rules:
1. Preserve the original meaning.
2. Do not summarize or shorten.
3. Do not add information.
4. Preserve names, numbers and technical terms.
5. Keep the original order of ideas.
6. Do not omit important sentences.
7. Use natural and readable language.
8. If output language is Hinglish, use natural Hindi-English
   mixed language written in Roman script.

Return only the translated transcript.

TRANSCRIPT:
{chunk}
"""

        response = llm.invoke(prompt)

        translated_chunks.append(
            str(response.content).strip()
        )

    print("Translation completed.")

    return "\n\n".join(translated_chunks)
