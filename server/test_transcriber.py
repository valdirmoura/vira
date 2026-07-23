import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from domain import Segment, TranscriptionError
from transcriber import _caption_choice, _process_in_directory


class TranscriberTests(unittest.TestCase):
    def test_explicit_language_does_not_select_another_language(self):
        info = {"subtitles": {"en": [{"ext": "json3"}]}, "automatic_captions": {}}
        self.assertIsNone(_caption_choice(info, "pt"))

    def test_caption_path_does_not_download_audio(self):
        info = {"duration": 60, "title": "Teste", "channel": "Canal"}
        caption = [Segment(0, 1, "Olá")]
        with tempfile.TemporaryDirectory() as directory, patch("transcriber._metadata", return_value=info), patch(
            "transcriber._caption_choice", return_value=("pt", False)
        ), patch("transcriber._download_captions", return_value=caption), patch("transcriber._transcribe_audio") as audio:
            result = _process_in_directory("https://youtu.be/dQw4w9WgXcQ", "pt", Path(directory), lambda _: None)
        audio.assert_not_called()
        self.assertEqual(result["method"], "caption")

    def test_falls_back_to_audio_when_caption_is_unavailable(self):
        info = {"duration": 60, "title": "Teste", "channel": "Canal"}
        spoken = [Segment(0, 1, "Texto reconhecido")]
        with tempfile.TemporaryDirectory() as directory, patch("transcriber._metadata", return_value=info), patch(
            "transcriber._caption_choice", return_value=None
        ), patch("transcriber._transcribe_audio", return_value=spoken) as audio:
            result = _process_in_directory("https://youtu.be/dQw4w9WgXcQ", "pt", Path(directory), lambda _: None)
        audio.assert_called_once()
        self.assertEqual(result["method"], "speech_recognition")

    def test_rejects_video_above_duration_limit(self):
        with tempfile.TemporaryDirectory() as directory, patch("transcriber._metadata", return_value={"duration": 1801}):
            with self.assertRaises(TranscriptionError) as context:
                _process_in_directory("https://youtu.be/dQw4w9WgXcQ", "auto", Path(directory), lambda _: None)
        self.assertEqual(context.exception.code, "limit_exceeded")


if __name__ == "__main__":
    unittest.main()
