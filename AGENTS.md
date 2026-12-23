# AGENTS.md

## Scope

- Keep this repository course- and provider-agnostic.
- Do not add private course transcripts, lesson references, URLs, IDs, names, or fixtures.
- Do not reference contributors' or users' other projects, companies, or products.
- Use only synthetic fixtures created for this repository; never adapt them from a real course.
- Write code, documentation, and templates in English. Portuguese is allowed only where the validator supports the legacy format or Portuguese numbers, and in the tests for that.
- Keep instructions agent-neutral. Agent-specific steps belong in the README installation section.

## Architecture

- Keep deterministic operations in `skills/course-to-skill/scripts/`.
- Keep detailed policies and schemas in `skills/course-to-skill/references/`.
- Keep generated project templates in `skills/course-to-skill/assets/`.
- Keep `SKILL.md` concise and route to references progressively.

## Safety

- Default generated course repositories to private.
- Never persist credentials, cookies, signed URLs, authorization headers, audio, or video.
- Never implement DRM, paywall, or authentication bypass.
- This repository is public. Treat every commit, branch, and pull request as published.

## Verification

- Run `python3 -m unittest discover -s tests -v`.
- Run `python3 -m compileall -q skills tests` and `git diff --check`.
- Scan tracked content for secrets before every push.
