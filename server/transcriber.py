from __future__ import annotations

import json
import os
import shutil
import tempfile
from functools import lru_cache
from pathlib import Path
from typing import Callable

from domain import MAX_DURATION_SECONDS, Segment, TranscriptionError, normalize_json3, to_srt, to_txt, validate_language, validate_youtube_url

StageCallback = Callable[[str], None]


def _metadata(url: str) -> dict:
    from yt_dlp import YoutubeDL

    try:
        with YoutubeDL({"quiet": True, "no_warnings": True, "skip_download": True, "socket_timeout": 20, "retries": 2}) as ydl:
            return ydl.extract_info(url, download=False)
    except Exception as exc:
        raise TranscriptionError("video_unavailable", "O vídeo não pôde ser acessado. Verifique se ele é público.", 422) from exc


def _caption_choice(info: dict, language: str) -> tuple[str, bool] | None:
    preferences = ["pt-BR", "pt", "en", "es"] if language == "auto" else [language] + [key for key in ((info.get("subtitles") or {}) | (info.get("automatic_captions") or {})) if key.startswith(f"{language}-")]
    manual = info.get("subtitles") or {}
    automatic = info.get("automatic_captions") or {}
    for tracks, is_automatic in ((manual, False), (automatic, True)):
        ordered = preferences + ([key for key in tracks if key not in preferences] if language == "auto" else [])
        for key in ordered:
            if any(item.get("ext") == "json3" for item in tracks.get(key, [])):
                return key, is_automatic
    return None


def _download_captions(url: str, workdir: Path, choice: tuple[str, bool]) -> list[Segment]:
    from yt_dlp import YoutubeDL

    language, automatic = choice
    options = {
        "quiet": True,
        "no_warnings": True,
        "skip_download": True,
        "writesubtitles": not automatic,
        "writeautomaticsub": automatic,
        "subtitleslangs": [language],
        "subtitlesformat": "json3",
        "outtmpl": str(workdir / "caption.%(ext)s"),
        "socket_timeout": 20,
        "retries": 2,
    }
    try:
        with YoutubeDL(options) as ydl:
            ydl.download([url])
        caption_file = next(workdir.glob("caption.*.json3"), None)
        if not caption_file:
            return []
        with caption_file.open("r", encoding="utf-8") as handle:
            return normalize_json3(json.load(handle).get("events", []))
    except Exception:
        return []


@lru_cache(maxsize=1)
def _whisper_model():
    from faster_whisper import WhisperModel

    model_name = os.getenv("VIRA_WHISPER_MODEL", "small")
    return WhisperModel(model_name, device="cpu", compute_type="int8", download_root=os.getenv("HF_HOME", "/models"))


def _transcribe_audio(url: str, workdir: Path, language: str) -> list[Segment]:
    from yt_dlp import YoutubeDL

    options = {
        "quiet": True,
        "no_warnings": True,
        "format": "bestaudio/best",
        "outtmpl": str(workdir / "audio.%(ext)s"),
        "max_filesize": 200 * 1024 * 1024,
        "socket_timeout": 20,
        "retries": 2,
        "postprocessors": [{"key": "FFmpegExtractAudio", "preferredcodec": "mp3", "preferredquality": "96"}],
    }
    try:
        with YoutubeDL(options) as ydl:
            ydl.download([url])
        audio = workdir / "audio.mp3"
        if not audio.exists():
            raise FileNotFoundError("audio was not generated")
        raw_segments, _ = _whisper_model().transcribe(
            str(audio), language=None if language == "auto" else language, vad_filter=True, beam_size=5
        )
        return [
            Segment(float(item.start), float(item.end), item.text.strip())
            for item in raw_segments
            if item.text.strip()
        ]
    except Exception as exc:
        raise TranscriptionError("transcription_failed", "Não foi possível produzir uma transcrição para este vídeo.", 422) from exc


def _process_in_directory(url: str, language: str, workdir: Path, stage: StageCallback) -> dict:
    stage("checking_video")
    info = _metadata(url)
    duration = int(info.get("duration") or 0)
    if duration <= 0:
        raise TranscriptionError("video_unavailable", "Não foi possível determinar a duração do vídeo.", 422)
    if duration > MAX_DURATION_SECONDS:
        raise TranscriptionError("limit_exceeded", "O vídeo ultrapassa o limite atual de 30 minutos.", 413)

    stage("checking_captions")
    segments: list[Segment] = []
    method = "caption"
    choice = _caption_choice(info, language)
    if choice:
        segments = _download_captions(url, workdir, choice)
    if not segments:
        method = "speech_recognition"
        stage("transcribing_audio")
        segments = _transcribe_audio(url, workdir, language)
    if not segments:
        raise TranscriptionError("no_speech", "Não foi possível identificar fala ou texto neste vídeo.", 422)

    stage("finalizing")
    return {
        "title": info.get("title") or "Vídeo do YouTube",
        "channel": info.get("channel") or info.get("uploader") or "Canal não informado",
        "duration": duration,
        "method": method,
        "videoUrl": url,
        "segments": [item.to_dict() for item in segments],
        "txt": to_txt(segments),
        "srt": to_srt(segments),
    }


def process_video(url: str, language: str, stage: StageCallback = lambda _: None) -> dict:
    safe_url = validate_youtube_url(url)
    safe_language = validate_language(language)
    workdir = Path(tempfile.mkdtemp(prefix="vira-transcription-"))
    try:
        return _process_in_directory(safe_url, safe_language, workdir, stage)
    finally:
        shutil.rmtree(workdir, ignore_errors=True)

