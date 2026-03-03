from __future__ import annotations

from typing import Sequence


def route(argv: Sequence[str]) -> int:
    """
    Route CLI arguments to actions.
    This keeps cli.py small and prevents it from growing.
    """
    args = list(argv[1:])

    if args == ["lab", "list"]:
        from platformctl.actions.lab_list import run

        for name in run():
            print(name)
        return 0

    if len(args) == 3 and args[0] == "lab" and args[1] == "status":
        from platformctl.actions.lab_status import run

        lab_name = args[2]
        info = run(lab_name)

        if not info.get("exists"):
            print(f"lab '{lab_name}' not found")
            return 3

        print(f"lab: {info['name']}")
        print(f"path: {info['path']}")

        machines = info.get("vagrant", {}).get("machines", [])
        if machines:
            print("vagrant:")
            for m in machines:
                print(f"  - {m['name']}: {m['state']}")
        else:
            print("vagrant: unavailable")

        return 0

    if len(args) == 3 and args[0] == "lab" and args[1] == "bootstrap":
        from platformctl.actions.lab_bootstrap import run

        lab_name = args[2]
        result = run(lab_name)

        if not result.get("ok"):
            if result.get("error") == "lab_not_found":
                print(f"lab '{lab_name}' not found")
                return 3

            print(f"bootstrap failed for lab '{lab_name}'")
            for s in result.get("steps", []):
                status = "ok" if s.get("ok") else "fail"
                msg = s.get("message", "")
                print(f"  - {s['name']}: {status} {msg}")
            return 4

        print(f"bootstrap prechecks passed for lab '{lab_name}'")
        for s in result.get("steps", []):
            msg = s.get("message", "")
            print(f"  - {s['name']}: ok {msg}")
        return 0

    if len(args) == 3 and args[0] == "lab" and args[1] == "inventory":
        from platformctl.actions.lab_inventory import run

        lab_name = args[2]
        result = run(lab_name)

        if not result.get("ok"):
            if result.get("error") == "lab_not_found":
                print(f"lab '{lab_name}' not found")
                return 3
            detail = result.get("error_detail", "inventory unavailable")
            print(f"inventory unavailable for lab '{lab_name}'")
            print(f"reason: {detail}")
            return 4

        print(f"lab: {result['lab']}")
        print(f"path: {result['path']}")
        print("ssh inventory:")

        inv = result.get("ssh", {}).get("inventory", {})
        for machine_name in sorted(inv.keys()):
            e = inv[machine_name]
            host = e.get("host", "")
            port = e.get("port", "")
            user = e.get("user", "")
            ident = e.get("identityfile", "")
            ident_tail = ident.replace("\\", "/").split("/")[-2:]
            ident_short = "/".join(ident_tail) if ident_tail else ident
            print(f"  - {machine_name}: {user}@{host}:{port} ({ident_short})")
        return 0

    print("Usage:")
    print("  platformctl lab list")
    print("  platformctl lab status <lab-name>")
    print("  platformctl lab bootstrap <lab-name>")
    print("  platformctl lab inventory <lab-name>")
    return 2