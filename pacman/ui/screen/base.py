"""Actions and interface shared by the screens."""

from enum import Enum, auto
from typing import Optional, Protocol

from ..window import Key


class Action(Enum):
    """Actions used by the buttons and for navigation between screens."""

    PLAY = auto()
    LEADERBOARD = auto()
    HOME = auto()
    GAME_OVER = auto()
    QUIT = auto()
    INSTRUCTIONS = auto()


class Screen(Protocol):
    """Interface implemented by every screen."""

    def update(self, keys: list[Key]) -> Optional[Action]:
        """Update the screen and handle the pressed keys.

        Args:
            keys: Keys pressed since the last update.

        Returns:
            The action to perform, or None to stay on the screen.
        """
        ...

    def draw(self) -> None:
        """Draw the screen."""
        ...
