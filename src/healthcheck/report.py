from __future__ import annotations

import json
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path

from rich.console import Console
from rich.table import Table

from .models import CheckResult

console = Console()

def print_report(results: list[CheckResult]) -> None:
    table = Table(title="Health Check Results")
    table.add_column("Service")
    table.add_column("Status")
    table.add_column("HTTP")
    table.add_column("Latency (ms)")
    table.add_column("Error")

    for r in results:
        status = "OK" if r.ok else "FAIL"
        http = "-" if r.status_code is None else str(r.status_code)
        lat = "-" if r.latency_ms is None else f"{r.latency_ms:.0f}"
        err = "" if r.error is None else r.error
        table.add_row(r.name, status, http, lat, err)

    console.print(table)

def print_summary(results: list[CheckResult]) -> None:
    total = len(results)
    ok_count = sum(1 for r in results if r.ok)
    fail_count = total - ok_count

    latencies = [r.latency_ms for r in results if r.latency_ms is not None]
    avg_latency = (sum(latencies) / len(latencies)) if latencies else None

    if fail_count == 0:
        msg = f"✅ {ok_count}/{total} services healthy"
    else:
        msg = f"❌ {ok_count}/{total} services healthy ({fail_count} failed)"

    if avg_latency is not None:
        msg += f" • avg {avg_latency:.0f}ms"

    console.print(msg)

def write_json_report(results: list[CheckResult], out_path: str) -> None:
    payload = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "total": len(results),
        "ok": sum(1 for r in results if r.ok),
        "failed": sum(1 for r in results if not r.ok),
        "results": [asdict(r) for r in results],
    }

    path = Path(out_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

def exit_code(results: list[CheckResult]) -> int:
    return 0 if all(r.ok for r in results) else 1
