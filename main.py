
from dotenv import load_dotenv

from utils.audio_preprocessor import process_input

from core.transcriber import transcribe_all
from core.translator import translate_transcript

from core.summarize import summarize, generate_title

from core.extractor import (
    extract_action_items,
    extract_key_decisions,
    extract_questions
)

from core.rag_engine import (
    build_rag_chain,
    ask_question
)

load_dotenv()


SOURCE_LANGUAGES = {
    "hindi": "hi",
    "english": "en",
    "bengali": "bn",
    "tamil": "ta",
    "telugu": "te",
    "marathi": "mr",
    "gujarati": "gu",
    "punjabi": "pa",
    "urdu": "ur",
    "spanish": "es",
    "french": "fr",
    "german": "de",
    "japanese": "ja",
    "chinese": "zh",
    "arabic": "ar",
    "russian": "ru",
    "portuguese": "pt",
    "korean": "ko",
    "italian": "it",
    "dutch": "nl",
    "turkish": "tr",
    "indonesian": "id",
    "vietnamese": "vi",
    "thai": "th",
    "swahili": "sw",
    "auto": "auto"
}


def get_source_language():

    print("\nSelect video spoken language:")
    print("Type 'auto' for automatic detection.")
    print("Or enter a language name or Whisper code.")

    value = input("Video language: ").strip().lower()

    return SOURCE_LANGUAGES.get(value, value)


def get_output_language():

    print("\nSelect output language:")
    print("Examples:")
    print("Hindi, English, Hinglish, Bengali, Tamil, Telugu")
    print("Spanish, French, German, Japanese, Arabic, etc.")

    value = input("Output language: ").strip()

    if not value:
        return "English"

    return value


def run_pipeline(source, source_language, output_language):

    print("\nStarting Multilingual AI Video Assistant...")
    print("=" * 60)

    # 1. Extract and preprocess audio
    chunks = process_input(source)

    if not chunks:
        raise ValueError("No audio chunks were generated.")

    # 2. Transcribe original spoken language
    original_transcript = transcribe_all(
        chunks,
        source_language
    )

    if not original_transcript:
        raise ValueError("Transcription is empty.")

    print("\nOriginal transcript:")
    print(original_transcript[:500])

    # 3. Translate into selected output language
    if source_language == "auto":
        # Translation still uses the detected transcript language.
        pass

    translated_transcript = translate_transcript(
        original_transcript,
        output_language
    )

    # 4. Generate title
    title = generate_title(
        translated_transcript,
        output_language
    )

    # 5. Generate summary
    summary = summarize(
        translated_transcript,
        output_language
    )

    # 6. Extract action items
    action_items = extract_action_items(
        translated_transcript,
        output_language
    )

    # 7. Extract decisions
    decisions = extract_key_decisions(
        translated_transcript,
        output_language
    )

    # 8. Extract questions
    questions = extract_questions(
        translated_transcript,
        output_language
    )

    # 9. Create multilingual RAG chatbot
    rag_chain = build_rag_chain(
        translated_transcript,
        output_language
    )

    return {
        "title": title,
        "original_transcript": original_transcript,
        "transcript": translated_transcript,
        "summary": summary,
        "action_items": action_items,
        "key_decisions": decisions,
        "open_questions": questions,
        "rag_chain": rag_chain
    }


if __name__ == "__main__":

    try:

        print("=" * 60)
        print("       MULTILINGUAL AI VIDEO ASSISTANT")
        print("=" * 60)

        source = input(
            "\nEnter YouTube URL or local file path: "
        ).strip()

        source_language = get_source_language()

        output_language = get_output_language()

        result = run_pipeline(
            source,
            source_language,
            output_language
        )

        print("\n" + "=" * 60)
        print("              FINAL AI RESULTS")
        print("=" * 60)

        print("\nTITLE:")
        print(result["title"])

        print("\nTRANSCRIPT:")
        print(result["transcript"])

        print("\nSUMMARY:")
        print(result["summary"])

        print("\nACTION ITEMS:")
        print(result["action_items"])

        print("\nKEY DECISIONS:")
        print(result["key_decisions"])

        print("\nOPEN QUESTIONS:")
        print(result["open_questions"])

        print("\n" + "=" * 60)

        print("\nCHAT WITH YOUR VIDEO")
        print("Type 'exit' to stop.")

        rag_chain = result["rag_chain"]

        while True:

            question = input("\nYou: ").strip()

            if question.lower() in [
                "exit",
                "quit",
                "q"
            ]:
                print("Goodbye!")
                break

            if not question:
                continue

            answer = ask_question(
                rag_chain,
                question
            )

            print("\nAI:", answer)

    except Exception as error:

        print("\nERROR:", str(error))
        print("\nCheck the error message and configuration.")
