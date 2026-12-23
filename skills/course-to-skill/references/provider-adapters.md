# Media adapter contract

Adapters connect an authorized platform to the generic pipeline. They are not part of the generated knowledge skill.

## Input

- Canonical lesson URL.
- Authenticated session that already belongs to the user.
- Local destination inside `state/`.

## Safe output

- local audio or video file;
- non-secret `media_id`, when one exists;
- duration and checksum;
- sanitized diagnostics, without temporary URLs or sensitive headers.

## Rules

1. Use a browser only for authentication, navigation, and authorized discovery.
2. Keep cookies, tokens, sensitive referers, and signed URLs in memory.
3. Pass transient values to local processes through `stdin` or a file descriptor; never through process arguments, command substitution, a printed variable, or a temporary file that could be versioned.
4. Do not persist API responses that contain secrets.
5. Do not bypass DRM, paywalls, or platform limits.
6. Treat URL expiration as a normal state and resolve again when authorized.

The generic repository provides the contract, not vendor-specific adapters. An adapter may live in the private course repository.
