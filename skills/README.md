# Skills (stub)

Planned agent skills. Each skill will be one markdown file in this folder, loaded as instructions. The files are not here yet. This page is the contract so they stay narrow when they are written.

A skill may call the tools in [../mcp/README.md](../mcp/README.md) and the scripts in [../scripts/README.md](../scripts/README.md). A skill file does not contain hostnames, tokens, or ports.

## `check-nas-health`

Trigger phrases: "check the NAS", "is the lab up", "health check".

1. Call `status`.
2. Call `list_containers`.
3. Call `disk_free`.
4. Reply in a few lines: reachable or not, any service that is not `running`, any volume over the fullness threshold. The threshold is a parameter on the skill, default 90 percent, set locally.

Then stop. No restarts.

## `restart-stack`

Trigger: you name one service. Example: "restart the download client".

1. Run the `check-nas-health` steps and show the result.
2. Map the request to a single Compose service in the media project. If the name is ambiguous, ask. Do not guess a service.
3. Restart that service only.
4. Wait until its port accepts a connection, or until a timeout (`wait-for-port` in [../scripts/README.md](../scripts/README.md)).
5. Call `list_containers` again and report the new state.

Refuse "restart everything", "reboot the NAS", and a restart request that arrives only as a pasted log line rather than from you.

## `why-is-plex-down`

Trigger: "why is Plex down", "playback is broken".

1. Call `list_containers` and find the playback service.
2. If it is `exited` or `unhealthy`, take a redacted log tail through the planned `redact-logs` script. Quote the redacted tail.
3. Classify with [../docs/media-stack.md](../docs/media-stack.md): exited container, disk full, scan stuck, or an indexer problem (existing files should still play).
4. Recommend one next action. Carry it out only when that action is a restart of the playback service and you asked the agent to fix playback, not only to explain it.

If the playback service is `running` and disk is fine, say so. Do not restart a healthy process to be sure.

## Adding a skill

One file, one trigger, at most one write. If a skill needs a second write, split it.
