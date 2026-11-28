import time
import pygame

from ...game.game import Game, Status
from ..window import Window, Key, WHITE, BLACK
from ..button import Action
from ...highscores import Highscores
from ...path import ASSET_DIR

WIN_PATH = ASSET_DIR / "win.png"
GAME_OVER_PATH = ASSET_DIR / "game_over.png"
TITLE_GAP = 40
SKIP_SAVE_PATH = ASSET_DIR / "skip_save.png"
SKIP_SAVE_MARGIN = 30
SAVE_BG_PATH = ASSET_DIR / "save_bg.png"
NAME_BOX_X = 450
NAME_BOX_Y = 540
NAME_BOX_W = 900
NAME_BOX_H = 150
MAX_LEN = 20

class EndScreen:

    def __init__(self, window: Window, game: Game, highscores: Highscores) -> None:
        self._window = window
        self.stats = {
            "score": game.score,
            "time_left": game.time_left,
            "lives_left": game.lives
        }
        self._game = game
        self._highscores = highscores
        self._won = game.status is Status.VICTORY
        self._title = window.load_image(WIN_PATH if self._won else GAME_OVER_PATH)
        self._skip_save = window.load_image(SKIP_SAVE_PATH)
        self._background = window.load_image(SAVE_BG_PATH)
        self._input_name = TextBar(window,
                                   NAME_BOX_W,
                                   NAME_BOX_H,
                                   NAME_BOX_X,
                                   NAME_BOX_Y,
                                   MAX_LEN,
                                   "QWERTYUIOPASDFGHJKLZXCVBNM0123456789 ",
                                   draw_frame=False)

    def update(self, keys: list[Key]) -> Action | None:
        for key in keys:
            if key is Key.QUIT:
                return Action.QUIT
            if key is Key.ESCAPE:
                return Action.HOME
            if key is Key.ENTER:
                self._highscores.update(self._input_name.current_text, self._game.score, self._game.level, self._won)
                return Action.HOME
            self._input_name.update(key)

    def draw(self) -> None:
        if self._background is not None:
            self._window.blit_centered(self._background)
        else:
            self._window.fill(BLACK)
        self._draw_title()
        self._draw_skip_save()
        self._input_name.draw()

    def _draw_title(self) -> None:
        if self._title is None:
            return
        y = self._input_name.y - TITLE_GAP - self._title.get_height()
        self._window.blit_centered_x(self._title, max(y, 0))

    def _draw_skip_save(self) -> None:
        if self._skip_save is not None:
            self._window.blit(self._skip_save, SKIP_SAVE_MARGIN, SKIP_SAVE_MARGIN)

    def _draw_victory(self) -> None:
        ...

    def _draw_defeat(self) -> None:
        ...

    def _draw_name_input(self) -> None:
        ...

    def _draw_stats(self) -> None:
        ...


class TextBar:

    def __init__(self,
                 window: Window,
                 w: int,
                 h: int,
                 x: int,
                 y: int,
                 max_characters: int,
                 authorized_characters: str,
                 draw_frame: bool = True) -> None:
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
        self._cursor_blink = 0.5
        self._last_blink = time.monotonic()
        self._cursor_printed = True
        self._cursor_index = 0

    def update(self, key: Key) -> None:
        if key is Key.BACKSPACE and self._cursor_index > 0:
            self.current_text = (self.current_text[:self._cursor_index - 1]
                                + self.current_text[self._cursor_index:])
            self._cursor_index -= 1
            self.text_len -= 1
        elif key is Key.LEFT and self._cursor_index > 0:
            self._cursor_index -= 1
        elif key is Key.RIGHT and self._cursor_index < self.text_len:
            self._cursor_index += 1
        elif (len(key.char) == 1
              and key.char.upper() in self._authorized_characters
              and self.text_len < self._max_characters):
            self.current_text = (self.current_text[:self._cursor_index]
                                + key.char
                                + self.current_text[self._cursor_index:])
            self._cursor_index += 1
            self.text_len += 1

    def draw(self) -> None:
        if self._draw_frame:
            self._draw_bar()
        self._draw_text()
        self._draw_cursor()

    def _draw_bar(self) -> None:
        self._window.draw_rounded_rect(self.x, self.y, self.w, self.h, 20, BLACK)
        self._window.draw_rounded_rect_outline(self.x, self.y, self.w, self.h, 20, WHITE)

    def _draw_text(self) -> None:
        self._window.text_centered_in_rect(self.current_text, self.x, self.y, self.w, self.h, self.h // 2, WHITE)

    def _draw_cursor(self) -> None:
        now = time.monotonic()
        if now - self._last_blink > self._cursor_blink:
            self._cursor_printed = not self._cursor_printed
            self._last_blink = now

        if not self._cursor_printed:
            return
