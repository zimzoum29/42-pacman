"""Entry point of the Pac-Man game."""

import os
import sys

os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"

from pacman.app import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main(sys.argv))
