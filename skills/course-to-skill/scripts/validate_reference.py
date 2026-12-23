#!/usr/bin/env python3
"""Validate the structure and audit markers of a distilled course reference."""

from __future__ import annotations

import argparse
import json
import re
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path


@dataclass(frozen=True)
class ReferenceFormat:
    """Fixed headings and labels of one supported reference format."""

    provenance: str
    essence: str
    content: str
    application: str
    gaps: str
    provenance_fields: tuple[str, ...]
    essence_labels: tuple[str, ...]
    derived_label: str
    numbers_heading: str

    @property
    def headings(self) -> tuple[str, ...]:
        return (
            self.provenance,
            self.essence,
            self.content,
            self.application,
            self.gaps,
        )


ENGLISH_FORMAT = ReferenceFormat(
    provenance="## Provenance and status",
    essence="## Operational essence",
    content="## Supported content",
    application="## Editorial application",
    gaps="## Gaps and review",
    provenance_fields=(
        "**Duration:**",
        "**Transcript status:**",
        "**Distillation status:**",
        "**Title source:**",
        "**Type:**",
        "**Coverage:**",
    ),
    essence_labels=("decision", "action", "model"),
    derived_label="derived",
    numbers_heading="### Numbers and limits",
)
# References created before the English format remain valid.
LEGACY_PORTUGUESE_FORMAT = ReferenceFormat(
    provenance="## Proveniência e estado",
    essence="## Essência operacional",
    content="## Conteúdo sustentado",
    application="## Aplicação editorial",
    gaps="## Lacunas e revisão",
    provenance_fields=(
        "**Duração:**",
        "**Estado da transcrição:**",
        "**Estado da destilação:**",
        "**Origem do título:**",
        "**Tipo:**",
        "**Cobertura:**",
    ),
    essence_labels=("decisão", "ação", "modelo"),
    derived_label="derivado",
    numbers_heading="### Números e limites",
)
FORMATS = (ENGLISH_FORMAT, LEGACY_PORTUGUESE_FORMAT)
TRANSCRIPT_HEADINGS = ("## Transcript", "## Transcrição")

# Both marker languages map to one canonical name so that a reference and its
# transcript can be compared even when they use different formats.
UNCERTAINTY_MARKERS = {
    "inaudible": "inaudible",
    "ambiguous": "ambiguous",
    "lost visual reference": "lost visual reference",
    "missing steps": "missing steps",
    "inaudível": "inaudible",
    "ambíguo": "ambiguous",
    "referência visual perdida": "lost visual reference",
    "lacuna de passos": "missing steps",
}
UNCERTAINTY_PATTERN = re.compile(
    r"\[(" + "|".join(UNCERTAINTY_MARKERS) + r"|\?[^\]]+)\]"
)
CLOCK = r"(?:(\d{1,2}):)?(\d{1,2}):(\d{2})"
TIMESTAMP_PATTERN = re.compile(rf"\[{CLOCK}(?:[–-]{CLOCK})?\]")
NUMBER_WORD_PATTERN = re.compile(
    r"\b(?:zero|one|two|three|four|five|six|seven|eight|nine|ten|eleven|"
    r"twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|"
    r"twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|"
    r"thousand|million|billion|trillion|"
    r"um|uma|dois|duas|três|quatro|cinco|seis|sete|oito|nove|"
    r"dez|onze|doze|treze|catorze|quatorze|quinze|dezesseis|dezessete|"
    r"dezoito|dezenove|vinte|trinta|quarenta|cinquenta|sessenta|setenta|"
    r"oitenta|noventa|cem|cento|duzentos|duzentas|trezentos|trezentas|"
    r"quatrocentos|quatrocentas|quinhentos|quinhentas|seiscentos|"
    r"seiscentas|setecentos|setecentas|oitocentos|oitocentas|novecentos|"
    r"novecentas|mil|milhão|milhões|bilhão|bilhões|trilhão|trilhões)\b",
    re.IGNORECASE,
)
# Scale word -> (multiplier, decimal separator used in that language).
NUMBER_SCALES = {
    "thousand": (10**3, "."),
    "million": (10**6, "."),
    "billion": (10**9, "."),
    "trillion": (10**12, "."),
    "mil": (10**3, ","),
    "milhão": (10**6, ","),
    "milhões": (10**6, ","),
    "bilhão": (10**9, ","),
    "bilhões": (10**9, ","),
    "trilhão": (10**12, ","),
    "trilhões": (10**12, ","),
}
# Case-sensitive: "5M" is five million, "5m" is usually five metres.
SCALE_SUFFIXES = {"K": 10**3, "k": 10**3, "M": 10**6, "B": 10**9}
SECRET_PATTERNS = [
    re.compile(r"api_key=", re.IGNORECASE),
    re.compile(r"access_token=", re.IGNORECASE),
    re.compile(r"authorization\s*:", re.IGNORECASE),
]
TECHNICAL_METADATA_NUMBER_PATTERN = re.compile(
    r"(?:rejected\s+(?:ASR\s+)?segments?|(?:engine|model)\s+version|"
    r"curriculum\s+order|segmentos?\s+(?:ASR\s+)?rejeitados?|versão\s+do\s+(?:motor|modelo)|"
    r"ordem\s+curricular|lesson\s+id)",
    re.IGNORECASE,
)


