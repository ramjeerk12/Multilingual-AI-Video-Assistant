from dotenv import load_dotenv
load_dotenv()

from utils.audio_preprocessor import process_input
from core.transcriber import transcribe_all

source = "https://youtube.com/shorts/nVu3wSyDwrk?si=_4EwmlBlZn76LM7E"

chunks = process_input(source)

transcript = transcribe_all(chunks)

print("\n===== HINDI TRANSCRIPT =====\n")
print(transcript)

with open("hindi_transcript.txt", "w", encoding="utf-8") as f:
    f.write(transcript)