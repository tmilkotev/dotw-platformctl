from __future__ import annotations

from platformctl.workspace.discover import discover_labs, lab_names


def run() -> list[str]:
    """
    List discovered labs.

    Returns:
        List of lab names (sorted).
    """
    return lab_names(discover_labs())