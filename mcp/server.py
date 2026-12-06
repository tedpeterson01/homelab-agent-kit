#!/usr/bin/env python3
"""Minimal MCP stdio server with one read-only tool: media_stack_status.

Newline-delimited JSON-RPC. Logs go to stderr. Stdout is the protocol.
No third-party packages. Requires Python 3.11+.
"""

from __future__ import annotations

import json
import sys

from statuslib import StatusError, report_from_env

SERVER_NAME = "homelab-agent-kit"
SERVER_VERSION = "0.1.0"
SUPPORTED_PROTOCOLS = ("2024-11-05", "2025-03-26", "2025-06-18")
DEFAULT_PROTOCOL = SUPPORTED_PROTOCOLS[0]

TOOL = {
    "name": "media_stack_status",
    "description": (
        "Read-only health of one Docker Compose media stack. "
        "Returns each service with state and health (healthy, unhealthy, or exited) "
        "and an overall summary. Connection settings come from the server environment "
        "(NAS_HOST, NAS_SSH_PORT, NAS_SSH_USER, NAS_SSH_KEY_PATH, MEDIA_COMPOSE_DIR, "
        "or COMPOSE_PS_FILE for a demo file). Takes no arguments. "
        "Does not restart, stop, or modify containers."
    ),
    "inputSchema": {
        "type": "object",
        "properties": {},
        "additionalProperties": False,
    },
}


def _write(message: dict) -> None:
    sys.stdout.write(json.dumps(message, separators=(",", ":")) + "\n")
    sys.stdout.flush()


def _result(req_id, result: dict) -> None:
    _write({"jsonrpc": "2.0", "id": req_id, "result": result})


def _error(req_id, code: int, message: str) -> None:
    _write({"jsonrpc": "2.0", "id": req_id, "error": {"code": code, "message": message}})


def _tool_result(report: dict | None, error: str | None) -> dict:
    if error is not None:
        return {
            "content": [{"type": "text", "text": error}],
            "isError": True,
        }
    text = json.dumps(report, indent=2)
    return {
        "content": [{"type": "text", "text": text}],
        "structuredContent": report,
        "isError": False,
    }


def _initialize(params: dict) -> dict:
    requested = str((params or {}).get("protocolVersion") or "")
    protocol = requested if requested in SUPPORTED_PROTOCOLS else DEFAULT_PROTOCOL
    return {
        "protocolVersion": protocol,
        "capabilities": {"tools": {}},
        "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
        "instructions": (
            "Call media_stack_status for a read-only health check. "
            "Do not restart containers. This server has no write tools."
        ),
    }


def _call_tool(params: dict) -> dict:
    name = (params or {}).get("name")
    if name != TOOL["name"]:
        return _tool_result(None, f"unknown tool: {name}")
    arguments = (params or {}).get("arguments") or {}
    if arguments:
        return _tool_result(
            None,
            "media_stack_status takes no arguments. Set connection env vars on the server process.",
        )
    try:
        report = report_from_env()
    except StatusError as exc:
        return _tool_result(None, str(exc))
    return _tool_result(report, None)


def _handle(method: str, params: dict) -> dict:
    if method == "initialize":
        return _initialize(params)
    if method == "ping":
        return {}
    if method == "tools/list":
        return {"tools": [TOOL]}
    if method == "tools/call":
        return _call_tool(params)
    raise KeyError(method)


def main() -> int:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            message = json.loads(line)
        except json.JSONDecodeError:
            _error(None, -32700, "parse error")
            continue
        if not isinstance(message, dict):
            _error(None, -32600, "invalid request")
            continue
        method = message.get("method")
        if not isinstance(method, str):
            if "id" in message:
                _error(message.get("id"), -32600, "invalid request")
            continue
        # Notifications have no id and get no response.
        if "id" not in message or method.startswith("notifications/"):
            continue
        req_id = message.get("id")
        try:
            result = _handle(method, message.get("params") or {})
        except KeyError:
            _error(req_id, -32601, f"method not found: {method}")
            continue
        except Exception as exc:  # noqa: BLE001 — protocol boundary, message only
            _error(req_id, -32603, f"internal error: {exc}")
            continue
        _result(req_id, result)
    return 0


if __name__ == "__main__":
    sys.exit(main())
