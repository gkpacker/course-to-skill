# Distillation template v2

Separate two layers in the same document:

1. **Supported content:** statements recoverable from the audio, always traceable by timestamp.
2. **Editorial application:** inferences that help route the skill, always marked `[derived]`.

Do not fill a fixed grid just for symmetry. The core below is required; content blocks depend on the lesson type.

Headings, field names, labels, and markers are fixed and stay in English, because the validator matches them. The content itself may be in the course language.

## Required core

### `## Provenance and status`

Record the course, phase, order, `lesson_id`, title, transcript artifact, source scope, and any open uncertainty markers. The validator requires these fields, spelled exactly like this:

```text
- **Duration:** 12:34 (or 01:12:34)
- **Transcript status:** reviewed
- **Distillation status:** validated
- **Title source:** portal | stated in audio | [inferred]
- **Type:** conceptual | procedural | case study | mixed
- **Coverage:** complete | partial
```

Never include credentials, player query strings, or signed URLs.

Curriculum metadata from the portal may fill in course, phase, order, `lesson_id`, and title. Identify it as metadata; it does not authorize completing the lesson's semantic content. An inferred operational title can be explained separately, but the main title must stay aligned with the official inventory.

### `## Operational essence`

Use 1 to 3 bullets. Each bullet must:

- start with `[decision]`, `[action]`, or `[model]`;
- describe only a capability supported by the lesson;
- end with a timestamp or interval, for example `[04:31–05:32]`.

Do not promise mastery of something the lesson only announces for later videos.

### `## Supported content`

Include only the applicable blocks described below. Tie each material statement to the smallest audio interval that supports it.

### `## Editorial application`

Translate the content into useful triggers for an agent without attributing them to the instructor. Organize as needed into `Problems it addresses`, `Required inputs`, `Possible outputs`, and `Do not use when`.

Every bullet in this section must start with `[derived]` and end with a timestamp or interval. The timestamp points to the content that makes the inference reasonable.

### `## Gaps and review`

Record the passage, marker, operational impact, review action, and whether the issue blocks publication. Also include steps, causes, criteria, or contraindications that were not taught.

## Conditional content blocks

### Concepts and distinctions

Use when the course defines a term or separates concepts that are often confused. Format:

```text
**Term** — faithful definition. Explicitly supported practical consequence. [02:24–03:20]
```

Do not add a practical consequence that was not stated.

### Procedures

Use only when there is a sequence of actions. Keep the order, one action per step, and timestamps. Mark `[missing steps]` or `[lost visual reference]` at the exact point. Record an `Expected result` only when the audio describes one.

Omit this block in a conceptual lesson; do not write boilerplate such as "no procedure".

### Rules and decision criteria

Classify each as `[explicit rule]`, `[explicit heuristic]`, or `[explicit opinion]`. Use `IF/THEN/BECAUSE` only when situation, action, and reason are all supported. If the reason is not spoken, omit `BECAUSE` and record the causality as a gap.

Never write a placeholder reason, and never promote an editorial synthesis to a course rule.

### Examples and evidence

Separate examples from operational parameters. Record the context, contrast, and point demonstrated without generalizing beyond the spoken conclusion.

### Numbers and limits

Preserve every spoken number under the heading `### Numbers and limits`, classified by its role:

| Role | Examples |
|---|---|
| operational parameter | limit, range, duration, or value used to execute |
| example/evidence | price, comparison, or result used to support a point |
| credential/context | years of experience, size, or other contextual data |
| structure | number of steps, perspectives, or categories |

Use this table:

```text
| Role | Item | Stated value | Unit/context | Evidence |
|---|---|---:|---|---|
```

Never treat an example price as a recommendation or parameter by default.

Normalize spoken numbers to digits: `twenty percent` → `20%`, `four times` → `4x`. Preserve the stated unit. Use `[unit not stated]` when needed and `[?25]` when the value is acoustically uncertain.

Do not put numbers in this table that exist only in technical metadata, such as model version, ASR segment count, or curriculum order. Do not present an editorial count as a `Stated value` when the audio only lists items without saying the total.

### Diagnosis and failures

Record only the supported components among `Symptom`, `Cause`, and `Fix`. Do not require all three. A missing cause does not authorize deducing it.

## Evidence conventions

- Use `[MM:SS]` for a point and `[MM:SS–MM:SS]` for an interval. After the first hour, use `[HH:MM:SS]`; one interval may mix both forms, as in `[59:50–01:05:32]`.
- Prefer the smallest interval that supports the complete statement.
- Keep `[inaudible]`, `[?term]`, `[ambiguous]`, `[lost visual reference]`, and `[missing steps]` next to the affected statement.
- Record confirmed spelling normalizations in the review log; do not remove uncertainty silently.
- Do not copy the whole transcript. The distillation must stay verifiable without duplicating the raw layer.

## Legacy format

The validator still accepts references written with the original Portuguese headings, labels, and markers. Do not mix the two formats in one reference, and use the English format for new references.
