# homelab-agent-kit

Secret-free toolkit for an AI agent on a home lab: a read-only health check for a Plex and arr stack, with no credentials in git.

```bash
python3 mcp/media_stack_status.py --input examples/fake-docker-ps.txt
```

Python 3.11 or newer, no packages and no network. The file is invented `docker compose ps` output. The JSON `summary` is `unhealthy` because `plex` exited.

It is aimed at someone with a Synology NAS, Tailscale (or a similar overlay), and a media stack (Plex, Radarr, Sonarr, Prowlarr, and SABnzbd) who wants the agent to check health and restart that stack safely.

Grok Bot and Cursor agents are the expected clients. Any agent that can read instructions and call a short list of tools can follow the same patterns.

The repo has one working check: a read-only report of whether a Compose media stack looks healthy. Everything else is patterns and stubs. It does not hold a working connection to any NAS, and it is written so it can be published without editing secrets out first.

## 5-minute quickstart

Nothing in this repo will contact your lab. The quickstart is a reading order.

1. Read [docs/architecture.md](docs/architecture.md). Decide whether the agent runs on a cloud VM or on a machine on the LAN, and whether Tailscale is how it reaches the NAS.
2. Read [docs/synology.md](docs/synology.md) before the first SSH session. Confirm which port is a shell and which port is SFTP-only. Keep the real port and hostname in environment variables on the agent host.
3. Read [docs/media-stack.md](docs/media-stack.md). Restarts target one Compose project, not every container on the NAS.
4. Copy the variable *names* from [mcp/README.md](mcp/README.md) into a local `.env` that stays on the agent host. That file is gitignored. Fill values there. Do not commit them and do not paste them into chat.
5. Run the health check below, or point the agent at [skills/check-media-stack.md](skills/check-media-stack.md). The implemented action is read-only status. A restart tool is not in this repo.

Gotchas from one real lab, with names and account details removed, are in [docs/lessons-learned.md](docs/lessons-learned.md).

## Health check

Python 3.11 or newer. No packages to install. From a clone:

```bash
python3 mcp/media_stack_status.py --input examples/fake-docker-ps.txt
```

That reads invented `docker compose ps` output. `summary` is `unhealthy` because `plex` has `health` `exited`. The command does not start Docker and does not restart anything.

Point the same command at a real project with environment variables. Values stay on the agent host, not in git.

```bash
# Local Docker Compose v2. Leave NAS_HOST unset.
export MEDIA_COMPOSE_DIR=/absolute/path/to/the/compose/project
python3 mcp/media_stack_status.py

# Over SSH. NAS_SSH_PORT is the shell port, which is often not 22.
export NAS_HOST=nas.example
export NAS_SSH_PORT=2222
export NAS_SSH_USER=agent
export NAS_SSH_KEY_PATH=/path/to/key
export MEDIA_COMPOSE_DIR=/absolute/path/to/the/compose/project
python3 mcp/media_stack_status.py
```

`nas.example`, `2222`, and `agent` show the shape of the settings. They are not a lab you should copy. Variable rules, the MCP tool `media_stack_status`, and the JSON shape are in [mcp/README.md](mcp/README.md). The offline walkthrough is in [examples/README.md](examples/README.md).

## Repo layout

```
.
├── README.md                 # this file
├── SECURITY.md               # threat model and publishing rules
├── LICENSE                   # MIT
├── docs/
│   ├── architecture.md       # where the agent sits, and the request flow
│   ├── synology.md           # NAS access and backup patterns
│   ├── media-stack.md        # Plex + *arr as one unit
│   └── lessons-learned.md    # sanitized gotchas from one lab
├── mcp/                      # media_stack_status CLI and MCP server
├── skills/                   # check-media-stack.md
├── scripts/                  # safe-compose-ps.sh (read-only)
└── examples/                 # fake compose ps output and how to run it
```

`mcp/` is the health check. `wait-for-port` and `redact-logs` are still notes in [scripts/README.md](scripts/README.md), not scripts.

## What this repo deliberately does not do

- No credentials, API tokens, Tailscale auth keys, SSH private keys, or `.env` files in the tree.
- No real hostnames, MagicDNS names, IP addresses, email addresses, or share paths. Those live in your environment, not in git.
- No remote root shell. The shipped check is read-only. It has no restart command.
- No download, indexer, or library automation. Health and a careful restart only.
- No backup product. Hyper Backup (or whatever you already run) stays the backup layer. The agent does not start or retarget it.

## Security

Read [SECURITY.md](SECURITY.md) before you connect an agent to a real NAS. Treat the agent as able to leak whatever its credentials can see. Scope every token to one job, and strip secrets before you publish logs or a fork.

## License

[MIT](LICENSE). Copyright 2026 Ted Peterson.
