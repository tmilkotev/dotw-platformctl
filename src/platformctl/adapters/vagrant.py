from __future__ import annotations

import subprocess
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class VagrantMachineStatus:
    name: str
    state: str


def status(lab_path: Path) -> list[VagrantMachineStatus]:
    """
    Return Vagrant machine status for a lab by running:

      vagrant status --machine-readable

    lab_path must be the lab directory that contains a Vagrantfile.
    """
    cmd = ["vagrant", "status", "--machine-readable"]

    try:
        p = subprocess.run(
            cmd,
            cwd=str(lab_path),
            capture_output=True,
            text=True,
            check=False,
        )
    except FileNotFoundError:
        # vagrant not installed / not in PATH
        return []

    if p.returncode != 0:
        # vagrant command failed (lab not initialized etc.)
        return []

    machines: dict[str, str] = {}

    # machine-readable format: timestamp,target,type,data
    for line in p.stdout.splitlines():
        parts = line.split(",", 3)
        if len(parts) != 4:
            continue
        _ts, target, msg_type, data = parts
        if msg_type == "state":
            machines[target] = data

    return [VagrantMachineStatus(name=k, state=v) for k, v in sorted(machines.items())]

def ssh_config(lab_path: Path) -> dict[str, dict[str, str]]:
    """
    Return SSH connection details for each Vagrant machine by running:

      vagrant ssh-config <machine>

    Output keys:
      host, port, user, identityfile

    Returns:
      { "<machine>": {"host": "...", "port": "...", "user": "...", "identityfile": "..."} }
    """
    machines = status(lab_path)
    if not machines:
        return {}

    inventory: dict[str, dict[str, str]] = {}

    for m in machines:
        cmd = ["vagrant", "ssh-config", m.name]
        try:
            p = subprocess.run(
                cmd,
                cwd=str(lab_path),
                capture_output=True,
                text=True,
                check=False,
            )
        except FileNotFoundError:
            return {}

        if p.returncode != 0:
            continue

        data: dict[str, str] = {}
        for line in p.stdout.splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            # Example: HostName 127.0.0.1
            parts = line.split(None, 1)
            if len(parts) != 2:
                continue
            key, value = parts
            data[key] = value.strip().strip('"')

        # Normalize expected fields
        normalized = {
            "host": data.get("HostName", ""),
            "port": data.get("Port", ""),
            "user": data.get("User", ""),
            "identityfile": data.get("IdentityFile", ""),
        }

        if normalized["host"] and normalized["port"] and normalized["user"]:
            inventory[m.name] = normalized

    return inventory