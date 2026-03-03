from __future__ import annotations

from pathlib import Path

from platformctl.adapters import vagrant
from platformctl.execution.engine import run_steps
from platformctl.execution.step import Step, StepResult
from platformctl.workspace.discover import discover_labs


def run(lab_name: str) -> dict:
    """
    Bootstrap skeleton (phase 0):
    - validate lab exists
    - validate vagrant machines are running
    - build ssh inventory via `vagrant ssh-config`

    Returns structured results. No printing here.
    """
    labs = discover_labs()
    lab = next((l for l in labs if l.name == lab_name), None)
    if lab is None:
        return {"lab": lab_name, "ok": False, "error": "lab_not_found"}

    lab_path: Path = lab.path

    def step_lab_exists() -> StepResult:
        return StepResult(name="lab_exists", ok=True, message=str(lab_path))

    def step_vagrant_running() -> StepResult:
        machines = vagrant.status(lab_path)
        if not machines:
            return StepResult(
                name="vagrant_status",
                ok=False,
                message="vagrant status unavailable (is vagrant installed? is this a valid lab?)",
            )

        not_running = [m.name for m in machines if m.state != "running"]
        if not_running:
            return StepResult(
                name="vagrant_running",
                ok=False,
                message=f"machines not running: {', '.join(not_running)}",
            )

        return StepResult(
            name="vagrant_running",
            ok=True,
            message=f"{len(machines)} machines running",
        )

    def step_vagrant_ssh_inventory() -> StepResult:
        inv = vagrant.ssh_config(lab_path)
        if not inv:
            return StepResult(
                name="vagrant_ssh_inventory",
                ok=False,
                message="unable to build ssh inventory from vagrant ssh-config",
            )
        return StepResult(
            name="vagrant_ssh_inventory",
            ok=True,
            message=f"{len(inv)} ssh endpoints discovered",
        )

    steps = [
        Step(name="lab_exists", func=step_lab_exists),
        Step(name="vagrant_running", func=step_vagrant_running),
        Step(name="vagrant_ssh_inventory", func=step_vagrant_ssh_inventory),
    ]

    rr = run_steps(steps)

    # include inventory (structured data) for downstream bootstrap steps
    inventory = vagrant.ssh_config(lab_path)

    return {
        "lab": lab_name,
        "path": str(lab_path),
        "ok": rr.ok,
        "steps": [{"name": s.name, "ok": s.ok, "message": s.message} for s in rr.steps],
        "ssh": {
            "inventory": inventory,
        },
    }