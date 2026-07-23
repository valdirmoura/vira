from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from domain import TranscriptionError, validate_language, validate_youtube_url
from jobs import JobStore
from runner import process_video_with_timeout

app = FastAPI(title="Vira transcription API", docs_url=None, redoc_url=None)
jobs = JobStore(process_video_with_timeout, max_workers=1, max_pending=5)


class TranscriptionRequest(BaseModel):
    url: str = Field(min_length=1, max_length=500)
    language: str = "auto"


@app.exception_handler(TranscriptionError)
async def transcription_error_handler(_: Request, exc: TranscriptionError) -> JSONResponse:
    return JSONResponse(status_code=exc.status_code, content={"code": exc.code, "message": exc.message})


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/transcriptions", status_code=202)
def create_transcription(payload: TranscriptionRequest) -> dict:
    url = validate_youtube_url(payload.url)
    language = validate_language(payload.language)
    return jobs.create(url, language)


@app.get("/transcriptions/{job_id}")
def get_transcription(job_id: str) -> dict:
    return jobs.take(job_id)

