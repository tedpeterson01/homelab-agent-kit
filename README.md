# homelab-agent-kit

A secret-free toolkit for running an AI agent against a home lab. It is aimed at someone with a Synology NAS, Tailscale (or a similar overlay), and a media stack (Plex, Radarr, Sonarr, Prowlarr, and SABnzbd) who wants the agent to check health and restart that stack safely.

Grok Bot and Cursor agents are the expected clients. Any agent that can read instructions and call a short list of tools can follow the same patterns.

This repository holds patterns, docs, and stubs. It does not hold a working connection to any NAS, and it is written so it can be published without editing secrets out first.

## 5-minute quickstart

Nothing in this repo will contact your lab. The quickstart is a reading order.

1. Read [docs/architecture.md](docs/architecture.md). Decide whether the agent runs on a cloud VM or on a machine on the LAN, and whether Tailscale is how it reaches the NAS.
2. Read [docs/synology.md](docs/synology.md) before the first SSH session. Confirm which port is a shell and which port is SFTP-only. Keep the real port and hostname in environment variables on the agent host.
3. Read [docs/media-stack.md](docs/media-stack.md). Restarts target one Compose project, not every container on the NAS.
4. Copy the variable *names* from [mcp/README.md](mcp/README.md) into a local `.env` that stays on the agent host. That file is gitignored. Fill values there. Do not commit them and do not paste them into chat.
5. Point the agent at a skill described in [skills/README.md](skills/README.md). The order is always: read-only status, then a named restart if you asked for one, then status again.

A walkthrough that uses invented container names is in [examples/README.md](examples/README.md).

## Repo layout

```
.
├── README.md                 # this file
├── SECURITY.md               # threat model and publishing rules
├── LICENSE                   # MIT
├── docs/
│   ├── architecture.md       # where the agent sits, and the request flow
│   ├── synology.md           # NAS access and backup patterns
│   └── media-stack.md        # Plex + *arr as one unit
├── mcp/                      # planned read-oriented MCP tools
├── skills/                   # planned agent skill markdown
├── scripts/                  # local helpers (redaction, compose ps)
└── examples/                 # fake command output and a diagnosis walkthrough
```

`mcp/`, `skills/`, and most of `scripts/` are stubs. They describe the interface a later change can implement. This commit does not ship a server.

## What this repo deliberately does not do

- No credentials, API tokens, Tailscale auth keys, SSH private keys, or `.env` files in the tree.
- No real hostnames, MagicDNS names, IP addresses, email addresses, or share paths. Those live in your environment, not in git.
- No remote root shell. The default posture is read-only status. A restart is a separate action against one Compose service.
- No download, indexer, or library automation. Health and a careful restart only.
- No backup product. Hyper Backup (or whatever you already run) stays the backup layer. The agent does not start or retarget it.

## Security

Read [SECURITY.md](SECURITY.md) before you connect an agent to a real NAS. Treat the agent as able to leak whatever its credentials can see. Scope every token to one job, and strip secrets before you publish logs or a fork.

## License

[MIT](LICENSE). Copyright 2026 Ted Peterson.
