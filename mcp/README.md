# MCP tools (stub)

Planned [Model Context Protocol](https://modelcontextprotocol.io) tools. This folder has no server. A later change can add one. Until then, follow the same contracts by hand (SSH plus the scripts in [../scripts/README.md](../scripts/README.md)), or refuse the action.

The tools are read-oriented. Restart is not an MCP tool in this cut. It belongs to a skill a person invokes, and it can use a separate credential.

## Authentication

When a server exists, it reads credentials from the environment of the process that starts it. No command-line flags. No config file checked into the repo.

| Variable | Used by | Scope |
| --- | --- | --- |
| `NAS_HOST` | all | where to connect |
| `NAS_SSH_PORT` | all | shell port |
| `NAS_SSH_USER` | all | dedicated user |
| `NAS_SSH_KEY_PATH` | all | key file on the agent host |
| `MEDIA_COMPOSE_DIR` | `list_containers` | one project directory |
| `DISK_PATHS` | `disk_free` | colon-separated volume paths |

If a required variable is missing, the tool errors and names the variable. It does not ask the chat for a password.

## `status`

Input: none.

Output: `reachable` (bool), `compose_project` (the project from the environment, not a discovered one), `backup_last_ok` (bool or `unknown`), `note` (one line).

No log bodies. No environment dumps.

## `list_containers`

Input: none. The project comes from `MEDIA_COMPOSE_DIR`.

Output: one entry per service, with `name`, `state` (`running`, `exited`, `unhealthy`, or `unknown`), and `status` (the short Compose status text).

Do not return mounts, labels, or image references that point at a private registry. Those leak paths and names.

## `disk_free`

Input: none. Paths come from `DISK_PATHS`.

Output: for each path, `path`, `free_bytes`, and `used_percent`.

If `DISK_PATHS` is empty, fail. Do not default to `/`.

## Out of scope for this folder

- Write tools.
- A tool that returns file contents, `docker inspect`, or process environment.
- A tool that takes a free-form shell command.
