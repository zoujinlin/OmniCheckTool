"""OmniCheckTool — entry point.

Run with:
    python main.py
"""

import sys

# Ensure the project root is on sys.path so imports work when invoked
# directly with `python main.py` from any working directory.
import os

_ROOT = os.path.dirname(os.path.abspath(__file__))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from gui.app import App  # noqa: E402 — import after path fix


def main() -> None:
    """Bootstrap and run the application."""
    app = App()
    app.mainloop()


if __name__ == "__main__":
    main()
