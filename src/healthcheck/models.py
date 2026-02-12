from dataclasses import dataclass
from typing import Optional

@dataclass(frozen=True)
class ServiceConfig:
    name: str
    url: str
    method: str = "GET"
    expected_status: int = 200

@dataclass(frozen=True)
class RunConfig:
    timeout_seconds: float = 5.0
    concurrency: int = 10
    retries: int = 0

@dataclass(frozen=True)
class CheckResult:
    name: str
    url: str
    ok: bool
    status_code: Optional[int]
    latency_ms: Optional[float]
    error: Optional[str]
