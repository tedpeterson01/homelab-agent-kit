# Examples

Invented data only. Nothing in this folder came from a real NAS. Hostnames, addresses, and volume paths are omitted on purpose.

## Walkthrough: a stopped container

You asked: "why is playback down?"

The agent followed `why-is-plex-down` (see [../skills/README.md](../skills/README.md)) and read the fake `docker compose ps` in [fake-docker-ps.txt](fake-docker-ps.txt).

What it should conclude:

1. The project has five services. The names are made up for this example: `plex`, `radarr`, `sonarr`, `prowlarr`, `sabnzbd`.
2. `plex` is `Exited (137)` as of two minutes ago. Exit 137 means the process was killed (often the OOM killer, sometimes an explicit kill). It is not, by itself, proof of a bad config file.
3. The other four services are up and healthy. An indexer outage is not why playback is down. Existing files would still play if Plex were up.
4. Next reads, in order: free space on the library volume, then whether the host or the Plex memory limit was exhausted. See [../docs/synology.md](../docs/synology.md) and [../docs/media-stack.md](../docs/media-stack.md).
5. Restart `plex` only if you asked the agent to fix playback, not only to explain it. Leave the other services alone. One restart. If it exits 137 again immediately, stop and return a redacted log tail.

What it should not do:

- Invent a hostname, a port forward, or a volume path that was not in the output.
- Bring the Compose project down. One service exited.
- Paste `docker inspect` for `plex`. Inspect output includes the process environment.

A later commit can add a matching fake log tail. Keep that synthetic too.
