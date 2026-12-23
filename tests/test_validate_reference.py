from __future__ import annotations

import unittest

from _loader import load_script

validate_reference = load_script("validate_reference")

CONCEPT = "**Concept** — supported definition. [00:01–00:10]"
ESSENCE = "- [model] Distinguish two concepts. [00:01–00:10]"
APPLICATION = "- [derived] Use to tell the concepts apart. [00:01–00:10]"

VALID_LESSON = f"""# Test lesson

## Provenance and status

- **Duration:** 01:00
- **Transcript status:** reviewed
- **Distillation status:** validated
- **Title source:** portal
- **Type:** conceptual
- **Coverage:** complete

## Operational essence

{ESSENCE}

## Supported content

{CONCEPT}

## Editorial application

{APPLICATION}

## Gaps and review

No material gaps.
"""

LEGACY_LESSON = """# Aula de teste

## Proveniência e estado

- **Duração:** 01:00
- **Estado da transcrição:** revisada
- **Estado da destilação:** validada
- **Origem do título:** portal
- **Tipo:** conceitual
- **Cobertura:** completa

## Essência operacional

- [modelo] Distinguir dois conceitos. [00:01–00:10]

## Conteúdo sustentado

**Conceito** — definição sustentada. [00:01–00:10]

## Aplicação editorial

- [derivado] Usar para distinguir os conceitos. [00:01–00:10]

## Lacunas e revisão

Nenhuma lacuna material.
"""


def number_table(row: str) -> str:
    return f"""### Numbers and limits

| Role | Item | Stated value | Unit/context | Evidence |
|---|---|---:|---|---|
{row}"""


