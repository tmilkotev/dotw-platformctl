from __future__ import annotations

from pathlib import Path

from platformctl.adapters import vagrant
from platformctl.workspace.discover import discover_labs


def run(lab_name: str) -> dict:
    """
    Return SSH inventory for a lab using Vagrant ssh-config.

    Provides clear error details for enterprise-grade diagnostics.

    No printing here.
    """
    labs = discover_labs()
    lab = next((l for l in labs if l.name == lab_name), None)
    if lab is None:
        return {
            "lab": lab_name,
            "ok": False,
            "error": "lab_not_found",
        }

    lab_path: Path = lab.path

    machines = vagrant.status(lab_path)

    if not machines:
        return {
            "lab": lab_name,
            "path": str(lab_path),
            "ok": False,
            "error": "no_machines",
            "error_detail": "no Vagrant machines found (run 'vagrant up')",
        }

    not_running = [m.name for m in machines if m.state != "running"]
    if not_running:
        return {
            "lab": lab_name,
            "path": str(lab_path),
            "ok": False,
            "error": "machines_not_running",
            "error_detail": f"machines not running: {', '.join(not_running)} (run 'vagrant up')",
        }

    inv = vagrant.ssh_config(lab_path)

    if not inv:
        return {
            "lab": lab_name,
            "path": str(lab_path),
            "ok": False,
            "error": "ssh_config_unavailable",
            "error_detail": "vagrant ssh-config returned no usable endpoints",
        }

    return {
        "lab": lab_name,
        "path": str(lab_path),
        "ok": True,
        "ssh": {"inventory": inv},
    }