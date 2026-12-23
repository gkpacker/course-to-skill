#!/usr/bin/env python3
"""Transcribe authorized local course media with a local Whisper backend."""

from __future__ import annotations

import argparse
import importlib.util
import json
import platform
import re
import subprocess
from pathlib import Path
from typing import Any

DEFAULT_MODELS = {
    "mlx": "mlx-community/whisper-large-v3-turbo",
    "faster-whisper": "large-v3-turbo",
}
BACKEND_PACKAGES = {"mlx": "mlx-whisper", "faster-whisper": "faster-whisper"}
BACKEND_MODULES = {"mlx": "mlx_whisper", "faster-whisper": "faster_whisper"}


def is_installed(backend: str) -> bool:
    return importlib.util.find_spec(BACKEND_MODULES[backend]) is not None


def resolve_backend(requested: str) -> str:
    """Pick an installed backend; prefer MLX on Apple Silicon only."""
    if requested != "auto":
        candidates = [requested]
    elif platform.system() == "Darwin" and platform.machine() == "arm64":
        candidates = ["mlx", "faster-whisper"]
    else:
        candidates = ["faster-whisper"]
    for candidate in candidates:
        if is_installed(candidate):
            return candidate
    package = BACKEND_PACKAGES[candidates[0]]
    raise RuntimeError(f"{package} is required; run through uv with --with {package}")


def format_timestamp(seconds: float) -> str:
    total = max(0, int(seconds))
    hours, remainder = divmod(total, 3600)
    minutes, secs = divmod(remainder, 60)
    if hours:
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    return f"{minutes:02d}:{secs:02d}"


def normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def sanitize_segments(
    segments: list[dict[str, Any]], duration_seconds: float
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    accepted: list[dict[str, Any]] = []
    rejected: list[dict[str, Any]] = []
    previous_text = ""

    for segment in segments:
        start = float(segment.get("start", 0))
        text = normalize_text(str(segment.get("text", "")))
        reason = None
        if not text:
            reason = "empty"
        elif start >= duration_seconds - 0.05:
            reason = "starts_at_or_after_duration"
        elif text.casefold() == previous_text.casefold():
            reason = "consecutive_duplicate"

        if reason:
            rejected.append({"reason": reason, "segment": segment})
            continue

        cleaned = dict(segment)
        cleaned["text"] = text
        cleaned["end"] = min(float(segment.get("end", start)), duration_seconds)
        accepted.append(cleaned)
        previous_text = text

    return accepted, rejected


def probe_duration(audio: Path, ffprobe: str = "ffprobe") -> float:
    completed = subprocess.run(
        [
            ffprobe,
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "json",
            str(audio),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    payload = json.loads(completed.stdout)
    return float(payload["format"]["duration"])


def render_markdown(
    audio: Path,
    backend: str,
    model: str,
    duration_seconds: float,
    segments: list[dict[str, Any]],
    rejected: list[dict[str, Any]],
) -> str:
    lines = [
        "# Automatic segmented transcript",
        "",
        "## Provenance",
        "",
        f"- File: `{audio.name}`",
        f"- Backend: `{backend}`",
        f"- Model: `{model}`",
        f"- Duration: {format_timestamp(duration_seconds)}",
        f"- Automatically rejected segments: {len(rejected)}",
        "- Status: requires human review before distillation",
        "",
        "## Transcript",
        "",
    ]
    for segment in segments:
        lines.append(f"[{format_timestamp(float(segment['start']))}] {segment['text']}")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def transcribe_with_mlx(
    audio: Path, model: str, options: dict[str, Any]
) -> dict[str, Any]:
    import mlx_whisper

    return mlx_whisper.transcribe(
        str(audio), path_or_hf_repo=model, verbose=False, **options
    )


def decode_audio(audio: Path, ffmpeg: str = "ffmpeg") -> Any:
    """Decode to 16 kHz mono float samples.

    faster-whisper can open files itself, but its PyAV call breaks with recent
    PyAV releases. ffmpeg is already required by this pipeline.
    """
    import numpy

    completed = subprocess.run(
        [ffmpeg, "-v", "error", "-nostdin", "-i", str(audio)]
        + ["-f", "f32le", "-ac", "1", "-ar", "16000", "-"],
        check=True,
        stdout=subprocess.PIPE,
    )
    return numpy.frombuffer(completed.stdout, dtype="<f4")


def transcribe_with_faster_whisper(
    audio: Path, model: str, options: dict[str, Any]
) -> dict[str, Any]:
    from faster_whisper import WhisperModel

    segments, info = WhisperModel(model).transcribe(decode_audio(audio), **options)
    # Segments are generated lazily; building the list runs the transcription.
    rendered = [
        {
            "id": segment.id,
            "start": segment.start,
            "end": segment.end,
            "text": segment.text,
            "avg_logprob": segment.avg_logprob,
            "no_speech_prob": segment.no_speech_prob,
            "compression_ratio": segment.compression_ratio,
            "words": [
                {
                    "word": word.word,
                    "start": word.start,
                    "end": word.end,
                    "probability": word.probability,
                }
                for word in segment.words or []
            ],
        }
        for segment in segments
    ]
    return {
        "text": "".join(item["text"] for item in rendered),
        "segments": rendered,
        "language": info.language,
    }


TRANSCRIBERS = {
    "mlx": transcribe_with_mlx,
    "faster-whisper": transcribe_with_faster_whisper,
}


def transcribe(
    audio: Path,
    backend: str,
    model: str,
    language: str | None = None,
    initial_prompt: str | None = None,
) -> dict[str, Any]:
    options: dict[str, Any] = {
        "task": "transcribe",
        "word_timestamps": True,
        "hallucination_silence_threshold": 2.0,
    }
    if language:
        options["language"] = language
    if initial_prompt:
        options["initial_prompt"] = initial_prompt
    return TRANSCRIBERS[backend](audio, model, options)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--audio", required=True, type=Path)
    parser.add_argument("--json-output", required=True, type=Path)
    parser.add_argument("--markdown-output", required=True, type=Path)
    parser.add_argument(
        "--backend",
        choices=["auto", *DEFAULT_MODELS],
        default="auto",
        help="auto prefers mlx on Apple Silicon and faster-whisper elsewhere",
    )
    parser.add_argument(
        "--model", help="Backend-specific model name; defaults to large-v3-turbo"
    )
    parser.add_argument(
        "--language",
        default="auto",
        help="ISO language code or 'auto' for Whisper language detection",
    )
    parser.add_argument(
        "--initial-prompt",
        help="Optional course vocabulary hint; never include credentials",
    )
    parser.add_argument("--duration", type=float)
    parser.add_argument("--ffprobe", default="ffprobe")
    args = parser.parse_args()

    backend = resolve_backend(args.backend)
    model = args.model or DEFAULT_MODELS[backend]
    duration = args.duration or probe_duration(args.audio, args.ffprobe)
    language = None if args.language.casefold() == "auto" else args.language
    result = transcribe(
        args.audio,
        backend,
        model,
        language=language,
        initial_prompt=args.initial_prompt,
    )
    accepted, rejected = sanitize_segments(result.get("segments", []), duration)

    args.json_output.parent.mkdir(parents=True, exist_ok=True)
    args.markdown_output.parent.mkdir(parents=True, exist_ok=True)
    args.json_output.write_text(
        json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    args.markdown_output.write_text(
        render_markdown(
            args.audio, backend, model, duration, accepted, rejected
        ),
        encoding="utf-8",
    )

    summary = {
        "backend": backend,
        "model": model,
        "language": result.get("language"),
        "duration_seconds": duration,
        "accepted_segments": len(accepted),
        "rejected_segments": len(rejected),
        "json_output": str(args.json_output),
        "markdown_output": str(args.markdown_output),
    }
    print(json.dumps(summary, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
