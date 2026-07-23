import tempfile
import threading
import time
import unittest
from pathlib import Path
from unittest.mock import patch

from domain import TranscriptionError
from jobs import JobStore
from transcriber import process_video


def wait_for(store: JobStore, job_id: str) -> dict:
    for _ in range(100):
        job = store.get(job_id)
        if job["status"] in {"completed", "failed"}:
            return job
        time.sleep(0.01)
    raise AssertionError("job did not finish")


class JobTests(unittest.TestCase):
    def test_completes_a_job(self):
        store = JobStore(lambda url, language, stage: {"title": url, "language": language})
        job = wait_for(store, store.create("video", "pt")["id"])
        self.assertEqual(job["status"], "completed")
        self.assertEqual(job["result"]["language"], "pt")

    def test_exposes_actionable_domain_error(self):
        def fail(*_):
            raise TranscriptionError("video_unavailable", "Vídeo indisponível.", 422)

        store = JobStore(fail)
        job = wait_for(store, store.create("video", "pt")["id"])
        self.assertEqual(job["error"], {"code": "video_unavailable", "message": "Vídeo indisponível."})

    def test_terminal_job_is_removed_after_delivery(self):
        store = JobStore(lambda *_: {"text": "resultado"})
        job_id = store.create("video", "pt")["id"]
        wait_for(store, job_id)
        self.assertEqual(store.take(job_id)["status"], "completed")
        with self.assertRaises(TranscriptionError):
            store.get(job_id)

    def test_rejects_new_job_when_queue_is_full(self):
        release = threading.Event()
        store = JobStore(lambda *_: release.wait(1), max_pending=1)
        store.create("video", "pt")
        try:
            with self.assertRaises(TranscriptionError) as context:
                store.create("outro", "pt")
            self.assertEqual(context.exception.code, "service_busy")
        finally:
            release.set()

    def test_process_video_always_removes_temporary_directory(self):
        temporary = Path(tempfile.mkdtemp(prefix="vira-test-"))
        with patch("transcriber.tempfile.mkdtemp", return_value=str(temporary)), patch(
            "transcriber._process_in_directory", side_effect=RuntimeError("failure")
        ):
            with self.assertRaises(RuntimeError):
                process_video("https://youtu.be/dQw4w9WgXcQ", "pt")
        self.assertFalse(temporary.exists())


if __name__ == "__main__":
    unittest.main()
