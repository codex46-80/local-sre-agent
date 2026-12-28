#!/usr/bin/env python3
"""Run repository Python syntax and unit validation."""

import subprocess
import sys


def main() -> int:
    checks = [
        ([sys.executable, "-m", "compileall", "-q", "."], "Python syntax"),
        ([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"], "Python unit tests"),
    ]

    for command, label in checks:
        print(f"\n== {label} ==")
        result = subprocess.run(command, cwd=".")
        if result.returncode != 0:
            print(f"{label} failed", file=sys.stderr)
            return result.returncode

    print("\nPython validation passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
