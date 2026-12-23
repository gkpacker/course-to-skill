---
name: course-to-skill
description: Initialize and operate an auditable pipeline that turns authorized course media into reviewed transcripts, evidence-backed references, and an installable knowledge skill for AI agents. Use when asked to scaffold a private or public course repository, inventory lessons, transcribe local audio or video with Whisper, review ASR, distill lessons with timestamps, validate references, or package validated knowledge without bundling raw media.
license: MIT
---

# Course to Skill

Build a knowledge skill from authorized course material. Keep the auditable evidence separate from the operational layer that gets installed.

## Choose the operation

- **Initialize a project:** read [repository-visibility.md](references/repository-visibility.md) and run `scripts/init_course_repo.py`.
- **Inventory or process lessons:** read [pipeline.md](references/pipeline.md), [manifest-schema.md](references/manifest-schema.md), and [provider-adapters.md](references/provider-adapters.md).
- **Review and distill:** read [pipeline.md](references/pipeline.md), [lesson-template.md](references/lesson-template.md), and [quality-gates.md](references/quality-gates.md).
- **Organize the result:** use [project-layout.md](references/project-layout.md).

## Process a lesson

1. Confirm that the user has access to the material and is authorized to process it.
2. Record the lesson in the manifest without cookies, tokens, signed URLs, or authentication headers.
3. Resolve the media through an authorized adapter and keep credentials in memory only.
4. Convert the media to a local audio file when needed.
5. Transcribe with `scripts/transcribe_media.py`, preserving the raw JSON before any correction.
6. Create a reviewed transcript without filling in missing content.
7. Distill exclusively from the reviewed transcript.
8. Validate with `scripts/validate_reference.py --strict-numbers`.
9. Copy only approved references into the generated knowledge skill.
10. Update the `problem → reference` index and the manifest status.

## Language

Keep the headings, labels, and markers from [lesson-template.md](references/lesson-template.md) in English: the validator depends on them. Write the lesson content in the course language unless the user asks for another one.

## Model routing

Apply the policy in [pipeline.md](references/pipeline.md): media handling, ASR, and deterministic validation stay local. Use the economical tier only for high-volume mechanical cleanup, the balanced tier for review and distillation, and the strong tier for sampled audits, exceptions, and final synthesis. Never replace structural or semantic gates with a model's judgment. Calibrate changes with the A/B protocol in [quality-gates.md](references/quality-gates.md).

## Run the scripts

In the commands below, `SKILL_DIR` is the directory that contains this `SKILL.md`. Replace it with the real path. Run the commands from the course repository so that `state/`, `corpus/`, and `skills/` resolve there.

### Initialize a course repository

Private is the default:

```bash
python3 SKILL_DIR/scripts/init_course_repo.py \
  --title "Course title" \
  --output /path/to/course-skills \
  --visibility private
```

Use `--visibility public` to prepare a public repository that excludes course content.

The scaffold neither creates nor publishes a remote repository. Follow the checklist printed by the command and confirm again before creating anything public.

### Transcribe local media

Normalize local video or audio:

```bash
python3 SKILL_DIR/scripts/extract_local_audio.py \
  --input state/media/S01-L001.mp4 \
  --output state/audio/S01-L001.m4a
```

Transcribe on Apple Silicon:

```bash
uv run --no-project --python 3.13 --with mlx-whisper \
  python SKILL_DIR/scripts/transcribe_media.py \
  --audio state/audio/S01-L001.m4a \
  --language auto \
  --json-output corpus/transcripts/S01-L001.json \
  --markdown-output corpus/transcripts/S01-L001.md
```

On any other platform, replace `--with mlx-whisper` with `--with faster-whisper`. The script picks the installed backend; use `--backend` to force one. The first run downloads the Whisper model; the audio never leaves the machine.

### Validate a reference

```bash
python3 SKILL_DIR/scripts/validate_reference.py \
  --reference skills/COURSE_SLUG/references/generated/S01-L001.md \
  --transcript corpus/transcripts/S01-L001-reviewed.md \
  --strict-numbers
```

## Restrictions

- Do not bypass authentication, DRM, paywalls, or technical platform limits.
- Do not publish course content without explicit redistribution rights.
- Do not version audio, video, models, cookies, tokens, signed URLs, or transient state.
- Do not use visual material to silently fill a gap in the audio.
- Do not turn an example, opinion, or editorial synthesis into an objective rule from the instructor.
- Do not install or publish the generated skill without an explicit request.
