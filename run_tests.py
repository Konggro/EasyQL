"""
Нэг командаар бүх тест ажиллуулах runner.

Usage:
  python run_tests.py
"""

import subprocess
import sys
from pathlib import Path


def run(cmd):
    print(f"\n$ {' '.join(cmd)}")
    return subprocess.call(cmd)


def main() -> int:
    root = Path(__file__).parent
    ok = True

    ok = ok and (run([sys.executable, str(root / "tests.py")]) == 0)
    ok = ok and (run([sys.executable, str(root / "negative_tests.py")]) == 0)

    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())

