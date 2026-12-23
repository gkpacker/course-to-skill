# Manifest schema

## Course

| Field | Type | Rule |
|---|---|---|
| `course_id` | string | Stable identity defined by the project or platform |
| `slug` | string | Slug used in paths and in the skill name |
| `title` | string | Official title |
| `source` | string or null | Host or platform, without credentials |
| `default_language` | string | Language code or `auto` |

## Lesson

| Field | Type | Rule |
|---|---|---|
| `course_slug` | string | Must match the course |
| `section_id` | string or integer | Stable section identity |
| `section_order` | integer | Curriculum order |
| `section_title` | string | Official section title |
| `lesson_id` | string or integer | Stable lesson identity at the source |
| `lesson_order` | integer | Global or documented curriculum order |
| `artifact_id` | string | File-safe code, for example `S01-L003` |
| `title` | string | Official lesson title |
| `source_url` | string or null | Canonical URL without credentials |
| `media_type` | string | `audio`, `video`, `document`, `form`, or `none` |
| `media_id` | string or null | Non-secret identifier |
| `duration_seconds` | integer or null | Verified duration |
| `status` | string | Current pipeline state |
| `artifacts` | object | Existing relative paths |
| `review_flags` | array | Material open issues |
| `checksum` | string or null | `sha256:<64 hex>` of the source audio or transcript |

Never persist cookies, API keys, tokens, signed query strings, authentication headers, or temporary URLs.

A `cataloged_non_media` lesson may have empty `artifacts`. Do not point to a transcript or reference that does not exist.
