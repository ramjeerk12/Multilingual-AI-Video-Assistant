import os
import uuid
import traceback
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv
from fastapi import FastAPI, BackgroundTasks, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse, HTMLResponse, Response
from fastapi.staticfiles import StaticFiles

# Reuse the existing project pipeline. Keep this project folder beside core/ and utils/.
from main import run_pipeline, ask_question

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"
UPLOAD_DIR = BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

app = FastAPI(
    title="Multilingual AI Video Assistant",
    description="Transcribe, translate, summarize and chat with video content.",
    version="1.0.0",
)

# Simple in-memory job storage. Jobs are lost if the server restarts.
JOBS = {}
RAG_CHAINS = {}

ALLOWED_EXTENSIONS = {
    ".mp4", ".mkv", ".mov", ".avi", ".webm",
    ".mp3", ".wav", ".m4a", ".aac", ".flac", ".ogg"
}


def _safe_result(result: dict) -> dict:
    """Remove the non-JSON RAG chain before returning results to the browser."""
    return {
        "title": result.get("title", ""),
        "original_transcript": result.get("original_transcript", ""),
        "transcript": result.get("transcript", ""),
        "summary": result.get("summary", ""),
        "action_items": result.get("action_items", ""),
        "key_decisions": result.get("key_decisions", ""),
        "open_questions": result.get("open_questions", ""),
    }


def _process_job(job_id: str, source: str, source_language: str, output_language: str):
    JOBS[job_id]["status"] = "processing"
    JOBS[job_id]["stage"] = "Extracting audio, transcribing and preparing AI results"
    try:
        result = run_pipeline(source, source_language, output_language)
        RAG_CHAINS[job_id] = result.get("rag_chain")
        JOBS[job_id]["result"] = _safe_result(result)
        JOBS[job_id]["status"] = "completed"
        JOBS[job_id]["stage"] = "Analysis complete"
    except Exception as exc:
        JOBS[job_id]["status"] = "failed"
        JOBS[job_id]["stage"] = "Processing failed"
        JOBS[job_id]["error"] = str(exc)
        # Keep the full traceback in the server terminal, not in the browser.
        traceback.print_exc()


@app.get("/", response_class=HTMLResponse)
def home():
    index_file = FRONTEND_DIR / "index.html"
    if not index_file.exists():
        raise HTTPException(status_code=500, detail="Frontend index.html was not found.")
    return FileResponse(index_file)


@app.get("/api/health")
def health():
    return {"status": "ok", "service": "Multilingual AI Video Assistant"}


@app.post("/api/jobs")
async def create_job(
    background_tasks: BackgroundTasks,
    source_url: str = Form(""),
    source_language: str = Form("auto"),
    output_language: str = Form("English"),
    video_file: Optional[UploadFile] = File(None),
):
    source_url = source_url.strip()
    source = ""

    if video_file and video_file.filename:
        extension = Path(video_file.filename).suffix.lower()
        if extension not in ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=400,
                detail="Unsupported file type. Upload a common video or audio file."
            )
        saved_name = f"{uuid.uuid4().hex}{extension}"
        saved_path = UPLOAD_DIR / saved_name
        content = await video_file.read()
        if not content:
            raise HTTPException(status_code=400, detail="The uploaded file is empty.")
        saved_path.write_bytes(content)
        source = str(saved_path)
    elif source_url:
        if not (source_url.startswith("https://") or source_url.startswith("http://")):
            raise HTTPException(status_code=400, detail="Enter a valid http:// or https:// video URL.")
        source = source_url
    else:
        raise HTTPException(status_code=400, detail="Paste a video URL or choose a local file.")

    job_id = uuid.uuid4().hex
    JOBS[job_id] = {
        "id": job_id,
        "status": "queued",
        "stage": "Waiting to start",
        "result": None,
        "error": None,
        "source_language": source_language,
        "output_language": output_language,
    }
    background_tasks.add_task(_process_job, job_id, source, source_language, output_language)
    return {"job_id": job_id, "status": "queued"}


@app.get("/api/jobs/{job_id}")
def get_job(job_id: str):
    job = JOBS.get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Analysis job not found.")
    return job


@app.post("/api/jobs/{job_id}/chat")
def chat_with_video(job_id: str, payload: dict):
    if job_id not in JOBS:
        raise HTTPException(status_code=404, detail="Analysis job not found.")
    if JOBS[job_id]["status"] != "completed":
        raise HTTPException(status_code=409, detail="Wait until video analysis is complete.")
    chain = RAG_CHAINS.get(job_id)
    if chain is None:
        raise HTTPException(status_code=503, detail="The video chat engine is not available for this job.")
    question = str(payload.get("question", "")).strip()
    if not question:
        raise HTTPException(status_code=400, detail="Enter a question.")
    try:
        answer = ask_question(chain, question)
        return {"answer": str(answer)}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Could not answer the question: {exc}")


@app.get("/api/jobs/{job_id}/download/{kind}")
def download_result(job_id: str, kind: str):
    job = JOBS.get(job_id)
    if not job or job.get("status") != "completed":
        raise HTTPException(status_code=404, detail="Completed results were not found.")

    result = job["result"]
    mapping = {
        "original": ("original_transcript", "original_transcript.txt"),
        "transcript": ("transcript", "translated_transcript.txt"),
        "summary": ("summary", "video_summary.txt"),
    }
    if kind == "report":
        content = (
            f"TITLE\n{result.get('title', '')}\n\n"
            f"SUMMARY\n{result.get('summary', '')}\n\n"
            f"TRANSLATED TRANSCRIPT\n{result.get('transcript', '')}\n\n"
            f"ORIGINAL TRANSCRIPT\n{result.get('original_transcript', '')}\n\n"
            f"ACTION ITEMS\n{result.get('action_items', '')}\n\n"
            f"KEY DECISIONS\n{result.get('key_decisions', '')}\n\n"
            f"OPEN QUESTIONS\n{result.get('open_questions', '')}\n"
        )
        filename = "complete_video_report.txt"
    elif kind in mapping:
        key, filename = mapping[kind]
        content = str(result.get(key, ""))
    else:
        raise HTTPException(status_code=400, detail="Unknown download type.")

    return Response(
        content=content,
        media_type="text/plain; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


app.mount("/assets", StaticFiles(directory=FRONTEND_DIR / "assets"), name="assets")
