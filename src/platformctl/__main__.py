"""
platformctl module execution entrypoint.

Allows execution via:

    python -m platformctl
"""

from .cli import main


if __name__ == "__main__":
    raise SystemExit(main())