def section(text: str, heading: str, next_heading: str | None) -> str:
    start = text.find(heading)
    if start < 0:
        return ""
    start += len(heading)
    end = text.find(next_heading, start) if next_heading else len(text)
    return text[start : end if end >= 0 else len(text)]


def detect_format(text: str) -> ReferenceFormat:
    """Return the format whose headings match best; English wins a tie."""
    return max(FORMATS, key=lambda item: sum(h in text for h in item.headings))


def clock_seconds(hours: str | None, minutes: str, seconds: str) -> int:
    return int(hours or 0) * 3600 + int(minutes) * 60 + int(seconds)


def parse_duration_seconds(text: str) -> int | None:
    match = re.search(
        rf"\*\*(?:Duration|Duração(?: aproximada)?):\*\*\s*{CLOCK}", text
    )
    return clock_seconds(*match.groups()) if match else None


def timestamp_seconds(text: str) -> list[int]:
    values = []
    for match in TIMESTAMP_PATTERN.finditer(text):
        values.append(clock_seconds(*match.group(1, 2, 3)))
        if match.group(5) is not None:
            values.append(clock_seconds(*match.group(4, 5, 6)))
    return values


def uncertainty_markers(text: str) -> set[str]:
    return {
        UNCERTAINTY_MARKERS.get(marker, marker)
        for marker in UNCERTAINTY_PATTERN.findall(text)
    }


def canonical_number(value: str, decimal_separator: str | None = None) -> str:
    """Render a number without grouping and with "." as decimal separator.

    Without a known decimal separator, groups of exactly three digits are read
    as thousands, so "40,000" and "40.000" are the same number.
    """
    grouping = {".": ",", ",": "."}.get(decimal_separator or "", ".,")
    if re.fullmatch(rf"[1-9]\d{{0,2}}(?:([{grouping}])\d{{3}})(?:\1\d{{3}})*", value):
        return re.sub(r"[.,]", "", value)
    separators = re.findall(r"[.,]", value)
    if len(separators) > 1 and separators[-1] != separators[0]:
        head, _, tail = value.rpartition(separators[-1])
        value = re.sub(r"[.,]", "", head) + "." + tail
    elif len(separators) > 1:
        return value.replace(",", ".")
    rendered = format(Decimal(value.replace(",", ".")), "f")
    return rendered.rstrip("0").rstrip(".") if "." in rendered else rendered


def scaled_number(value: str, scale: int, decimal_separator: str | None) -> str:
    canonical = canonical_number(value, decimal_separator)
    if canonical.count(".") > 1:
        return canonical
    return canonical_number(format(Decimal(canonical) * scale, "f"), ".")


