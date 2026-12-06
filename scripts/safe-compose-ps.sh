#!/usr/bin/env bash
# Read-only. Print `docker compose ps` for one project.
#
# Connection settings come from the environment, never from arguments.
# This script does not restart, stop, remove, up, or down anything.
#
# Offline:
#   COMPOSE_PS_FILE=examples/fake-docker-ps.txt ./scripts/safe-compose-ps.sh
#   ./scripts/safe-compose-ps.sh < examples/fake-docker-ps.txt
#
# Local Docker (Compose v2), NAS_HOST unset:
#   MEDIA_COMPOSE_DIR=/absolute/path/to/project ./scripts/safe-compose-ps.sh
#
# Remote, over SSH:
#   NAS_HOST NAS_SSH_PORT NAS_SSH_USER NAS_SSH_KEY_PATH MEDIA_COMPOSE_DIR
#   ./scripts/safe-compose-ps.sh
#
# Live output is `docker compose ps --format json` (one JSON object per line).
# File and pipe input are passed through unchanged (table or JSON).

set -euo pipefail

MAX_BYTES=1048576

usage() {
  cat <<'EOF'
safe-compose-ps.sh prints read-only `docker compose ps` output for one project.

No arguments. Host, user, key path, and project directory are environment
variables. Passing them as arguments would land them in shell history.

  COMPOSE_PS_FILE       Read this file instead of Docker or SSH.
  COMPOSE_PS_STDIN=1    Read stdin even when it is a terminal.
  MEDIA_COMPOSE_DIR     Absolute path of the Compose project. Required for a live check.
  NAS_HOST              When set, run the check over SSH. When empty, use local docker.
  NAS_SSH_PORT          Shell port. Required with NAS_HOST. Often not 22.
  NAS_SSH_USER          Dedicated user. Required with NAS_HOST.
  NAS_SSH_KEY_PATH      Private key file on this machine. Required with NAS_HOST.

A pipe is accepted when COMPOSE_PS_FILE is unset:

  ./scripts/safe-compose-ps.sh < examples/fake-docker-ps.txt

The SSH client is forced to BatchMode, IdentitiesOnly, and host-key checking.
Put the NAS host key in known_hosts first (a manual ssh from this machine).
EOF
}

die() {
  echo "safe-compose-ps.sh: $*" >&2
  exit 2
}

bounded_cat() {
  local file="$1"
  local size
  size=$(wc -c < "$file" | tr -d ' ')
  if [[ "$size" -gt "$MAX_BYTES" ]]; then
    die "input is larger than 1 MiB"
  fi
  cat -- "$file"
}

read_stdin() {
  local tmp size
  tmp=$(mktemp)
  # One extra byte so an oversize stream is detectable after a short read.
  head -c $((MAX_BYTES + 1)) > "$tmp" || true
  size=$(wc -c < "$tmp" | tr -d ' ')
  if [[ "$size" -gt "$MAX_BYTES" ]]; then
    rm -f -- "$tmp"
    die "input is larger than 1 MiB"
  fi
  cat -- "$tmp"
  rm -f -- "$tmp"
}

if [[ $# -gt 0 ]]; then
  if [[ $# -eq 1 && ( "$1" == "-h" || "$1" == "--help" ) ]]; then
    usage
    exit 0
  fi
  die "arguments are not accepted. Set environment variables and pass none."
fi

if [[ -n "${COMPOSE_PS_FILE:-}" ]]; then
  [[ -f "$COMPOSE_PS_FILE" && -r "$COMPOSE_PS_FILE" ]] || die "COMPOSE_PS_FILE is not a readable file"
  bounded_cat "$COMPOSE_PS_FILE"
  exit 0
fi

# A caller that owns stdin (the Python CLI, the MCP server) sets
# COMPOSE_PS_NO_STDIN=1 so a closed stdin is not mistaken for a demo.
# A pipe is the demo input only when no live target is configured, or when
# COMPOSE_PS_STDIN=1 forces it. Otherwise cron and SSH sessions, which have
# no terminal, still reach Docker.
if [[ "${COMPOSE_PS_STDIN:-}" == "1" ]]; then
  read_stdin
  exit 0
fi
if [[ "${COMPOSE_PS_NO_STDIN:-}" != "1" && ! -t 0 && -z "${MEDIA_COMPOSE_DIR:-}" && -z "${NAS_HOST:-}" ]]; then
  read_stdin
  exit 0
fi

if [[ -z "${MEDIA_COMPOSE_DIR:-}" ]]; then
  die "set MEDIA_COMPOSE_DIR for a live check, or COMPOSE_PS_FILE / a pipe for an offline demo"
fi

case "$MEDIA_COMPOSE_DIR" in
  /*) ;;
  *) die "MEDIA_COMPOSE_DIR must be an absolute path" ;;
esac
case "$MEDIA_COMPOSE_DIR" in
  *$'\n'*|*$'\r'*) die "MEDIA_COMPOSE_DIR must be a single line" ;;
esac

run_compose() {
  docker compose --project-directory "$MEDIA_COMPOSE_DIR" ps --format json
}

if [[ -z "${NAS_HOST:-}" ]]; then
  command -v docker >/dev/null 2>&1 || die "docker is not on PATH. Install Docker Compose v2, or set COMPOSE_PS_FILE for an offline demo"
  run_compose
  exit 0
fi

[[ -n "${NAS_SSH_PORT:-}" ]] || die "NAS_SSH_PORT is required when NAS_HOST is set"
[[ -n "${NAS_SSH_USER:-}" ]] || die "NAS_SSH_USER is required when NAS_HOST is set"
[[ -n "${NAS_SSH_KEY_PATH:-}" ]] || die "NAS_SSH_KEY_PATH is required when NAS_HOST is set"
[[ "$NAS_SSH_PORT" =~ ^[0-9]+$ ]] || die "NAS_SSH_PORT must be a number"
if [[ "$NAS_SSH_PORT" -lt 1 || "$NAS_SSH_PORT" -gt 65535 ]]; then
  die "NAS_SSH_PORT is out of range"
fi
[[ "$NAS_HOST" =~ ^[A-Za-z0-9._-]+$ ]] || die "NAS_HOST has characters this script will not pass to ssh"
[[ "$NAS_SSH_USER" =~ ^[A-Za-z0-9._-]+$ ]] || die "NAS_SSH_USER has characters this script will not pass to ssh"
[[ -f "$NAS_SSH_KEY_PATH" && -r "$NAS_SSH_KEY_PATH" ]] || die "NAS_SSH_KEY_PATH is not a readable file"
case "$NAS_SSH_KEY_PATH" in
  *$'\n'*|*$'\r'*) die "NAS_SSH_KEY_PATH must be a single line" ;;
esac

remote_dir=$(printf '%q' "$MEDIA_COMPOSE_DIR")
remote_cmd="docker compose --project-directory ${remote_dir} ps --format json"

exec ssh \
  -i "$NAS_SSH_KEY_PATH" \
  -p "$NAS_SSH_PORT" \
  -o BatchMode=yes \
  -o IdentitiesOnly=yes \
  -o StrictHostKeyChecking=yes \
  -o ConnectTimeout=10 \
  -o RequestTTY=no \
  -o ClearAllForwardings=yes \
  -F /dev/null \
  -- \
  "${NAS_SSH_USER}@${NAS_HOST}" \
  "$remote_cmd"
