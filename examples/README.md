# Examples

Invented data only. Nothing in this folder came from a real NAS. Hostnames, addresses, and volume paths are omitted on purpose.

## Run the offline health check

From the repo root:

```bash
python3 mcp/media_stack_status.py --input examples/fake-docker-ps.txt
```

What the JSON should say:

- `source` is `file`
- `summary` is `unhealthy`
- `plex` (`media-plex-1`) has `state` `exited`, `health` `exited`, and a status starting with `Exited (137)`
- `radarr`, `sonarr`, `prowlarr`, and `sabnzbd` are `state` `running`, `health` `healthy`

Exit 137 means the process was killed (often the OOM killer, sometimes an explicit kill). It is not, by itself, proof of a bad config file. The other four services being healthy means an indexer outage is not why playback is down.

The check exits 0 when the report is produced, including when the stack is unhealthy. A non-zero exit means the check itself failed.

## What an agent should do with that report

Follow [../skills/check-media-stack.md](../skills/check-media-stack.md).

1. Say the stack is unhealthy because `plex` exited 137 about two minutes ago.
2. Leave the other services out of the "what is wrong" line, other than noting they are up.
3. Next reads, which this tool does not do: free space on the library volume, then whether the host or the Plex memory limit was exhausted. See [../docs/synology.md](../docs/synology.md) and [../docs/media-stack.md](../docs/media-stack.md).
4. Do not restart `plex` from this result. A restart is a separate request, and this repo has no restart tool.

Do not invent a hostname, a port forward, or a volume path. Do not bring the Compose project down. Do not paste `docker inspect`. Inspect output includes the process environment.

[fake-docker-ps.txt](fake-docker-ps.txt) is the input. Image tags there are placeholders.
