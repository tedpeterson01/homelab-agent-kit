# Synology patterns

Patterns for a Synology NAS running DSM, with Container Manager (Docker), reached by an agent. Put your host, port, and account in environment variables. Do not write the real values into this file.

## SSH and SFTP are different listeners

DSM often exposes both of these:

- **SFTP on port 22.** File transfer, often chrooted. A TCP connection succeeds, and an SSH library may authenticate, then every exec channel fails. That listener is not a shell.
- **SSH shell on another admin port.** Many people move the shell off 22. That is the port an agent has to use for `docker` or `synopkg`.

Before you automate anything:

1. From a machine you trust, see which port gives you a shell and which port is transfer-only.
2. Store the shell port in `NAS_SSH_PORT`. Do not assume 22.
3. Use a dedicated user. Leave the DSM admin account off the agent.
4. Use key authentication. The private key stays on the agent host at `NAS_SSH_KEY_PATH`. It is not in git.

"Shell request failed" on a port that accepts the key means you are on the SFTP listener. Change `NAS_SSH_PORT`. Do not fix that by opening a root shell on 22.

On one DSM box, port 22 was SFTP-only and the shell for a dedicated user was on port 2222. Agents kept failing until that was written down. The write-up is in [lessons-learned.md](lessons-learned.md). Do not put your own port or username in this file.

## Docker memory limits

Container Manager will start a stack whose limits add up to more than the NAS has, and the kernel will then kill Plex or the download client under load.

- Set a memory limit on each service in the Compose file. Plex (transcode) and the download client (unpack) are the usual ones to cap.
- Leave room for DSM. A practical check: the sum of the container limits, plus about a gigabyte, stays under installed RAM.
- A health check may report that a container is at its limit, or that the host is nearly out of free RAM. Changing a limit is a config edit you review. The agent does not raise limits on its own.

`docker stats` is one sample. A single high reading is not a reason to restart.

## Hyper Backup is the backup layer

The agent is not a backup tool.

- Hyper Backup, or the image-plus-config job you already trust, is what restores DSM, the Compose directory, and app data.
- The agent may report whether the last backup task succeeded and when it finished, if you expose that as a read-only field.
- The agent does not start, retarget, or delete backup tasks.
- If the last backup job failed, say so and stop. A Plex restart is a poor response to a failed backup.

Restore drills stay manual.

## Read-only status, then a restart

Every time:

1. `docker compose ps` for the media project only. See [../scripts/README.md](../scripts/README.md). Note exited containers and unhealthy healthchecks.
2. Free space on the volume that holds downloads and the volume that holds the library. A full volume presents as a dead app.
3. Memory, and a one-line last-backup result, when those reads exist.
4. Restart a service only if you asked for a restart, and only the service that is exited or unhealthy. Then repeat step 1.

Do not restart the whole NAS, do not restart the Docker package, and do not reboot DSM because one container exited.

## Variable names

Set these on the agent host. Values stay out of the repo.

| Name | Meaning |
| --- | --- |
| `NAS_HOST` | Overlay name or address of the NAS |
| `NAS_SSH_PORT` | Shell port. Often not 22 |
| `NAS_SSH_USER` | Dedicated user, not the DSM admin |
| `NAS_SSH_KEY_PATH` | Private key path on the agent host |
| `MEDIA_COMPOSE_DIR` | Media Compose project directory on the NAS |
