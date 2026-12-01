"""Image button used in the menus."""

from pathlib import Path

import pygame

from .window import Window
from .screen.base import Action


class Button:
    """Button with an idle and an active image.

    Attributes:
        action: Action associated with the button.
    """

    def __init__(self, window: Window, idle_path: Path, active_path: Path,
                 action: Action) -> None:
        """Load the button images.

        Args:
            window: Window used to load the images.
            idle_path: Path to the image shown when not selected.
            active_path: Path to the image shown when selected.
            action: Action associated with the button.
        """
        self.action = action
        self._idle = window.load_image(idle_path)
        self._active = window.load_image(active_path)

    @property
    def height(self) -> int:
        """Return the height of the idle image, or of the active one.

        Returns:
            The height in pixels, or 0 if neither image is available.
        """
        plate = self._idle or self._active
        return plate.get_height() if plate is not None else 0

    def plate(self, active: bool) -> pygame.Surface | None:
        """Return the image matching the button state.

        Args:
            active: Whether the button is selected.

        Returns:
            The image, or None if it could not be loaded.
        """
        return self._active if active else self._idle
