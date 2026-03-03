"""
platformctl CLI entrypoint.

CLI responsibilities:
- Parse command-line arguments
- Dispatch to appropriate actions
- Return exit codes

Business logic MUST NOT be implemented here.
"""

from __future__ import annotations

import sys


def main(argv=None) -> int:
    if argv is None:
        argv = sys.argv  # pass full argv

    from platformctl.actions.router import route
    return route(argv)