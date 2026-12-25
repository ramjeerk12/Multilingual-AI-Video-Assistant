
import os
from dotenv import load_dotenv
from groq import Groq
from pydub import AudioSegment

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv(
    "GROQ_WHISPER_MODEL",
    "whisper-large-v3"
)


def transcribe_chunk_groq(
    chunk_path: str,
    source_language="auto"
):

    if not GROQ_API_KEY:
        raise RuntimeError("GROQ_API_KEY missing in .env")

    client = Groq(api_key=GROQ_API_KEY)

    audio = AudioSegment.from_file(chunk_path)

    # Five-minute pieces compressed to MP3
    piece_ms = 5 * 60 * 1000

    transcripts = []

    for i, start in enumerate(range(0, len(audio), piece_ms)):

        piece = audio[start:start + piece_ms]

        piece_path = f"{chunk_path}_groq_{i}.mp3"

        piece.export(
            piece_path,
            format="mp3",
            bitrate="64k"
        )

        try:

            print(f"Transcribing piece {i + 1}...")

            with open(piece_path, "rb") as file:

                request_args = {
                    "file": (
                        os.path.basename(piece_path),
                        file.read()
                    ),
                    "model": GROQ_MODEL,
                    "response_format": "json",
                    "temperature": 0.0
                }

                # Auto-detect when source language is auto
                if source_language.lower() not in [
                    "auto",
                    "automatic"
                ]:
                    request_args["language"] = source_language

                result = client.audio.transcriptions.create(
                    **request_args
                )

            transcripts.append(result.text)

        finally:

            if os.path.exists(piece_path):
                os.remove(piece_path)

    return " ".join(transcripts)


def transcribe_chunk(chunk_path, source_language="auto"):

    return transcribe_chunk_groq(
        chunk_path,
        source_language
    )


def transcribe_all(chunks, source_language="auto"):

    full_transcript = []

    print("Starting multilingual transcription...")
    print("Source language:", source_language)

    for i, chunk in enumerate(chunks, start=1):

        print(f"Processing chunk {i}/{len(chunks)}")

        text = transcribe_chunk_groq(
            chunk,
            source_language
        )

        full_transcript.append(text)

    print("Transcription completed.")

    return " ".join(full_transcript).strip()
