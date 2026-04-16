"""OmniCheckTool — Local file integrity verification and hash calculator.

Run with:
    python main.py
"""

import sys
import os

# Ensure the project root is on sys.path so that ``import algorithms`` etc.
# resolve correctly regardless of the working directory.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from gui.app import App


def main() -> None:
    app = App()
    app.mainloop()


if __name__ == "__main__":
    main()