def normalized_numbers(text: str) -> set[str]:
    scrubbed = text
    for heading in TRANSCRIPT_HEADINGS:
        parts = re.split(rf"^{heading}[ \t]*$", scrubbed, maxsplit=1, flags=re.M)
        if len(parts) == 2:
            scrubbed = parts[1]
            break
    else:
        layout = detect_format(scrubbed)
        if layout.provenance in scrubbed and layout.essence in scrubbed:
            provenance = section(scrubbed, layout.provenance, layout.essence)
            scrubbed = scrubbed.replace(provenance, "")
    scrubbed = TIMESTAMP_PATTERN.sub("", scrubbed)
    scrubbed = re.sub(
        r"\b[A-Z]{1,4}\d{1,4}-[A-Z]{1,4}\d{1,4}\b",
        "",
        scrubbed,
        flags=re.IGNORECASE,
    )
    scrubbed = re.sub(r"\b(?:Section|Seção)\s+\d+", "", scrubbed)
    scrubbed = re.sub(
        r"\b(?:Lesson|Aula)\s+\d+", "", scrubbed, flags=re.IGNORECASE
    )
    number = r"(?<![A-Za-z0-9.,])(\d+(?:[.,]\d+)*)"
    scrubbed = re.sub(
        number + r"\s+(?:times|vezes)\b", r"\1x", scrubbed, flags=re.IGNORECASE
    )
    scrubbed = re.sub(
        number + r"\s+(?:percent|per\s+cent|por\s+cento)\b",
        r"\1%",
        scrubbed,
        flags=re.IGNORECASE,
    )

    def expand_scale_word(match: re.Match[str]) -> str:
        scale, decimal_separator = NUMBER_SCALES[match.group(2).casefold()]
        return scaled_number(match.group(1), scale, decimal_separator)

    scrubbed = re.sub(
        number + r"\+?(?:\s+|\s*\|\s*)(" + "|".join(NUMBER_SCALES) + r")\b",
        expand_scale_word,
        scrubbed,
        flags=re.IGNORECASE,
    )
    scrubbed = re.sub(
        number + r"([KkMB])\b",
        lambda match: scaled_number(
            match.group(1), SCALE_SUFFIXES[match.group(2)], None
        ),
        scrubbed,
    )
    tokens = re.findall(
        r"(?<![A-Za-z])(\d+(?:[.,]\d+)*)(%|x)?(?![A-Za-z])", scrubbed
    )
    return {canonical_number(value) + suffix for value, suffix in tokens}


def material_lines_without_evidence(content: str) -> list[str]:
    missing: list[str] = []
    lines = content.splitlines()
    for index, line in enumerate(lines):
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or stripped.startswith("```"):
            continue
        if stripped.startswith("|"):
            separator_characters = set(
                stripped.replace("|", "").replace(":", "").strip()
            )
            if separator_characters <= {"-", " "}:
                continue
            next_line = lines[index + 1].strip() if index + 1 < len(lines) else ""
            if next_line.startswith("|") and "---" in next_line:
                continue
            material = True
        else:
            material = bool(
                re.match(r"^(?:-\s+|\d+\.\s+|\*\*[^*]+\*\*\s+(?:—|:))", stripped)
            )
        if material and not TIMESTAMP_PATTERN.search(stripped):
            missing.append(stripped[:100])
    return missing


def number_values_written_as_words(content: str, heading: str) -> list[str]:
    start = content.find(heading)
    if start < 0:
        return []
    block = content[start + len(heading) :]
    next_heading = block.find("\n### ")
    if next_heading >= 0:
        block = block[:next_heading]

    invalid: list[str] = []
    for line in block.splitlines():
        if not line.strip().startswith("|"):
            continue
        cells = [cell.strip() for cell in line.split("|")[1:-1]]
        if len(cells) < 5 or cells[2] in {"Stated value", "Valor dito", "---", "---:"}:
            continue
        if NUMBER_WORD_PATTERN.search(cells[2]):
            invalid.append(cells[2])
    return invalid


def technical_metadata_rows_with_timestamps(content: str) -> list[str]:
    invalid: list[str] = []
    for line in content.splitlines():
        if not line.strip().startswith("|") or not TIMESTAMP_PATTERN.search(line):
            continue
        cells = [cell.strip() for cell in line.split("|")[1:-1]]
        if len(cells) < 5 or cells[1] in {"Item", "---"}:
            continue
        if TECHNICAL_METADATA_NUMBER_PATTERN.search(" ".join(cells[:4])):
            invalid.append(cells[1])
    return invalid


