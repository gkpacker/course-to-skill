# Ingestion pipeline

## States

```text
discovered
→ media_resolved
→ audio_extracted
→ transcribed
→ reviewed
→ distilled
→ validated
→ published
```

Items without audio or video follow `discovered → cataloged_non_media`. Do not fabricate a transcript or timestamps for forms, PDFs, or activities. Create a reference only when the content of that medium has been captured and reviewed with appropriate evidence.

Record the current state in the manifest. Repeating a step must produce the same artifact or replace only that step's artifact.

## Inventory

Catalog `course → section → optional module → lesson`. Use the platform's stable ID as `lesson_id` and a curriculum `artifact_id` such as `S01-L003` to name files. Store only public or canonical URLs without credentials.

## Media

Obtain media only through authorized access. The adapter may resolve a temporary URL in memory, but it must hand the pipeline only the local file, a non-secret identifier, and safe metadata. See [provider-adapters.md](provider-adapters.md).

## Transcription

Run Whisper locally with timestamps. `transcribe_media.py` supports two backends with the same raw-output contract: `mlx` for Apple Silicon and `faster-whisper` for other platforms. Record the backend and model used, and do not switch backends in the middle of a calibration.

Preserve the raw JSON before generating Markdown, and reject segments that are empty, duplicated, or start at the end of the file.

## Capability routing

The pipeline uses capability roles, not specific model names or vendors. In the execution artifact, record the role used, the available version/configuration, the applicable prompt or rule, the input, the output, and the gate results. Do not record secrets, media, or temporary URLs.

| Step | Execution and allowed role | Operational limit |
| --- | --- | --- |
| Media resolution, audio extraction, and ASR | Local, deterministic tools | Do not send media, raw audio, or credentials to a remote model for this step. |
| Structural validation, timestamps, numbers, duplication, and placeholders | Local, deterministic scripts | The validator result is mandatory and cannot be overridden by a model. |
| High-volume mechanical cleanup | Economical tier | Formatting, segmentation, removal of already detected duplication, and normalization that does not change meaning. Do not decide facts, fill gaps, or remove uncertainty. |
| Transcript review and distillation | Balanced tier | Compare with the available evidence, preserve uncertainty markers, produce references with timestamps, and separate supported content from `[derived]`. |
| Audit, exceptions, and final synthesis | Strong tier | Review only a defined sample, items escalated by the gates, conflicts, and the final synthesis. It is not the default path for the full volume. |

An artifact may advance only after the mandatory local execution and the applicable gates. If the economical tier produces a change without clear mechanical support, revert to the reviewable input and escalate to the balanced tier or human review. The concrete model choice is a replaceable setting outside this policy; choose capabilities compatible with the course's privacy, cost, volume, and language.

## Review

Correct only errors supported by the audio or by a confirmed primary spelling. Keep `[inaudible]`, `[?term]`, `[ambiguous]`, `[lost visual reference]`, and `[missing steps]` where needed. Keep the `## Transcript` heading: the validator uses it to skip the metadata above it.

## Distillation

Use the reviewed transcript as the only semantic source. Curriculum metadata may fill in provenance, but not content. Separate supported statements from editorial applications marked `[derived]`.

## Publication

Copy only validated references into the knowledge skill. The reviewed transcript stays in the corpus for auditing; the audio stays in ignored local state. Update the skill index after approval.
