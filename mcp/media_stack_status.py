#!/usr/bin/env python3
"""Read-only health check for one Docker Compose media stack.

Prints JSON. Does not restart or change containers. Connection settings
come from the environment. See mcp/README.md.

Offline demo, from the repo root:

    python3 mcp/media_stack_status.py --input examples/fake-docker-ps.txt
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from statuslib import StatusError, report_from_env, report_from_text


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Read-only Docker Compose media stack health check. Prints JSON."
    )
    parser.add_argument(
        "--input",
        metavar="PATH",
        help="compose ps output to parse (table or JSON). Skips Docker and SSH.",
    )
    args = parser.parse_args(argv)
    try:
        if args.input:
            path = Path(args.input)
            if not path.is_file():
                raise StatusError("input path is not a readable file")
            report = report_from_text(path.read_text(encoding="utf-8"), "file")
        else:
            piped = ""
            # A terminal has no demo payload. An empty pipe (cron, a closed
            # stdin) must fall through to Docker or SSH, not look like a file.
            if not sys.stdin.isatty():
                piped = sys.stdin.read()
            if piped:
                report = report_from_text(piped, "file")
            else:
                report = report_from_env()
    except StatusError as exc:
        print(f"media_stack_status: {exc}", file=sys.stderr)
        return 1
    json.dump(report, sys.stdout, indent=2)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
