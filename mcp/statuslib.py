"""Parse read-only `docker compose ps` output into a health report.

No third-party packages. The report names services and health only.
It does not include mounts, labels, environment, or the connection settings.
"""

from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path

MAX_BYTES = 1_048_576
SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "safe-compose-ps.sh"
COLUMNS = ("NAME", "IMAGE", "COMMAND", "SERVICE", "CREATED", "STATUS", "PORTS")


class StatusError(Exception):
    """The check could not be collected or parsed. The message is safe to show."""


def report_from_text(text: str, source: str) -> dict:
    if source not in {"file", "local", "ssh"}:
        raise StatusError("internal: bad status source")
    raw = text.encode("utf-8", errors="replace")
    if len(raw) > MAX_BYTES:
        raise StatusError("compose ps input is larger than 1 MiB")
    services = parse_ps(text)
    counts = {"healthy": 0, "unhealthy": 0, "exited": 0}
    for service in services:
        counts[service["health"]] += 1
    if not services:
        summary = "unhealthy"
    elif counts["unhealthy"] or counts["exited"]:
        summary = "unhealthy"
    else:
        summary = "healthy"
    report = {
        "ok": True,
        "summary": summary,
        "source": source,
        "counts": counts,
        "services": services,
    }
    if not services:
        report["note"] = "no services in compose ps output"
    return report


def report_from_env() -> dict:
    """Run scripts/safe-compose-ps.sh and parse stdout. Stdin is not used."""
    if not SCRIPT.is_file():
        raise StatusError("missing scripts/safe-compose-ps.sh")
    env = os.environ.copy()
    env["COMPOSE_PS_NO_STDIN"] = "1"
    try:
        proc = subprocess.run(
            ["bash", str(SCRIPT)],
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            timeout=40,
            check=False,
            env=env,
        )
    except subprocess.TimeoutExpired as exc:
        raise StatusError("timed out waiting for compose ps (40s)") from exc
    if proc.returncode != 0:
        err = (proc.stderr or proc.stdout or "compose ps failed").strip()
        raise StatusError(err[-2000:] or "compose ps failed")
    return report_from_text(proc.stdout, _source_from_env())


def parse_ps(text: str) -> list[dict]:
    lines = _meaningful_lines(text)
    if not lines:
        return []
    first = lines[0].lstrip()
    if first.startswith("{") or first.startswith("["):
        return _parse_json(lines)
    return _parse_table(lines)


def _source_from_env() -> str:
    if os.environ.get("COMPOSE_PS_FILE"):
        return "file"
    if os.environ.get("NAS_HOST"):
        return "ssh"
    return "local"


def _meaningful_lines(text: str) -> list[str]:
    lines = []
    for line in text.splitlines():
        if not line.strip():
            continue
        if line.lstrip().startswith("#"):
            continue
        lines.append(line.rstrip("\r"))
    return lines


def _parse_json(lines: list[str]) -> list[dict]:
    blob = "\n".join(lines)
    try:
        data = json.loads(blob)
    except json.JSONDecodeError:
        data = None
    if isinstance(data, dict):
        return [_from_json_obj(data)]
    if isinstance(data, list):
        return [_from_json_obj(item) for item in data if isinstance(item, dict)]
    services: list[dict] = []
    for line in lines:
        try:
            item = json.loads(line)
        except json.JSONDecodeError as exc:
            raise StatusError("could not parse compose ps JSON") from exc
        if isinstance(item, dict):
            services.append(_from_json_obj(item))
        elif isinstance(item, list):
            services.extend(_from_json_obj(obj) for obj in item if isinstance(obj, dict))
        else:
            raise StatusError("could not parse compose ps JSON")
    return services


def _parse_table(lines: list[str]) -> list[dict]:
    header = lines[0]
    starts = _column_starts(header)
    if starts is None:
        raise StatusError("unrecognized compose ps table (expected NAME and STATUS columns)")
    services = []
    for line in lines[1:]:
        if set(line.strip()) <= {"-", "=", " "}:
            continue
        fields = {}
        for index, (pos, name) in enumerate(starts):
            end = starts[index + 1][0] if index + 1 < len(starts) else len(line)
            fields[name] = line[pos:end].strip() if pos < len(line) else ""
        name = fields.get("NAME", "")
        if not name or name.upper() == "NAME":
            continue
        service = fields.get("SERVICE") or name
        state, health = classify("", fields.get("STATUS", ""))
        services.append(
            {
                "service": service,
                "container": name,
                "state": state,
                "health": health,
                "status": fields.get("STATUS", ""),
            }
        )
    return services


def _column_starts(header: str) -> list[tuple[int, str]] | None:
    folded = header.upper()
    found: list[tuple[int, str]] = []
    for name in COLUMNS:
        pos = folded.find(name)
        if pos >= 0:
            found.append((pos, name))
    found.sort()
    names = {name for _, name in found}
    if "NAME" not in names or "STATUS" not in names:
        return None
    return found


def _from_json_obj(obj: dict) -> dict:
    service = str(obj.get("Service") or obj.get("service") or "").strip()
    container = str(obj.get("Name") or obj.get("Names") or obj.get("name") or service).strip()
    if not service:
        service = container or "unknown"
    if not container:
        container = service
    state = str(obj.get("State") or obj.get("state") or "").strip()
    status = str(obj.get("Status") or obj.get("status") or "").strip()
    health_field = str(obj.get("Health") or obj.get("health") or "").strip()
    state, health = classify(state, status, health_field)
    return {
        "service": service,
        "container": container,
        "state": state,
        "health": health,
        "status": status,
    }


def classify(state: str, status: str, health_field: str = "") -> tuple[str, str]:
    """Return (state, health). health is healthy, unhealthy, or exited."""
    state_l = (state or "").strip().lower()
    status_l = (status or "").strip().lower()
    health_l = (health_field or "").strip().lower()

    if not state_l:
        if status_l.startswith("exit") or status_l.startswith("dead"):
            state_l = "exited" if status_l.startswith("exit") else "dead"
        elif status_l.startswith("up"):
            state_l = "running"
        elif status_l.startswith("restart"):
            state_l = "restarting"
        elif status_l.startswith("paused") or status_l.startswith("created"):
            state_l = status_l.split()[0]
        else:
            state_l = "unknown"

    if state_l in {"exited", "dead"} or status_l.startswith("exited") or status_l.startswith("dead"):
        return "exited", "exited"

    starting = health_l == "starting" or "(health: starting)" in status_l
    unhealthy = (
        health_l == "unhealthy"
        or "(unhealthy)" in status_l
        or state_l in {"restarting", "paused", "created", "removing"}
        or starting
    )
    if unhealthy:
        return state_l, "unhealthy"

    if state_l == "running" or status_l.startswith("up"):
        return "running", "healthy"

    return state_l, "unhealthy"
