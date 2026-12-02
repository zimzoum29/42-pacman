"""Paths to the project directories."""

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
ASSET_DIR = ROOT_DIR / "pacman" / "assets"

if getattr(sys, "frozen", False):
    APP_DIR = Path(sys.executable).resolve().parent
else:
    APP_DIR = ROOT_DIR

HIGHSCORES_DIR = APP_DIR / "highscores"
DEFAULT_CONFIG = APP_DIR / "config.json"
