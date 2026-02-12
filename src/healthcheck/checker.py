import asyncio
import time
from typing import Optional

import httpx

from .models import CheckResult, RunConfig, ServiceConfig

async def _check_one(
    client: httpx.AsyncClient,
    svc: ServiceConfig,
    timeout_seconds: float,
) -> CheckResult:
    start = time.perf_counter()
    try:
        resp = await client.request(svc.method, svc.url, timeout=timeout_seconds)
        latency_ms = (time.perf_counter() - start) * 1000
        ok = resp.status_code == svc.expected_status
        return CheckResult(
            name=svc.name,
            url=svc.url,
            ok=ok,
            status_code=resp.status_code,
            latency_ms=latency_ms,
            error=None if ok else f"Expected {svc.expected_status}",
        )
    except Exception as e:
        latency_ms = (time.perf_counter() - start) * 1000
        return CheckResult(
            name=svc.name,
            url=svc.url,
            ok=False,
            status_code=None,
            latency_ms=latency_ms,
            error=str(e),
        )

async def run_checks(run: RunConfig, services: list[ServiceConfig]) -> list[CheckResult]:
    sem = asyncio.Semaphore(run.concurrency)

    async with httpx.AsyncClient(follow_redirects=True) as client:
        async def wrapped(svc: ServiceConfig) -> CheckResult:
            async with sem:
                last: Optional[CheckResult] = None
                for _ in range(run.retries + 1):
                    last = await _check_one(client, svc, run.timeout_seconds)
                    if last.ok:
                        return last
                return last  # type: ignore

        tasks = [asyncio.create_task(wrapped(s)) for s in services]
        return await asyncio.gather(*tasks)
