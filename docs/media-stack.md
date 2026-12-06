# Media stack

Treat Plex, Radarr, Sonarr, Prowlarr, and SABnzbd as one Compose-shaped unit: one project directory, one network, shared volumes for downloads and for the library. The read-only check for that project is `media_stack_status` ([../mcp/README.md](../mcp/README.md)). It does not restart services. A restart, when one exists later, stays inside this project and not a second, unnamed set of containers.

Names below are roles. Your Compose service names can differ. Point `MEDIA_COMPOSE_DIR` at the project and map roles there, rather than editing these docs to insert a hostname.

## The unit

| Role | Usual app | Healthy means |
| --- | --- | --- |
| Playback | Plex | Process up, library path mounted, no scan stuck far past its usual length |
| Movies | Radarr | API answers, download client reachable, root folder writable |
| Series | Sonarr | Same checks, for the series root folder |
| Indexers | Prowlarr | At least one indexer enabled, not in a long error streak |
| Downloads | SABnzbd | Queue accepts work, complete folder has space, history is not all failures |

Reads the agent may do:

- State from `docker compose ps`: running, exited, unhealthy.
- An HTTP GET of each app's local health or login page, from the NAS, without returning cookies or tokens.
- Free space on the download volume and the library volume.
- A one-line queue depth from the download client, when a read-only API token exists in the environment.

Reads the agent does not do unless you add a skill that says so:

- Deleting a library, refreshing all metadata, or emptying trash.
- Indexer searches that hit remote sites.
- Printing a Plex admin token, or any other token, back to chat.

## Failure modes

### Indexer down

Prowlarr is showing errors. Searches from Radarr or Sonarr return nothing. Files already in the library still play.

Check the Prowlarr container first, then whether the indexer error is authentication or network. Leave Plex alone. Restart Prowlarr only when that container is exited or unhealthy. If the container is up and the indexer returns an auth or block status, say so and stop. A restart will not fix a rejected key.

### Download client full

SABnzbd is paused or refusing work. Radarr or Sonarr sits on a disk warning. Unpack fails.

Check free space on the incomplete and complete volumes before any restart. Restarting the client does not free disk. Report which volume and how full it is. Deleting downloads is a human action. The agent does not do it.

### Library scan stuck

Plex is up, new files never appear, CPU stays high, and a scan has been running much longer than usual.

Confirm the Plex container is running (not crash-looping) and the library volume is mounted and not full. A restart can clear a stuck scan. It also interrupts playback. Do it only when you asked for a fix, then confirm the process stayed up. Do not follow it with a full-library analyze.

### Container exited

`docker compose ps` shows the service exited with a non-zero code.

Read a redacted log tail ([../scripts/README.md](../scripts/README.md)). Causes a blind restart will not fix: a bad config mount, a volume permission, an out-of-memory kill (see [synology.md](synology.md)). One restart is reasonable when you asked for it. If the service exits again immediately, stop and return the redacted tail.

## Restart scope

A restart target is one Compose service in the media project: the playback, movie, series, indexer, or download role, under whatever service name you actually use.

Out of scope for the agent: restarting every container on the daemon, rebooting DSM, and `compose down` followed by `up`. Those stay something you run yourself, outside the agent, if you ever want them.
