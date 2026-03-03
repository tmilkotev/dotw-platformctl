from __future__ import annotations

from pathlib import Path

from platformctl.adapters import vagrant
from platformctl.workspace.discover import discover_labs


def run(lab_name: str) -> dict:
    """
    Lab status (phase 2): validate lab exists + report vagrant machine status.
    """
    labs = discover_labs()
    for lab in labs:
        if lab.name == lab_name:
            lab_path: Path = lab.path

            machines = vagrant.status(lab_path)
            return {
                "name": lab.name,
                "path": str(lab_path),
                "exists": True,
                "vagrant": {
                    "machines": [{"name": m.name, "state": m.state} for m in machines]
                },
            }

    return {"name": lab_name, "exists": False}