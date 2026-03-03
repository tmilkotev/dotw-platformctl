from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, List

from platformctl.execution.step import Step, StepResult


@dataclass(frozen=True)
class RunResult:
    ok: bool
    steps: List[StepResult]


def run_steps(steps: Iterable[Step]) -> RunResult:
    """
    Run steps sequentially. Stop on first failure.

    This is the minimal execution engine. Concurrency/retry/timeouts come later.
    """
    results: List[StepResult] = []
    for step in steps:
        r = step.func()
        results.append(r)
        if not r.ok:
            return RunResult(ok=False, steps=results)
    return RunResult(ok=True, steps=results)