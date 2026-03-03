from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Optional


@dataclass(frozen=True)
class StepResult:
    name: str
    ok: bool
    message: str = ""


@dataclass(frozen=True)
class Step:
    name: str
    func: Callable[[], StepResult]
    description: Optional[str] = None