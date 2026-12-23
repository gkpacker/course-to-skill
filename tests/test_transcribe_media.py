from __future__ import annotations

import sys
import unittest
from pathlib import Path
from types import ModuleType, SimpleNamespace
from unittest import mock

from _loader import load_script

transcribe_media = load_script("transcribe_media")


class TranscribeMediaTest(unittest.TestCase):
    def resolve(
        self, requested: str, system: str, machine: str, installed: set[str]
    ) -> str:
        with (
            mock.patch.object(transcribe_media.platform, "system", lambda: system),
            mock.patch.object(transcribe_media.platform, "machine", lambda: machine),
            mock.patch.object(
                transcribe_media, "is_installed", lambda name: name in installed
            ),
        ):
            return transcribe_media.resolve_backend(requested)

    def test_formats_short_and_long_timestamps(self) -> None:
        self.assertEqual(transcribe_media.format_timestamp(65.9), "01:05")
        self.assertEqual(transcribe_media.format_timestamp(3661), "01:01:01")

    def test_rejects_segments_at_duration_and_duplicates(self) -> None:
        segments = [
            {"start": 0, "end": 2, "text": " First passage. "},
            {"start": 2, "end": 4, "text": "First passage."},
            {"start": 4, "end": 6, "text": "Second passage."},
            {"start": 10, "end": 12, "text": "Trailing hallucination."},
        ]
        accepted, rejected = transcribe_media.sanitize_segments(segments, 10)
        self.assertEqual(
            [item["text"] for item in accepted], ["First passage.", "Second passage."]
        )
        self.assertEqual(
            [item["reason"] for item in rejected],
            ["consecutive_duplicate", "starts_at_or_after_duration"],
        )

    def test_renders_auditable_markdown(self) -> None:
        markdown = transcribe_media.render_markdown(
            Path("lesson.m4a"),
            "mlx",
            "test-model",
            65,
            [{"start": 1, "end": 2, "text": "Content."}],
            [{"reason": "empty", "segment": {}}],
        )
        self.assertIn("- Backend: `mlx`", markdown)
        self.assertIn("- Duration: 01:05", markdown)
        self.assertIn("Automatically rejected segments: 1", markdown)
        self.assertIn("## Transcript\n\n[00:01] Content.", markdown)

    def test_auto_backend_depends_on_platform_and_installation(self) -> None:
        both = {"mlx", "faster-whisper"}
        self.assertEqual(self.resolve("auto", "Darwin", "arm64", both), "mlx")
        self.assertEqual(
            self.resolve("auto", "Darwin", "arm64", {"faster-whisper"}),
            "faster-whisper",
        )
        self.assertEqual(self.resolve("auto", "Linux", "x86_64", both), "faster-whisper")

    def test_missing_backend_names_the_package_to_install(self) -> None:
        with self.assertRaisesRegex(RuntimeError, "--with mlx-whisper"):
            self.resolve("auto", "Darwin", "arm64", set())
        with self.assertRaisesRegex(RuntimeError, "--with faster-whisper"):
            self.resolve("auto", "Windows", "AMD64", set())
        with self.assertRaisesRegex(RuntimeError, "--with mlx-whisper"):
            self.resolve("mlx", "Darwin", "arm64", {"faster-whisper"})

    def test_faster_whisper_output_matches_raw_contract(self) -> None:
        segment = SimpleNamespace(
            id=1,
            start=0.0,
            end=1.5,
            text=" Hello.",
            avg_logprob=-0.1,
            no_speech_prob=0.01,
            compression_ratio=1.0,
            words=[SimpleNamespace(word=" Hello.", start=0.0, end=1.5, probability=0.9)],
        )
        model = mock.Mock()
        model.transcribe.return_value = (iter([segment]), SimpleNamespace(language="en"))
        module = ModuleType("faster_whisper")
        module.WhisperModel = mock.Mock(return_value=model)
        with (
            mock.patch.dict(sys.modules, {"faster_whisper": module}),
            mock.patch.object(transcribe_media, "decode_audio", lambda audio: [0.0]),
        ):
            result = transcribe_media.transcribe(
                Path("lesson.m4a"), "faster-whisper", "tiny", language="en"
            )
        self.assertEqual(result["language"], "en")
        self.assertEqual(result["text"], " Hello.")
        self.assertEqual(result["segments"][0]["words"][0]["probability"], 0.9)
        self.assertEqual(model.transcribe.call_args.kwargs["language"], "en")


if __name__ == "__main__":
    unittest.main()
