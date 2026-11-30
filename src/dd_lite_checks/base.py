"""Minimal check base class and an in-memory aggregator."""

from __future__ import annotations

import enum
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


class Status(enum.IntEnum):
    OK = 0
    WARNING = 1
    CRITICAL = 2
    UNKNOWN = 3


@dataclass
class Metric:
    name: str
    value: float
    tags: List[str] = field(default_factory=list)


@dataclass
class ServiceCheck:
    name: str
    status: Status
    message: str = ""
    tags: List[str] = field(default_factory=list)


@dataclass
class Aggregator:
    metrics: List[Metric] = field(default_factory=list)
    service_checks: List[ServiceCheck] = field(default_factory=list)


class AgentCheck:
    """Base class for a check. Subclasses implement ``check()``."""

    name = "base"

    def __init__(self, instance: Dict[str, Any], init_config: Optional[Dict[str, Any]] = None):
        self.instance = instance
        self.init_config = init_config or {}
        self.tags = list(instance.get("tags", []))
        self.aggregator = Aggregator()

    def gauge(self, name: str, value: float, tags: Optional[List[str]] = None) -> None:
        self.aggregator.metrics.append(Metric(name, float(value), self.tags + (tags or [])))

    def service_check(self, name: str, status: Status, message: str = "", tags: Optional[List[str]] = None) -> None:
        self.aggregator.service_checks.append(ServiceCheck(name, status, message, self.tags + (tags or [])))

    def run(self) -> Aggregator:
        self.check()
        return self.aggregator

    def check(self) -> None:  # pragma: no cover - abstract
        raise NotImplementedError
