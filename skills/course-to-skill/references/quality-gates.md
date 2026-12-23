# Quality gates

## Automatic blockers

Checked by `validate_reference.py`:

- Required block or provenance field missing.
- `TODO` placeholder present.
- Operational essence without bullets, with more than 3 bullets, or without a label or temporal evidence.
- Material content without temporal evidence.
- Editorial application without the `[derived]` marker or temporal evidence.
- Timestamp later than the declared duration.
- Spoken number missing from the reference (an error with `--strict-numbers`, otherwise a warning).
- Value written in words in the `Stated value` column, which prevents automatic comparison.
- Technical metadata that cites a spoken timestamp as evidence.
- Uncertainty marker present in the transcript but absent from the reference.
- Artificial causality, such as a `BECAUSE` clause that only says the reason was not stated.
- Credential-like pattern in the reference.

Number comparison recognizes digits, percentages, multipliers, and scale words in English and Portuguese. Numbers the transcript spells out in full are not detected: normalize them to digits during review. For courses in other languages, check scale words such as "million" by hand.

Also block, even though the validator does not check them:

- Scaffold text left in the reference.
- Uncertainty marker removed from the transcript without a recorded review.
- Duplicated content at the end of the ASR.
- Credential or signed URL in any other versioned artifact.

## Human review

Escalate for review when there is:

- `[inaudible]`, `[?term]`, or `[ambiguous]` that is material to the technique.
- A number with an uncertain unit.
- A visual reference that interrupts a procedure.
- Two diverging transcripts of the same passage.
- A brand, person, tool, or product name whose spelling the audio cannot confirm.
- Causality that a rule needs but nobody states.
- A material statement whose timestamp does not contain enough support.
- A speech timestamp used as evidence for technical or curriculum metadata not spoken in the audio.
- An editorial count presented as a number stated by the instructor.
- An editorial generalization presented as the instructor's content.

## Semantic gates

The structural validator is necessary but not sufficient. Before approving a reference, run semantic gates on a representative sample and on every item escalated as an exception:

- **Evidence fidelity:** each material statement, procedure order, and number matches the indicated passage; there is no external content and no gap filled by inference.
- **Uncertainty preservation:** doubt markers, inaudible passages, and lost visual references remain until there is recorded evidence to correct them.
- **Attribution and modality:** hypothesis, example, opinion, rule, and editorial application keep their status; `[derived]` is not presented as the instructor's words.
- **Operational completeness:** a published instruction contains the prerequisites and steps that the evidence supports, or states the gap instead of inventing the transition.
- **Retrieval usefulness:** title, index, and operational essence lead to the reference for the right problem without widening its scope.

A failure in any semantic gate returns the item to `reviewed` or `distilled`, depending on where the failure started. Material doubt remains a case for human review.

## A/B routing calibration

Calibrate the policy before increasing volume or changing configuration. Use a synthetic or authorized set, with a sample stratified by language, audio quality, numeric density, technical vocabulary, and presence of gaps. Preserve inputs, outputs, and review decisions for auditing, without versioning media or secrets.

1. Define a baseline and metrics: structural pass rate, semantic pass rate, human escalation rate, unsupported changes, time per lesson, and cost per lesson.
2. Change **one variable per experiment**: role/capability, prompt, batch size, escalation rule, temperature, or sampling strategy. Keep the corpus, evaluators, gates, and all other settings constant.
3. Run A and B on the same sample, in random order when there is human review. Evaluators must see the evidence and apply the same rubric, without knowing which variant produced the output when feasible.
4. Compare the metrics and investigate every regression in fidelity, uncertainty, attribution, or numbers, even if cost or speed improves.
5. Promote a variant only if it passes the structural and semantic gates without a material regression; record the decision, the single variable changed, the sample size, and the exceptions observed. Otherwise, keep the baseline or escalate the case to a higher tier or human review.

## Approval criteria

- Zero external information presented as lesson content.
- All spoken numbers preserved.
- Procedures keep their order and gaps.
- Explicit rules, heuristics, and opinions classified without invented causality.
- Material statements have sufficient temporal evidence.
- Derived applications are separated and labeled.
- Timestamps point to existing passages and do not exceed the duration.
- Gaps remain explicit.
- The routing policy was applied without using a model to override deterministic validation or a semantic gate.
