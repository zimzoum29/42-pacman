import pygame

from ..button import Action
from ...highscores import Entry
from ..window import TRANSPARENT, WHITE, YELLOW, BLUE, DARK_BLUE, Color, Key, Window
from ...path import ASSET_DIR

BACKGROUND_PATH = ASSET_DIR / "leaderboard_bg.png"

RESULT_WIN_PATH = ASSET_DIR / "result_win.png"
RESULT_LOSE_PATH = ASSET_DIR / "result_lose.png"

TITLE = "LEADERBOARD"
TITLE_Y = 0.10

TITLE_FONT_SIZE = 100
ROW_FONT_SIZE = 50
FIRST_ROW_Y = 0.20
ROW_SPACING = 0.07

MAX_ROWS = 10

WIN_COLOR: Color = (80, 230, 120)
LOSE_COLOR: Color = (255, 90, 90)
LEVEL_COL_X = 450
RESULT_COL_X = 590
COL_W = 140


class LeaderboardScreen:

    def __init__(self, window: Window, scores: dict[str, Entry]) -> None:
        self._window = window
        self._background = window.load_image(BACKGROUND_PATH)
        self._rows = sorted(scores.items(), key=lambda row: row[1].score, reverse=True)[:MAX_ROWS]
        self._row_bg_image = None
        self._result_win = window.load_image(RESULT_WIN_PATH)
        self._result_lose = window.load_image(RESULT_LOSE_PATH)
        self._rank_imgs = [window.load_image(ASSET_DIR / f"rank_{i}.png")
                    for i in range(1, MAX_ROWS + 1)]
        self._level_imgs = (
            [window.load_image(ASSET_DIR / "lvl_unknown.png")]
            + [window.load_image(ASSET_DIR / f"lvl_{i}.png")
               for i in range(1, 10 + 1)]
        )

    def update(self, keys: list[Key]) -> None | Action:
        for key in keys:
            if key is Key.QUIT:
                return Action.QUIT
            if key in (Key.ESCAPE, Key.ENTER):
                return Action.HOME
        return None

    def draw(self) -> None:
        self._draw_background()
        self._draw_rows()

    def _draw_background(self) -> None:
        self._window.fill()
        if self._background is not None:
            self._window.blit_centered(self._background)

    def _draw_rows(self) -> None:
        size = ROW_FONT_SIZE
        y = self._window.ratio_y(FIRST_ROW_Y)
        if not self._rows:
            self._window.text_centered("NO SCORE YET", y, size, YELLOW)
            return
        rect_w = 1000
        rect_h = int(size * 1.2)
        rect_y_offset = int((rect_h - size) * 1.5)
        padding = 6
        inner_h = rect_h - (padding * 2)
        rank_rect_w = int(inner_h * 1.6)
        score_rect_w = 260
        name_margin_left = 25
        row_bg = self._get_row_bg_image(size)
        step = self._window.ratio_y(ROW_SPACING)
        for rank, (name, entry) in enumerate(self._rows, start=1):
            rect_x = (self._window.width - rect_w) // 2
            rect_y = y - rect_y_offset
            self._window.blit(row_bg, rect_x, rect_y)
            rank_rect_x = rect_x + 1
            rank_img = self._rank_imgs[rank - 1]
            if rank_img is not None:
                img_x = rank_rect_x + (rank_rect_w - rank_img.get_width()) // 2
                img_y = rect_y + (rect_h - rank_img.get_height()) // 2
                self._window.blit(rank_img, img_x, img_y)
            name_x = rank_rect_x + rank_rect_w + name_margin_left + 5
            self._window.text_at(name.upper(), name_x, y + 1, size, WHITE)
            index = entry.level if 0 <= entry.level <= 10 else 0
            level_img = self._level_imgs[index]
            if level_img is not None:
                img_x = (rect_x + LEVEL_COL_X
                         + (COL_W - level_img.get_width()) // 2)
                img_y = rect_y + (rect_h - level_img.get_height()) // 2
                self._window.blit(level_img, img_x, img_y)
            badge = self._result_win if entry.won else self._result_lose
            if entry.level and badge is not None:
                badge_x = (rect_x + RESULT_COL_X + (COL_W - badge.get_width()) // 2)
                badge_y = rect_y + (rect_h - badge.get_height()) // 2
                self._window.blit(badge, badge_x, badge_y)
            score_rect_x = rect_x + rect_w - padding - score_rect_w
            score_rect_y = rect_y + 2
            self._window.text_centered_in_rect(f"{entry.score} pts", score_rect_x, score_rect_y + 2, score_rect_w, rect_h, size, YELLOW)
            y += step

    def _get_row_bg_image(self, size: int) -> pygame.Surface:
        if getattr(self, "_row_bg_image", None) is not None:
            return self._row_bg_image
        rect_w = 1000
        rect_h = int(size * 1.2)
        rect_radius = 12
        padding = 6
        inner_h = rect_h - (padding * 2)
        inner_radius = max(4, rect_radius - padding)
        rank_rect_w = int(inner_h * 2)
        score_rect_w = 260
        bg_img = self._window.new_image(rect_w, rect_h, TRANSPARENT)
        self._window.draw_rounded_rect(0, 0, rect_w, rect_h, rect_radius, BLUE, surface=bg_img)
        slant_w = 20
        self._window.draw_slanted_badge(0, 0, rank_rect_w, rect_h, rect_radius, slant_w, DARK_BLUE, surface=bg_img)
        score_local_x = rect_w - padding - score_rect_w
        self._window.draw_rounded_rect(score_local_x, padding, score_rect_w, inner_h, inner_radius, DARK_BLUE, surface=bg_img)
        self._row_bg_image = bg_img
        return self._row_bg_image
