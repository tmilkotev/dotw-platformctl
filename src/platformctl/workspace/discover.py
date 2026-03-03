# src/platformctl/workspace/discover.py
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


@dataclass(frozen=True)
class LabCandidate:
    """A discovered Vagrant lab."""
    name: str
    path: Path


def _repo_root_from_file(file_path: str) -> Path:
    """
    Resolve repository root based on this file location.

    Expected file path:
      <repo>/src/platformctl/workspace/discover.py

    Repo root is 4 levels up from this file:
      workspace -> platformctl -> src -> <repo>
    """
    return Path(file_path).resolve().parents[3]


def default_labs_root() -> Path:
    """
    Return the default labs root directory.

    Contract (your current workspace):
      <repo-root>/../vagrant/labs

    Example:
      D:\\IT\\repos\\platformctl      (repo root)
      D:\\IT\\repos\\vagrant\\labs    (labs root)
    """
    repo_root = _repo_root_from_file(__file__)
    return (repo_root.parent / "vagrant" / "labs").resolve()


def discover_labs(labs_root: Path | None = None) -> list[LabCandidate]:
    """
    Discover labs under the labs root.

    A valid lab directory is:
      <labs_root>/<lab-name>/Vagrantfile

    Returns:
      Sorted list of LabCandidate (by name).
    """
    root = (labs_root or default_labs_root()).resolve()
    if not root.exists() or not root.is_dir():
        return []

    labs: list[LabCandidate] = []
    for entry in root.iterdir():
        if not entry.is_dir():
            continue
        if (entry / "Vagrantfile").is_file():
            labs.append(LabCandidate(name=entry.name, path=entry.resolve()))

    labs.sort(key=lambda x: x.name.lower())
    return labs


def lab_names(labs: Iterable[LabCandidate]) -> list[str]:
    """Helper to extract lab names from discovered candidates."""
    return [l.name for l in labs]