"""Application startup, main loop and screen navigation."""

import sys
import time
from typing import Optional
from pathlib import Path
from .config import Config, ConfigError, load_config
from .highscores import Highscores
from .path import DEFAULT_CONFIG, HIGHSCORES_DIR
from .ui.screen.base import Action, Screen
from .ui.screen.game import GameScreen
from .ui.screen.home import HomeScreen
from .ui.screen.instructions import InstructionsScreen
from .ui.screen.leaderboard import LeaderboardScreen
from .ui.screen.save import EndScreen
from .ui.window import Window, WindowError
from .game.maze import MazeError

TARGET_FPS = 60
FRAME_TIME = 1.0 / TARGET_FPS
USAGE = "usage: python3 pac-man.py <config.json>"


class App:
    """Run the main loop and switch between screens."""

    def __init__(self, window: Window, config: Config,
                 highscores: Highscores) -> None:
        """Initialize the application on the home screen.

        Args:
            window: Window used to display the screens.
            config: Game configuration.
            highscores: Highscores shown and updated by the screens.
        """
        self._window = window
        self._config = config
        self._highscores = highscores
        self._screen: Screen = HomeScreen(window)

    def run(self) -> None:
        """Run the main loop and save the highscores when quitting."""
        while True:
            start = time.monotonic()

            action = self._screen.update(self._window.keys())
            if action is Action.QUIT:
                self._highscores.save()
                return

            if action is not None:
                self._screen = self._next_screen(action)

            self._screen.draw()
            self._window.present()

            spare = FRAME_TIME - (time.monotonic() - start)
            if spare > 0:
                time.sleep(spare)

    def _next_screen(self, action: Action) -> Screen:
        """Create the screen matching an action.

        Args:
            action: Action returned by the current screen.

        Returns:
            The screen to display next.
        """
        match action:
            case Action.PLAY:
                return GameScreen(self._window, self._config)
            case Action.LEADERBOARD:
                return LeaderboardScreen(self._window,
                                         self._highscores.scores)
            case Action.GAME_OVER:
                if isinstance(self._screen, GameScreen):
                    return EndScreen(self._window, self._screen._game,
                                     self._highscores)
                else:
                    return HomeScreen(self._window)
            case Action.INSTRUCTIONS:
                return InstructionsScreen(self._window, self._config)
            case _:
                return HomeScreen(self._window)


def load_files(config_path: str) -> tuple[Config, Highscores]:
    """Load the configuration and the highscores it refers to.

    Args:
        config_path: Path to the configuration file.

    Returns:
        The configuration and the highscores.

    Raises:
        ConfigError: If the configuration file cannot be loaded.
    """
    config = load_config(config_path)
    filename = Path(config.highscore_filename).name
    highscores = Highscores(HIGHSCORES_DIR / filename)
    return config, highscores


def main(argv: list[str]) -> int:
    """Start the game and report errors on the standard error output.

    Args:
        argv: Command-line arguments, including the program name.

    Returns:
        The exit code: 0 on success, 1 on error.
    """
    if len(argv) == 1 and getattr(sys, "frozen", False):
        argv = [argv[0], str(DEFAULT_CONFIG)]
    if len(argv) != 2:
        print(USAGE, file=sys.stderr)
        return 1

    try:
        config, highscores = load_files(argv[1])
    except ConfigError as e:
        print(f"[ERROR] {e}", file=sys.stderr)
        return 1

    window: Optional[Window] = None
    try:
        window = Window()
        App(window, config, highscores).run()
    except (WindowError, MazeError) as e:
        print(f"[ERROR] {e}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("\ninterrupted")
    except Exception as e:
        print(f"[ERROR] unexpected error: {e!r}", file=sys.stderr)
        return 1
    finally:
        if window is not None:
            window.close()
    return 0
