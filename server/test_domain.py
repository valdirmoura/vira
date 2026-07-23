import unittest

from domain import Segment, TranscriptionError, normalize_json3, timestamp, to_srt, to_txt, validate_youtube_url


class DomainTests(unittest.TestCase):
    def test_accepts_supported_youtube_urls(self):
        urls = [
            "https://youtu.be/dQw4w9WgXcQ",
            "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
            "https://youtube.com/shorts/dQw4w9WgXcQ",
            "https://m.youtube.com/live/dQw4w9WgXcQ",
        ]
        for url in urls:
            self.assertEqual(validate_youtube_url(url), url)

    def test_rejects_unsafe_or_unsupported_urls(self):
        urls = [
            "http://youtu.be/dQw4w9WgXcQ",
            "https://youtube.com.example.org/watch?v=dQw4w9WgXcQ",
            "https://user:pass@youtube.com/watch?v=dQw4w9WgXcQ",
            "https://youtube.com:444/watch?v=dQw4w9WgXcQ",
            "https://youtube.com/watch?v=short",
        ]
        for url in urls:
            with self.assertRaises(TranscriptionError):
                validate_youtube_url(url)

    def test_normalizes_json3_captions(self):
        events = [
            {"tStartMs": 1500, "dDurationMs": 2000, "segs": [{"utf8": "Olá  "}, {"utf8": "<b>mundo</b>"}]},
            {"tStartMs": 3500, "dDurationMs": 1000, "segs": [{"utf8": "Olá mundo"}]},
        ]
        self.assertEqual(normalize_json3(events), [Segment(1.5, 3.5, "Olá mundo")])

    def test_formats_timestamps_and_downloads(self):
        segments = [Segment(1.25, 3.5, "Primeiro trecho"), Segment(65, 66.125, "Segundo trecho")]
        self.assertEqual(timestamp(65.125), "00:01:05.125")
        self.assertEqual(to_txt(segments), "[00:00:01.250] Primeiro trecho\n[00:01:05.000] Segundo trecho")
        self.assertEqual(
            to_srt(segments),
            "1\n00:00:01,250 --> 00:00:03,500\nPrimeiro trecho\n\n"
            "2\n00:01:05,000 --> 00:01:06,125\nSegundo trecho",
        )


if __name__ == "__main__":
    unittest.main()

