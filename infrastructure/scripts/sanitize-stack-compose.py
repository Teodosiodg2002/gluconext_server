#!/usr/bin/env python3
"""Adapta la salida de `docker compose config` para `docker stack deploy`."""
from __future__ import annotations

import json
import shlex
import sys
from typing import Any


def clean_nulls(obj: Any) -> Any:
    if isinstance(obj, dict):
        return {key: clean_nulls(value) for key, value in obj.items() if value is not None}
    if isinstance(obj, list):
        return [clean_nulls(item) for item in obj]
    return obj


def sanitize(doc: dict[str, Any]) -> dict[str, Any]:
    doc.pop("name", None)

    for service in doc.get("services", {}).values():
        for key in ("build", "restart", "profiles", "mem_limit", "env_file"):
            service.pop(key, None)

        networks = service.get("networks")
        if isinstance(networks, dict):
            service["networks"] = {
                name: {} if config is None else config
                for name, config in networks.items()
            }

        depends_on = service.get("depends_on")
        if isinstance(depends_on, dict):
            service["depends_on"] = list(depends_on.keys())

        command = service.get("command")
        if isinstance(command, list):
            service["command"] = " ".join(shlex.quote(part) for part in command)

        for port in service.get("ports") or []:
            if isinstance(port, dict) and "published" in port:
                published = port["published"]
                if isinstance(published, str) and published.isdigit():
                    port["published"] = int(published)

    return clean_nulls(doc)


def main() -> int:
    if len(sys.argv) != 3:
        print(f"Uso: {sys.argv[0]} <entrada.json> <salida.json>", file=sys.stderr)
        return 1

    with open(sys.argv[1], encoding="utf-8") as handle:
        document = json.load(handle)

    document = sanitize(document)

    with open(sys.argv[2], "w", encoding="utf-8") as handle:
        json.dump(document, handle)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
