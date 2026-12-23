# Generated project layout

```text
course-skills/
├── course.json
├── corpus/
│   ├── manifest/course.json
│   └── transcripts/
├── skills/
│   └── COURSE_SLUG/
│       ├── SKILL.md
│       ├── agents/openai.yaml
│       └── references/
│           ├── index.md
│           └── generated/
└── state/
    └── audio/
```

## Layers

- `course.json`: project policy, language, and intended visibility.
- `corpus/manifest/`: inventory and pipeline state.
- `corpus/transcripts/`: raw ASR and reviewed transcripts for auditing.
- `skills/*/SKILL.md`: the generated skill, readable by any agent that supports the Agent Skills format.
- `skills/*/agents/openai.yaml`: optional display metadata for Codex; other agents ignore it.
- `skills/*/references/generated/`: validated distillations; ignored by default in public mode.
- `skills/*/references/index.md`: searchable map of approved references.
- `state/`: audio, video, and temporary state ignored by Git.

The installed skill must stay small. Load `references/index.md` first, then only the references needed for the question.
