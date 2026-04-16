"""Cross-platform build script for OmniCheckTool.

Usage:
    python build.py              # build single-file exe (--onefile)
    python build.py --onedir     # build one-directory bundle (faster startup)
    python build.py --clean      # force full rebuild
"""

from __future__ import annotations

import argparse
import subprocess
import sys


def main() -> None:
    parser = argparse.ArgumentParser(description="Build OmniCheckTool executable")
    parser.add_argument(
        "--onedir",
        action="store_true",
        help="Build a one-directory bundle instead of a single file",
    )
    parser.add_argument(
        "--clean",
        action="store_true",
        help="Clean build artefacts before building",
    )
    args = parser.parse_args()

    cmd: list[str] = [sys.executable, "-m", "PyInstaller"]

    if args.clean:
        cmd.append("--clean")

    if args.onedir:
        # One-directory mode: faster startup, easier to debug
        cmd.append("--onedir")
    # else: spec already configures --onefile via EXE(a.binaries, a.datas, ...)

    cmd.append("OmniCheckTool.spec")

    print(f"Running: {' '.join(cmd)}")
    result = subprocess.run(cmd, check=False)
    sys.exit(result.returncode)


if __name__ == "__main__":
    main()
