import json
from pathlib import Path
from typing import Any

import yaml

from .models import RunConfig, ServiceConfig

def _load_raw(path: Path) -> dict[str, Any]:
    data = path.read_text(encoding="utf-8")
    if path.suffix.lower() in {".yml", ".yaml"}:
        return yaml.safe_load(data) or {}
    if path.suffix.lower() == ".json":
        return json.loads(data)
    raise ValueError("Config must be .yml/.yaml or .json")

def load_config(path_str: str) -> tuple[RunConfig, list[ServiceConfig]]:
    path = Path(path_str)
    
    if not path.exists():
        raise FileNotFoundError(
            f"Config file not found: {path.resolve()}\n"
            f"Tip: run the command from your project root or pass an absolute path."
        )
    raw = _load_raw(path)

    run = RunConfig(
        timeout_seconds=float(raw.get("timeout_seconds", 5)),
        concurrency=int(raw.get("concurrency", 10)),
        retries=int(raw.get("retries", 0)),
    )
    
    services_raw = raw.get("services", [])
    services: list[ServiceConfig] = []
    for s in services_raw:
        services.append(ServiceConfig(
            name=str(s["name"]),
            url=str(s["url"]),
            method=str(s.get("method", "GET")).upper(),
            expected_status=int(s.get("expected_status", 200)),
        ))
    return run, services
