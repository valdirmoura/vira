from __future__ import annotations

import multiprocessing
import queue
import time
from typing import Callable

from domain import TranscriptionError

MAX_PROCESSING_SECONDS = 20 * 60


def _worker(url: str, language: str, messages) -> None:
    from transcriber import process_video

    try:
        result = process_video(url, language, lambda stage: messages.put(("stage", stage)))
        messages.put(("result", result))
    except TranscriptionError as exc:
        messages.put(("error", {"code": exc.code, "message": exc.message, "statusCode": exc.status_code}))
    except Exception:
        messages.put(("error", {"code": "internal_error", "message": "Falha interna ao processar o vídeo.", "statusCode": 500}))


def process_video_with_timeout(url: str, language: str, stage: Callable[[str], None]) -> dict:
    context = multiprocessing.get_context("spawn")
    messages = context.Queue()
    process = context.Process(target=_worker, args=(url, language, messages), daemon=True)
    deadline = time.monotonic() + MAX_PROCESSING_SECONDS
    process.start()
    try:
        while True:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise TranscriptionError("processing_timeout", "A transcrição excedeu o limite de 20 minutos.", 504)
            try:
                kind, payload = messages.get(timeout=min(0.5, remaining))
            except queue.Empty:
                if not process.is_alive():
                    raise TranscriptionError("internal_error", "O processamento foi interrompido inesperadamente.", 500)
                continue
            if kind == "stage":
                stage(payload)
            elif kind == "result":
                return payload
            else:
                raise TranscriptionError(payload["code"], payload["message"], payload["statusCode"])
    finally:
        if process.is_alive():
            process.terminate()
        process.join(timeout=5)
        messages.close()

