from __future__ import annotations

import threading
import time
import uuid
from concurrent.futures import ThreadPoolExecutor
from typing import Callable

from domain import TranscriptionError


class JobStore:
    def __init__(self, processor: Callable, max_workers: int = 1, max_pending: int = 5):
        self._processor = processor
        self._executor = ThreadPoolExecutor(max_workers=max_workers, thread_name_prefix="vira-transcription")
        self._jobs: dict[str, dict] = {}
        self._lock = threading.Lock()
        self._max_pending = max_pending

    def create(self, url: str, language: str) -> dict:
        job_id = uuid.uuid4().hex
        job = {"id": job_id, "status": "queued", "stage": "queued", "createdAt": time.time()}
        with self._lock:
            self._purge()
            active = sum(job["status"] in {"queued", "processing"} for job in self._jobs.values())
            if active >= self._max_pending:
                raise TranscriptionError("service_busy", "O serviço está ocupado no momento. Tente novamente em alguns minutos.", 503)
            self._jobs[job_id] = job
        self._executor.submit(self._run, job_id, url, language)
        return self.get(job_id)

    def get(self, job_id: str) -> dict:
        with self._lock:
            job = self._jobs.get(job_id)
            if not job:
                raise TranscriptionError("job_not_found", "Esta transcrição não está mais disponível.", 404)
            return {key: value for key, value in job.items() if key != "createdAt"}

    def take(self, job_id: str) -> dict:
        with self._lock:
            job = self._jobs.get(job_id)
            if not job:
                raise TranscriptionError("job_not_found", "Esta transcrição não está mais disponível.", 404)
            response = {key: value for key, value in job.items() if key != "createdAt"}
            if job["status"] in {"completed", "failed"}:
                del self._jobs[job_id]
            return response

    def _update(self, job_id: str, **values) -> None:
        with self._lock:
            self._jobs[job_id].update(values)

    def _run(self, job_id: str, url: str, language: str) -> None:
        self._update(job_id, status="processing", stage="checking_video")
        try:
            result = self._processor(url, language, lambda stage: self._update(job_id, stage=stage))
            self._update(job_id, status="completed", stage="completed", result=result)
        except TranscriptionError as exc:
            self._update(job_id, status="failed", stage="failed", error={"code": exc.code, "message": exc.message})
        except Exception:
            self._update(
                job_id,
                status="failed",
                stage="failed",
                error={"code": "internal_error", "message": "Falha interna ao processar o vídeo. Tente novamente."},
            )

    def _purge(self) -> None:
        cutoff = time.time() - 3600
        expired = [job_id for job_id, job in self._jobs.items() if job["createdAt"] < cutoff]
        for job_id in expired:
            del self._jobs[job_id]

