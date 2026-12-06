# MCP

One read-only tool, `media_stack_status`. It reports whether a Docker Compose media stack looks healthy. It does not restart, stop, or modify containers.

The server is [server.py](server.py). The same check without MCP is [media_stack_status.py](media_stack_status.py). Both call [../scripts/safe-compose-ps.sh](../scripts/safe-compose-ps.sh) for a live Docker or SSH read. Parsing lives in [statuslib.py](statuslib.py).

No third-party packages. [requirements.txt](requirements.txt) is empty on purpose. [pyproject.toml](pyproject.toml) pins the runtime at Python 3.11 or newer.

## Install

Python 3.11+ on the machine that runs the agent. Nothing to pip install.

```bash
python3 --version
```

Run the commands below from the repo root.

## Offline demo

Invented `docker compose ps` output. No Docker, no SSH.

```bash
python3 mcp/media_stack_status.py --input examples/fake-docker-ps.txt
```

A pipe is parsed instead of contacting Docker, even if the SSH variables are set:

```bash
python3 mcp/media_stack_status.py < examples/fake-docker-ps.txt
```

`summary` is `unhealthy`. `plex` is `exited`. The other services are `healthy`.

## Point it at a real stack

Set these in the environment of the process. Do not commit them, and do not put them on the command line.

| Variable | When |
| --- | --- |
| `MEDIA_COMPOSE_DIR` | Absolute path of the one Compose project. Required for a live check. |
| `NAS_HOST` | Leave unset to use local `docker`. Set it to check the NAS over SSH. |
| `NAS_SSH_PORT` | Required with `NAS_HOST`. The shell port. On DSM, 22 is often SFTP-only. |
| `NAS_SSH_USER` | Required with `NAS_HOST`. A dedicated user, not the DSM admin. |
| `NAS_SSH_KEY_PATH` | Required with `NAS_HOST`. Private key file on the agent host. |
| `COMPOSE_PS_FILE` | Skip Docker and SSH and parse this file. Demo and tests. |

Local Docker Compose v2:

```bash
export MEDIA_COMPOSE_DIR=/absolute/path/to/the/compose/project
python3 mcp/media_stack_status.py
```

Over SSH, the script runs `docker compose ps --format json` in that directory and nothing else. `BatchMode`, `IdentitiesOnly`, and `StrictHostKeyChecking` are on, and `~/.ssh/config` is not read, so a `RemoteCommand` or forwarding entry there cannot change the check. SSH once by hand from the same user so the host key is in `known_hosts`. Placeholders below are not a real lab:

```bash
export NAS_HOST=nas.example
export NAS_SSH_PORT=2222
export NAS_SSH_USER=agent
export NAS_SSH_KEY_PATH=/path/to/key
export MEDIA_COMPOSE_DIR=/absolute/path/to/the/compose/project
python3 mcp/media_stack_status.py
```

`2222` and `agent` are examples of the shape, not values to copy. One lab's shell really was on 2222, for one dedicated user. See [../docs/lessons-learned.md](../docs/lessons-learned.md).

If a required variable is missing, the command exits 1 and names the variable. It does not ask chat for a password.

## Wire the MCP tool

Stdio server. Set the same variables on the server process, not in a file you commit.

```json
{
  "mcpServers": {
    "homelab-agent-kit": {
      "command": "python3",
      "args": ["mcp/server.py"],
      "env": {
        "MEDIA_COMPOSE_DIR": "/absolute/path/to/the/compose/project"
      }
    }
  }
}
```

Add `NAS_HOST`, `NAS_SSH_PORT`, `NAS_SSH_USER`, and `NAS_SSH_KEY_PATH` to that `env` object only on the machine that runs the agent. For an offline server demo, set `COMPOSE_PS_FILE` to the absolute path of `examples/fake-docker-ps.txt` and leave the SSH variables unset.

The tool name is `media_stack_status`. It takes no arguments. A client that sends arguments gets an error, so a prompt cannot redirect the check at another host.

## Report

```json
{
  "ok": true,
  "summary": "unhealthy",
  "source": "file",
  "counts": {"healthy": 4, "unhealthy": 0, "exited": 1},
  "services": [
    {
      "service": "plex",
      "container": "media-plex-1",
      "state": "exited",
      "health": "exited",
      "status": "Exited (137) 2 minutes ago"
    }
  ]
}
```

`source` is `file`, `local`, or `ssh`. `health` is `healthy`, `unhealthy`, or `exited`. `summary` is `unhealthy` when any service is not `healthy`, and when the project lists no services.

`ok` means the check ran. An exited container is still `"ok": true` with `"summary": "unhealthy"`. A connection or parse failure is a non-zero exit (CLI) or `isError` (MCP), not a healthy report.

The report leaves out mounts, labels, image names, ports, and the host. Do not follow it with `docker inspect`.

## Not in this server

Disk free, backup status, and any restart tool. Those were sketched earlier and are not implemented. The skill that matches this tool is [../skills/check-media-stack.md](../skills/check-media-stack.md).