class ValidateReferenceTest(unittest.TestCase):
    def assert_error(self, result: dict[str, list[str]], fragment: str) -> None:
        self.assertTrue(
            any(fragment in error for error in result["errors"]), result["errors"]
        )

    def assert_numbers(self, text: str, expected: set[str]) -> None:
        self.assertEqual(validate_reference.normalized_numbers(text), expected)

    def test_valid_reference_passes_structural_validation(self) -> None:
        result = validate_reference.validate(VALID_LESSON)
        self.assertEqual(result, {"errors": [], "warnings": []})

    def test_legacy_portuguese_reference_remains_valid(self) -> None:
        result = validate_reference.validate(LEGACY_LESSON)
        self.assertEqual(result, {"errors": [], "warnings": []})

    def test_legacy_reference_keeps_its_own_rules(self) -> None:
        lesson = LEGACY_LESSON.replace("[derivado]", "[derived]")
        self.assert_error(
            validate_reference.validate(lesson),
            "application bullet is missing [derivado]",
        )

    def test_detects_missing_heading_and_too_many_essence_bullets(self) -> None:
        lesson = VALID_LESSON.replace("## Gaps and review", "## Review")
        lesson = lesson.replace(
            ESSENCE,
            "\n".join(f"- [action] Run action {i}. [00:01]" for i in range(4)),
        )
        result = validate_reference.validate(lesson)
        self.assert_error(result, "missing heading")
        self.assert_error(result, "essence has 4 bullets")

    def test_requires_evidence_and_labels_for_synthesis(self) -> None:
        lesson = VALID_LESSON.replace(ESSENCE, "- Distinguish two concepts.")
        lesson = lesson.replace(APPLICATION, "- Use to tell the concepts apart.")
        result = validate_reference.validate(lesson)
        self.assert_error(result, "essence bullet is missing a type label")
        self.assert_error(result, "application bullet is missing [derived]")
        self.assert_error(result, "missing temporal evidence")

    def test_detects_material_content_without_evidence(self) -> None:
        lesson = VALID_LESSON.replace(CONCEPT, "**Concept** — no evidence.")
        self.assert_error(
            validate_reference.validate(lesson),
            "material content is missing temporal evidence",
        )

    def test_detects_artificial_causality(self) -> None:
        for sentence in (
            "IF something THEN act BECAUSE not stated.",
            "SE algo ENTÃO faça algo PORQUE não informado.",
        ):
            with self.subTest(sentence=sentence):
                self.assert_error(
                    validate_reference.validate(f"{VALID_LESSON}\n{sentence}\n"),
                    "artificial causality",
                )

    def test_detects_timestamp_after_duration(self) -> None:
        lesson = VALID_LESSON.replace("[00:01–00:10]", "[00:01–01:01]", 1)
        self.assert_error(
            validate_reference.validate(lesson), "exceeds declared duration"
        )

    def test_accepts_timestamps_after_the_first_hour(self) -> None:
        lesson = VALID_LESSON.replace("01:00", "01:30:00").replace(
            "[00:01–00:10]", "[59:50–01:05:32]"
        )
        transcript = "## Transcript\n\n[01:05:32] The limit was not discussed."
        result = validate_reference.validate(lesson, transcript, strict_numbers=True)
        self.assertEqual(result, {"errors": [], "warnings": []})

        self.assert_error(
            validate_reference.validate(lesson.replace("01:05:32", "01:30:01")),
            "timestamp 5401s exceeds declared duration 5400s",
        )

    def test_detects_removed_uncertainty_marker(self) -> None:
        for marker in ("[?Name]", "[inaudible]", "[inaudível]"):
            with self.subTest(marker=marker):
                self.assert_error(
                    validate_reference.validate(
                        VALID_LESSON, f"[00:01] The tool {marker} is blue."
                    ),
                    "uncertainty markers missing",
                )

    def test_uncertainty_markers_match_across_formats(self) -> None:
        lesson = VALID_LESSON.replace(CONCEPT, f"{CONCEPT} [missing steps]")
        result = validate_reference.validate(lesson, "[00:01] Mix. [lacuna de passos]")
        self.assertEqual(result["errors"], [])

    def test_strict_numbers_promotes_warning_to_error(self) -> None:
        transcript = "[00:01] The value is 37%."
        lenient = validate_reference.validate(VALID_LESSON, transcript)
        self.assertEqual(lenient["errors"], [])
        self.assertEqual(len(lenient["warnings"]), 1)
        self.assert_error(
            validate_reference.validate(VALID_LESSON, transcript, strict_numbers=True),
            "numbers possibly missing",
        )

    def test_normalizes_spoken_numbers(self) -> None:
        cases = {
            "It takes 12 times longer.": {"12x"},
            "Leva 12 vezes mais.": {"12x"},
            "It is 15 percent sugar.": {"15%"},
            "Tem 15 por cento de sal.": {"15%"},
            "About 25 thousand seeds.": {"25000"},
            "Cerca de 25 mil sementes.": {"25000"},
            "Roughly 25,000 seeds.": {"25000"},
            "Cerca de 25.000 sementes.": {"25000"},
            "Weighs 1,234.50 grams.": {"1234.5"},
            "Pesa 1.234,50 gramas.": {"1234.5"},
            "It costs $2.5 million.": {"2500000"},
            "Custa R$ 2,5 milhões.": {"2500000"},
            "It costs $2.5M or 300k.": {"2500000", "300000"},
            "A 1.250 million estimate.": {"1250000"},
            "Uma estimativa de 1.250 milhões.": {"1250000000"},
            "Use 0.125 litres.": {"0.125"},
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                self.assert_numbers(f"[00:01] {text}", expected)

    def test_does_not_confuse_decimals_with_integers(self) -> None:
        lesson = VALID_LESSON.replace(CONCEPT, "**Dose** — use 15 g. [00:01]")
        self.assert_error(
            validate_reference.validate(
                lesson, "[00:01] Use 1.5 g.", strict_numbers=True
            ),
            "numbers possibly missing from lesson: 1.5",
        )

    def test_normalizes_scales_split_across_markdown_table_cells(self) -> None:
        self.assert_numbers("| example | seeds | 2.5 | million | [00:01] |", {"2500000"})
        self.assert_numbers("| exemplo | sementes | 2,5 | milhões | [00:01] |", {"2500000"})
        self.assert_numbers("| example | seeds | 30+ | million | [00:01] |", {"30000000"})

    def test_number_comparison_ignores_asr_metadata_and_alphanumeric_terms(self) -> None:
        for title, heading in (
            ("Automatic segmented transcript", "## Transcript"),
            ("Transcrição segmentada automática", "## Transcrição"),
        ):
            with self.subTest(heading=heading):
                self.assert_numbers(
                    f"# {title}\n\n- File: `S01-L001.m4a`\n- Rejected: 3\n\n"
                    f"{heading}\n\n[00:01] The H2O level rose 15%.",
                    {"15%"},
                )

    def test_rejects_number_words_in_value_column(self) -> None:
        for value in ("twelve times", "doze vezes"):
            with self.subTest(value=value):
                row = f"| example | comparison | {value} | longer | [00:01] |"
                self.assert_error(
                    validate_reference.validate(
                        VALID_LESSON.replace(CONCEPT, number_table(row))
                    ),
                    "number table value must use digits",
                )

    def test_rejects_spoken_timestamp_as_technical_metadata_evidence(self) -> None:
        row = "| structure | rejected ASR segments | 3 | metadata | [00:01] |"
        self.assert_error(
            validate_reference.validate(
                VALID_LESSON.replace(CONCEPT, number_table(row))
            ),
            "technical metadata must not cite spoken timestamp",
        )


if __name__ == "__main__":
    unittest.main()
