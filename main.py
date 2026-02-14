"""Main entry point. It delegates to the CLI module in src.cli."""

import sys

from src.cli import main

if __name__ == "__main__":
    sys.exit(main())
