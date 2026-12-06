# Skills

Instructions an agent loads. A skill file does not contain hostnames, tokens, or ports. Connection settings stay in the environment. See [../mcp/README.md](../mcp/README.md).

## Implemented

### `check-media-stack`

File: [check-media-stack.md](check-media-stack.md).

Trigger phrases: "check the NAS", "is the stack up", "health check", "why is playback down".

Call `media_stack_status`, summarize `summary` and any service that is not `healthy`, then stop. Do not restart.

## Not implemented

Do not invent tools for these. `media_stack_status` is the only tool in the tree.

### `restart-stack`

A later skill, only after a separate restart credential exists. Until then, a request to restart gets the status summary and a stop. No "restart everything", no NAS reboot, no restart copied out of a pasted log line.

### `why-is-plex-down`

Use `check-media-stack` for the status half. Log tails, disk free, and a restart are not available yet. If `plex` is `exited` or `unhealthy`, say so and point at [../docs/media-stack.md](../docs/media-stack.md). Do not run `docker inspect`.

## Adding a skill

One file, one trigger, at most one write. If a skill needs a second write, split it. This repo currently has zero write tools.
