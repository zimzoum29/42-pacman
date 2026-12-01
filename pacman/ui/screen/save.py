"""End screen and text input used to save a score."""

from ...game.game import Game, Status
from ..window import Window, Key, WHITE, BLACK
from ..button import Action
from ...highscores import Highscores
from ...path import ASSET_DIR

WIN_PATH = ASSET_DIR / "win.png"
GAME_OVER_PATH = ASSET_DIR / "game_over.png"
TITLE_GAP = 40
SCORE_GAP = 50
SKIP_SAVE_PATH = ASSET_DIR / "skip_save.png"
SKIP_SAVE_MARGIN = 30
SAVE_BG_PATH = ASSET_DIR / "save_bg.png"
NAME_BOX_X = 450
NAME_BOX_Y = 540
NAME_BOX_W = 900
NAME_BOX_H = 150
MAX_LEN = 10


class EndScreen:
    """Screen showing the result and asking for the player's name."""

    def __init__(self, window: Window, game: Game,
                 highscores: Highscores) -> None:
        """Load the images and create the name input.

        Args:
            window: Window used to display the screen.
            game: Finished game.
            highscores: Highscores in which to save the result.
        """
        self._window = window
        self._game = game
        self._highscores = highscores
        self._won = game.status is Status.VICTORY
        self._title = window.load_image(
            WIN_PATH if self._won else GAME_OVER_PATH)
        self._skip_save = window.load_image(SKIP_SAVE_PATH)
        self._background = window.load_image(SAVE_BG_PATH)
        self._input_name = TextBar(
            window, NAME_BOX_W, NAME_BOX_H, NAME_BOX_X, NAME_BOX_Y, MAX_LEN,
            "QWERTYUIOPASDFGHJKLZXCVBNM0123456789 ", draw_frame=False)
        self._digits = {
            str(d): window.load_image(ASSET_DIR / f"digit_{d}.png")
            for d in range(10)
        }

    def update(self, keys: list[Key]) -> Action | None:
        """Handle name input, saving the score and leaving the screen.

        Args:
            keys: Keys pressed since the last update.

        Returns:
            The action to perform, or None to stay on the screen.
        """
        for key in keys:
            if key is Key.QUIT:
                return Action.QUIT
            if key is Key.ESCAPE:
                return Action.HOME
            if key is Key.ENTER and self._input_name.current_text.strip():
                self._highscores.update(
                    self._input_name.current_text, self._game.score,
                    self._game.level, self._won)
                return Action.HOME
            self._input_name.update(key)
        return None

    def draw(self) -> None:
        """Draw the background, title, skip hint, name input and score."""
        if self._background is not None:
            self._window.blit_centered(self._background)
        else:
            self._window.fill(BLACK)
        self._draw_title()
        self._draw_skip_save()
        self._input_name.draw()
        self._draw_score()

    def _draw_title(self) -> None:
        """Draw the victory or game over title above the name input."""
        if self._title is None:
            return
        y = self._input_name.y - TITLE_GAP - self._title.get_height()
        self._window.blit_centered_x(self._title, max(y, 0))

    def _draw_skip_save(self) -> None:
        """Draw the image explaining how to skip saving."""
        if self._skip_save is not None:
            self._window.blit(self._skip_save, SKIP_SAVE_MARGIN,
                              SKIP_SAVE_MARGIN)

    def _draw_score(self) -> None:
        """Draw the final score below the name input."""
        top = self._input_name.y + self._input_name.h + SCORE_GAP
        self._window.blit_text_images(self._digits, str(self._game.score),
                                      self._window.width // 2, top)


class TextBar:
    """Single-line text input.

    Attributes:
        w: Width in pixels.
        h: Height in pixels.
        x: Left position in pixels.
        y: Top position in pixels.
        current_text: Text entered by the player.
        text_len: Length initialized to 0, currently unused.
    """

    def __init__(self,
                 window: Window,
                 w: int,
                 h: int,
                 x: int,
                 y: int,
                 max_characters: int,
                 authorized_characters: str,
                 draw_frame: bool = True) -> None:
        """Initialize an empty text input.

        Args:
            window: Window used to display the input.
            w: Width in pixels.
            h: Height in pixels.
            x: Left position in pixels.
            y: Top position in pixels.
            max_characters: Maximum length of the text.
            authorized_characters: Accepted characters, in uppercase.
            draw_frame: Whether to draw the background and outline.
        """
        self._window = window
        self.w = w
        self.h = h
        self.x = x
        self.y = y
        self._max_characters = max_characters
        self._authorized_characters = authorized_characters
        self._draw_frame = draw_frame

        self.current_text = ""
        self.text_len = 0

    def update(self, key: Key) -> None:
        """Delete the last character or add an authorized one in uppercase.

        Args:
            key: Key that was pressed.
        """
        if key is Key.BACKSPACE:
            self.current_text = self.current_text[:-1]
        elif (len(key.char) == 1
              and key.char.upper() in self._authorized_characters
              and len(self.current_text) < self._max_characters):
            self.current_text += key.char.upper()

    def draw(self) -> None:
        """Draw the text and, if enabled, its frame."""
        if self._draw_frame:
            self._draw_bar()
        self._draw_text()

    def _draw_bar(self) -> None:
        """Draw the background and outline of the input."""
        self._window.draw_rounded_rect(self.x, self.y, self.w, self.h,
                                       20, BLACK)
        self._window.draw_rounded_rect_outline(self.x, self.y, self.w,
                                               self.h, 20, WHITE)

    def _draw_text(self) -> None:
        """Draw the current text in the center of the input."""
        self._window.text_centered_in_rect(
            self.current_text, self.x, self.y, self.w, self.h,
            self.h // 2, WHITE)
