from __future__ import annotations

import html
import re
from dataclasses import asdict, dataclass
from urllib.parse import parse_qs, urlparse

ALLOWED_HOSTS = {"youtube.com", "www.youtube.com", "m.youtube.com", "youtu.be"}
LANGUAGES = {"auto", "pt", "en", "es"}
MAX_DURATION_SECONDS = 30 * 60
VIDEO_ID_PATTERN = re.compile(r"^[A-Za-z0-9_-]{11}$")


class TranscriptionError(Exception):
    def __init__(self, code: str, message: str, status_code: int = 400):
        super().__init__(message)
        self.code = code
        self.message = message
        self.status_code = status_code


@dataclass(frozen=True)
class Segment:
    start: float
    end: float
    text: str

    def to_dict(self) -> dict[str, float | str]:
        return asdict(self)


def validate_youtube_url(value: str) -> str:
    candidate = value.strip()
    try:
        parsed = urlparse(candidate)
        port = parsed.port
    except ValueError as exc:
        raise TranscriptionError("invalid_url", "Informe um link válido do YouTube.") from exc
    host = (parsed.hostname or "").lower().rstrip(".")
    if parsed.scheme != "https" or host not in ALLOWED_HOSTS or parsed.username or parsed.password or port not in (None, 443):
        raise TranscriptionError("invalid_url", "Informe um link HTTPS válido do YouTube.")
    if host == "youtu.be":
        video_id = parsed.path.strip("/").split("/", 1)[0]
    elif parsed.path.rstrip("/") == "/watch":
        video_id = parse_qs(parsed.query).get("v", [""])[0]
    elif parsed.path.startswith("/shorts/") or parsed.path.startswith("/live/"):
        video_id = parsed.path.split("/")[2]
    else:
        video_id = ""
    if not VIDEO_ID_PATTERN.fullmatch(video_id):
        raise TranscriptionError("invalid_url", "O link não contém um vídeo válido do YouTube.")
    return candidate


def validate_language(value: str) -> str:
    if value not in LANGUAGES:
        raise TranscriptionError("invalid_language", "Selecione um idioma disponível.")
    return value


def clean_caption_text(value: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", value))).strip()


def normalize_json3(events: list[dict]) -> list[Segment]:
    result: list[Segment] = []
    for event in events:
        text = clean_caption_text("".join(piece.get("utf8", "") for piece in event.get("segs", [])))
        if not text or (result and result[-1].text == text):
            continue
        start = max(float(event.get("tStartMs", 0)) / 1000, 0)
        duration = max(float(event.get("dDurationMs", 0)) / 1000, 0.01)
        result.append(Segment(start=start, end=start + duration, text=text))
    return result


def timestamp(seconds: float, *, srt: bool = False) -> str:
    milliseconds = max(round(seconds * 1000), 0)
    hours, remainder = divmod(milliseconds, 3_600_000)
    minutes, remainder = divmod(remainder, 60_000)
    whole_seconds, millis = divmod(remainder, 1000)
    separator = "," if srt else "."
    return f"{hours:02d}:{minutes:02d}:{whole_seconds:02d}{separator}{millis:03d}"


def to_txt(segments: list[Segment]) -> str:
    return "\n".join(f"[{timestamp(item.start)}] {item.text}" for item in segments)


def to_srt(segments: list[Segment]) -> str:
    return "\n\n".join(
        f"{index}\n{timestamp(item.start, srt=True)} --> {timestamp(item.end, srt=True)}\n{item.text}"
        for index, item in enumerate(segments, 1)
    )

