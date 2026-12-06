#!/usr/bin/env bash
# safe-compose-ps.sh (stub)
#
# Intended behavior, not implemented in this commit:
#   Print `docker compose ps` for the single project in $MEDIA_COMPOSE_DIR
#   on the NAS reached with $NAS_HOST, $NAS_SSH_PORT, $NAS_SSH_USER,
#   and $NAS_SSH_KEY_PATH.
#
# Usage, once implemented:
#   export NAS_HOST NAS_SSH_PORT NAS_SSH_USER NAS_SSH_KEY_PATH MEDIA_COMPOSE_DIR
#   ./scripts/safe-compose-ps.sh
#
# Rules for the real script:
#   - No host, user, or key-path arguments. Those belong in the environment.
#   - One project only. Never list every container on the daemon.
#   - Read-only. Must not restart, stop, or remove anything.
#
# This copy only prints that contract. It does not connect anywhere.

set -euo pipefail

if [[ $# -ne 0 && "${1:-}" != "-h" && "${1:-}" != "--help" ]]; then
  echo "safe-compose-ps.sh: arguments are not accepted. Set the environment variables and pass none." >&2
  exit 2
fi

cat <<'EOF'
safe-compose-ps.sh is a stub.

When implemented, it prints `docker compose ps` for one Compose project.
Set these in the environment, not as arguments:

  NAS_HOST
  NAS_SSH_PORT
  NAS_SSH_USER
  NAS_SSH_KEY_PATH
  MEDIA_COMPOSE_DIR

This commit does not open a connection and does not invoke docker.
EOF
exit 0
