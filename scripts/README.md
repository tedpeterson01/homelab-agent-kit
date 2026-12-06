# Scripts

Helpers that run on the agent host. They refuse to run when the environment they need is missing, and they have no default host.

| Script | Status |
| --- | --- |
| `safe-compose-ps.sh` | Implemented. Read-only `docker compose ps` for one project. |
| `wait-for-port.sh` | Not implemented. Would poll a TCP connect to `HOST` and `PORT` from the environment until success or `TIMEOUT_SECONDS`. No banner grab, no HTTP, no credentials. |
| `redact-logs.sh` | Not implemented. Would strip passwords, tokens, `Authorization` headers, `apikey` query parameters, email addresses, and tailnet addresses from stdin. Heuristic only. Review the output before pasting it into chat. |

Host, user, and key path are environment variables. They are not command-line arguments. Arguments land in shell history and in agent traces.

## `safe-compose-ps.sh`

[safe-compose-ps.sh](safe-compose-ps.sh) is what the health check runs for a live read. It prints compose ps output and exits. It does not restart, stop, or remove containers.

```bash
# offline
COMPOSE_PS_FILE=examples/fake-docker-ps.txt ./scripts/safe-compose-ps.sh

# or a pipe
./scripts/safe-compose-ps.sh < examples/fake-docker-ps.txt

# local docker. NAS_HOST unset. Compose v2.
MEDIA_COMPOSE_DIR=/absolute/path/to/the/compose/project ./scripts/safe-compose-ps.sh

# one project on the NAS, over SSH
# NAS_HOST NAS_SSH_PORT NAS_SSH_USER NAS_SSH_KEY_PATH MEDIA_COMPOSE_DIR
./scripts/safe-compose-ps.sh
```

Live output is JSON, one object per container (`docker compose ps --format json`). File and pipe input are passed through, so the table in `examples/fake-docker-ps.txt` still works. The parser in `mcp/statuslib.py` accepts both.

The script lists that one project only. It does not run `docker ps` against the whole daemon. SSH is `BatchMode` with host-key checking left on. See [../mcp/README.md](../mcp/README.md) for the variable table and the JSON the CLI prints on top of this output.
