# Scripts

Small helpers that run on the agent host. They are safe to read. Aside from the stub below, they are not implemented yet. A real implementation refuses to run when its environment variables are missing, and it has no default host.

| Script | Intended behavior |
| --- | --- |
| `wait-for-port.sh` | Poll a TCP connect to `HOST` and `PORT` from the environment until it succeeds or `TIMEOUT_SECONDS` elapses. Exit 0 on success, 1 on timeout. No banner grab, no HTTP, no credentials. |
| `redact-logs.sh` | Read a log on stdin, write a redacted copy on stdout. Strip lines that look like passwords, tokens, `Authorization` headers, `apikey` query parameters, email addresses, and tailnet addresses. The patterns are a heuristic, not a guarantee. Read the output before you paste it into chat. |
| `safe-compose-ps.sh` | Print `docker compose ps` for one project. Shipped here as a stub. |

Host, user, and key path are environment variables. They are not command-line arguments. Arguments land in shell history and in agent traces.

## `safe-compose-ps.sh`

[safe-compose-ps.sh](safe-compose-ps.sh) documents the intended usage and exits. It does not open SSH and does not call Docker.

Once a real implementation replaces the stub, usage is:

```bash
# variables already exported on the agent host
# NAS_HOST NAS_SSH_PORT NAS_SSH_USER NAS_SSH_KEY_PATH MEDIA_COMPOSE_DIR
./scripts/safe-compose-ps.sh
```

Output should be the columns of `docker compose ps` for that one project. Not `docker ps` across the whole daemon. The script stays read-only: no restart, stop, or remove.