def validate(
    lesson_text: str,
    transcript_text: str | None = None,
    strict_numbers: bool = False,
) -> dict[str, list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    layout = detect_format(lesson_text)

    for heading in layout.headings:
        if heading not in lesson_text:
            errors.append(f"missing heading: {heading}")

    provenance = section(lesson_text, layout.provenance, layout.essence)
    for field in layout.provenance_fields:
        if field not in provenance:
            errors.append(f"missing provenance field: {field}")

    if "TODO" in lesson_text:
        errors.append("lesson contains TODO placeholder")

    for pattern in SECRET_PATTERNS:
        if pattern.search(lesson_text):
            errors.append(f"lesson contains secret-like pattern: {pattern.pattern}")

    essence = section(lesson_text, layout.essence, layout.content)
    essence_bullets = [line for line in essence.splitlines() if line.startswith("- ")]
    bullet_count = len(essence_bullets)
    if bullet_count > 3:
        errors.append(f"essence has {bullet_count} bullets; maximum is 3")
    elif bullet_count == 0 and layout.essence in lesson_text:
        errors.append("essence has no bullets")
    essence_label = re.compile(rf"^- \[(?:{'|'.join(layout.essence_labels)})\]\s+")
    for line in essence_bullets:
        if not essence_label.match(line):
            errors.append(
                f"essence bullet is missing a type label: {line[:100]}"
            )
        if not TIMESTAMP_PATTERN.search(line):
            errors.append(f"essence bullet is missing temporal evidence: {line[:100]}")

    content = section(lesson_text, layout.content, layout.application)
    for line in material_lines_without_evidence(content):
        errors.append(f"material content is missing temporal evidence: {line}")
    for value in number_values_written_as_words(content, layout.numbers_heading):
        errors.append(f"number table value must use digits: {value}")
    for item in technical_metadata_rows_with_timestamps(content):
        errors.append(
            "technical metadata must not cite spoken timestamp as evidence: " + item
        )

    application = section(lesson_text, layout.application, layout.gaps)
    application_bullets = [
        line for line in application.splitlines() if line.startswith("- ")
    ]
    for line in application_bullets:
        if not re.match(rf"^- \[{layout.derived_label}\]\s+", line):
            errors.append(
                f"application bullet is missing [{layout.derived_label}]: {line[:100]}"
            )
        if not TIMESTAMP_PATTERN.search(line):
            errors.append(
                f"application bullet is missing temporal evidence: {line[:100]}"
            )

    artificial = re.search(
        r"BECAUSE\s+(?:is\s+)?not\s+stated|PORQUE\s+não\s+informado",
        lesson_text,
        re.IGNORECASE,
    )
    if artificial:
        errors.append(f"lesson contains artificial causality: {artificial.group(0)}")

    duration = parse_duration_seconds(lesson_text)
    if duration is None:
        warnings.append("duration was not found in MM:SS or HH:MM:SS format")
    else:
        for value in timestamp_seconds(lesson_text):
            if value > duration:
                errors.append(
                    f"timestamp {value}s exceeds declared duration {duration}s"
                )

    if transcript_text is not None:
        transcript_markers = uncertainty_markers(transcript_text)
        lesson_markers = uncertainty_markers(lesson_text)
        missing_markers = sorted(transcript_markers - lesson_markers)
        if missing_markers:
            errors.append(
                "uncertainty markers missing from lesson: " + ", ".join(missing_markers)
            )

        missing_numbers = sorted(
            normalized_numbers(transcript_text) - normalized_numbers(lesson_text)
        )
        if missing_numbers:
            message = "numbers possibly missing from lesson: " + ", ".join(
                missing_numbers
            )
            (errors if strict_numbers else warnings).append(message)

    return {"errors": errors, "warnings": warnings}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--reference", required=True, type=Path)
    parser.add_argument("--transcript", type=Path)
    parser.add_argument("--strict-numbers", action="store_true")
    args = parser.parse_args()

    lesson_text = args.reference.read_text(encoding="utf-8")
    transcript_text = (
        args.transcript.read_text(encoding="utf-8") if args.transcript else None
    )
    result = validate(lesson_text, transcript_text, args.strict_numbers)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 1 if result["errors"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
