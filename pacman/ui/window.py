import pygame
import os
import math
from enum import Enum, auto, IntEnum
from pathlib import Path

Color = tuple[int, int, int]

BLACK: Color = (0, 0, 0)
WHITE: Color = (255, 255, 255)
YELLOW: Color = (255, 210, 0)
CYAN: Color = (0, 255, 255)
BLUE: Color = (0, 0, 255)
DARK_BLUE: Color = (10, 10, 90)
RED: Color = (255, 0, 0)
PINK: Color = (255, 128, 233)
ORANGE: Color = (255, 128, 0)
TRANSPARENT: Color = (255, 0, 255)

SCREEN_MARGIN = 80
MIN_HEIGHT = 480
WINDOW_WIDTH = 1800
WINDOW_HEIGHT = 1000

class WindowError(Exception):
    ...


_CUSTOM = {"QUIT": -1}
_RENAMES = {"RETURN": "ENTER"}
_OVERRIDES = {"PAUSE": pygame.K_p}


def _build_members() -> dict[str, int]:
    members: dict[str, int] = {}
    for attr in dir(pygame):
        if not attr.startswith("K_"):
            continue
        name = attr[2:].upper()#Possible remove ?
        if name.isdigit():
            name = f"DIGIT_{name}"#!!
        name = _RENAMES.get(name, name)
        members[name] = getattr(pygame, attr)
    members.update(_OVERRIDES)
    members.update(_CUSTOM)
    return members


class _KeyBase(IntEnum):
    @property
    def char(self) -> str:
        """Default (unshifted) character for this key, '' if it has none."""
        name = pygame.key.name(self.value)
        if name == "space":
            return " "
        return name if len(name) == 1 else ""


Key = _KeyBase("Key", _build_members())


class Window:

    def __init__(self, title: str = "Pac-Man"):
        try:
            pygame.init()
            pygame.font.init()
            self.width = WINDOW_WIDTH
            self.height = WINDOW_HEIGHT
            self._center_on_screen()
            try:
                self._surface = pygame.display.set_mode(
                    (self.width, self.height), pygame.SCALED, vsync=1)
            except pygame.error:
                self._surface = pygame.display.set_mode((self.width, self.height))
            pygame.display.set_caption(title)
        except pygame.error as exc:
            raise WindowError(f"cannot open window: {exc}") from exc
        self._fonts: dict[int, pygame.font.Font] = {}
        self._images: dict[str, pygame.Surface] = {}

    def _center_on_screen(self):
        info = pygame.display.Info()
        x = max((info.current_w - self.width) // 2, 0)
        y = max((info.current_h - self.height) // 2, 0)
        os.environ["SDL_VIDEO_WINDOW_POS"] = f"{x},{y}"

    def load_image(self, path: str | Path) -> pygame.Surface | None:
        key = str(path)
        if key in self._images:
            return self._images[key]

        try:
            raw = pygame.image.load(path)

            if raw.get_bytesize() != 4:
                image = raw.convert_alpha()
                self._images[key] = image
                return image

            w, h = raw.get_width(), raw.get_height()
            src_view = raw.get_view("0")
            src_buf = memoryview(src_view)
            src_pitch = raw.get_pitch()

            if min(src_buf[3::4]) >= 180:
                del src_buf
                del src_view
                image = raw.convert_alpha()
                self._images[key] = image
                return image

            image = self.new_image(w, h, TRANSPARENT)
            image.set_colorkey(TRANSPARENT)

            dst_view = image.get_view("0")
            dst_buf = memoryview(dst_view)
            dst_pitch = image.get_pitch()
            dst_bpp = image.get_bytesize()

            if dst_bpp == 4:
                for y in range(h):
                    s_row = y * src_pitch
                    d_row = y * dst_pitch
                    for x in range(w):
                        ox = x << 2
                        if src_buf[s_row + ox + 3] >= 180:
                            dst_buf[d_row + ox] = src_buf[s_row + ox + 2]
                            dst_buf[d_row + ox + 1] = src_buf[s_row + ox + 1]
                            dst_buf[d_row + ox + 2] = src_buf[s_row + ox]
            else:
                get_pixel = raw.get_at
                put_pixel = image.set_at
                for y in range(h):
                    s_row = y * src_pitch
                    for x in range(w):
                        if src_buf[s_row + (x << 2) + 3] >= 180:
                            put_pixel((x, y), get_pixel((x, y)))

            del dst_buf
            del dst_view
            del src_buf
            del src_view

            self._images[key] = image
            return image
        except (pygame.error, FileNotFoundError) as exc:
            print(f"warning: cannot load '{path}' ({exc})")
            return None

    def keys(self):
        pressed: list[Key] = []
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pressed.append(Key.QUIT)
            elif event.type == pygame.KEYDOWN:
                try:
                    key = Key(event.key)
                except ValueError:
                    continue
                pressed.append(key)
        return pressed

    def ratio_y(self, ratio: float):
        return int(self.height * ratio)

    def font_size(self, divisor: int):
        return max(self.height // divisor, 12)

    def fill(self, color: Color = BLACK):
        self._surface.fill(color)

    def blit_centered(self, image: pygame.Surface):
        x = (self.width - image.get_width()) // 2
        y = (self.height - image.get_height()) // 2
        self._surface.blit(image, (x, y))

    def text_centered(self, text: str, y: int, size: int, color: Color):
        surface = self._font(size).render(text, False, color)
        x = (self.width - surface.get_width()) // 2
        self._surface.blit(surface, (x, y))

    def present(self):
        pygame.display.flip()

    def close(self):
        pygame.quit()

    def _font(self, size: int):
        if size not in self._fonts:
            self._fonts[size] = pygame.font.Font(None, size)
        return self._fonts[size]

    def blit(self, image: pygame.Surface, x: int, y: int):
        self._surface.blit(image, (x, y))

    def blit_centered_x(self, image: pygame.Surface, y: int):
        x = (self.width - image.get_width()) // 2
        self.blit(image, x, y)

    def new_image(self, width: int, height: int, color: Color = BLACK) -> pygame.Surface:
        image = pygame.Surface((width, height))
        image.fill(color)
        if color == TRANSPARENT:
            image.set_colorkey(TRANSPARENT)
        return image

    def pixel_put(self, x: int, y: int, color: Color, surface: pygame.Surface | None = None) -> None:
        target = self._surface if surface is None else surface
        if 0 <= x < target.get_width() and 0 <= y < target.get_height():
            target.set_at((x, y), color)

    def draw_rect(self, x: int, y: int, w: int, h: int, color: Color, surface: pygame.Surface | None = None) -> None:
        target = self._surface if surface is None else surface
        x0 = max(x, 0)
        y0 = max(y, 0)
        x1 = min(x + w, target.get_width())
        y1 = min(y + h, target.get_height())
        for py in range(y0, y1):
            for px in range(x0, x1):
                target.set_at((px, py), color)

    def draw_rounded_rect(
        self, x: int, y: int, w: int, h: int, radius: int, color: Color, surface: pygame.Surface | None = None
    ) -> None:
        if w <= 0 or h <= 0:
            return

        r = max(0, min(radius, w // 2, h // 2))

        if r == 0:
            self.draw_rect(x, y, w, h, color, surface)
            return

        self.draw_rect(x + r, y, w - 2 * r, h, color, surface)

        self.draw_rect(x, y + r, r, h - 2 * r, color, surface)
        self.draw_rect(x + w - r, y + r, r, h - 2 * r, color, surface)

        tl_cx, tl_cy = x + r, y + r
        tr_cx, tr_cy = x + w - r - 1, y + r
        bl_cx, bl_cy = x + r, y + h - r - 1
        br_cx, br_cy = x + w - r - 1, y + h - r - 1

        for dy in range(r + 1):
            dx_max = int(math.sqrt(r * r - dy * dy))
            for dx in range(dx_max + 1):
                self.pixel_put(tl_cx - dx, tl_cy - dy, color, surface)
                self.pixel_put(tr_cx + dx, tr_cy - dy, color, surface)
                self.pixel_put(bl_cx - dx, bl_cy + dy, color, surface)
                self.pixel_put(br_cx + dx, br_cy + dy, color, surface)

    def draw_rounded_rect_outline(
        self,
        x: int,
        y: int,
        w: int,
        h: int,
        radius: int,
        color: Color,
        thickness: int = 1,
        surface: pygame.Surface | None = None,
    ) -> None:
        if w <= 0 or h <= 0 or thickness <= 0:
            return

        r = max(0, min(radius, w // 2, h // 2))

        self.draw_rect(x + r, y, w - 2 * r, thickness, color, surface)
        self.draw_rect(x + r, y + h - thickness, w - 2 * r, thickness, color, surface)
        self.draw_rect(x, y + r, thickness, h - 2 * r, color, surface)
        self.draw_rect(x + w - thickness, y + r, thickness, h - 2 * r, color, surface)

        if r == 0:
            return

        tl_cx, tl_cy = x + r, y + r
        tr_cx, tr_cy = x + w - r - 1, y + r
        bl_cx, bl_cy = x + r, y + h - r - 1
        br_cx, br_cy = x + w - r - 1, y + h - r - 1

        for curr_r in range(r, r - thickness, -1):
            if curr_r < 0:
                break
            cx_off = 0
            cy_off = curr_r
            d = 1 - curr_r
            while cx_off <= cy_off:
                self.pixel_put(tl_cx - cx_off, tl_cy - cy_off, color, surface)
                self.pixel_put(tl_cx - cy_off, tl_cy - cx_off, color, surface)
                self.pixel_put(tr_cx + cx_off, tr_cy - cy_off, color, surface)
                self.pixel_put(tr_cx + cy_off, tr_cy - cx_off, color, surface)
                self.pixel_put(bl_cx - cx_off, bl_cy + cy_off, color, surface)
                self.pixel_put(bl_cx - cy_off, bl_cy + cx_off, color, surface)
                self.pixel_put(br_cx + cx_off, br_cy + cy_off, color, surface)
                self.pixel_put(br_cx + cy_off, br_cy + cx_off, color, surface)

                cx_off += 1
                if d < 0:
                    d += 2 * cx_off + 1
                else:
                    cy_off -= 1
                    d += 2 * (cx_off - cy_off) + 1

    def text_at(self, text: str, x: int, y: int, size: int, color: Color):
        surface = self._font(size).render(text, False, color)
        self._surface.blit(surface, (x, y))

    def text_centered_in_rect(
            self,
            text: str,
            rect_x: int,
            rect_y: int,
            rect_w: int,
            rect_h: int,
            size: int,
            color: Color,
            ) -> None:
        surface = self._font(size).render(text, False, color)
        x = rect_x + (rect_w - surface.get_width()) // 2
        y = rect_y + (rect_h - surface.get_height()) // 2
        self._surface.blit(surface, (x, y))

    def create_dither_overlay(self, color: Color = (20, 20, 20)) -> pygame.Surface:
        overlay = self.new_image(self.width, self.height, TRANSPARENT)
        overlay.set_colorkey(TRANSPARENT)

        view = overlay.get_view("0")
        buf = memoryview(view)
        pitch = overlay.get_pitch()
        bpp = overlay.get_bytesize()

        if bpp == 4:
            b, g, r = color[2], color[1], color[0]
            row_even = bytearray(buf[:pitch])
            row_odd = bytearray(buf[:pitch])
            for x in range(0, self.width, 2):
                ox = x << 2
                row_even[ox: ox + 3] = bytes((b, g, r))
            for x in range(1, self.width, 2):
                ox = x << 2
                row_odd[ox: ox + 3] = bytes((b, g, r))

            for y in range(self.height):
                start = y * pitch
                buf[start: start + pitch] = row_even if (y % 2 == 0) else row_odd

        else:
            put_pixel = overlay.set_at
            for y in range(self.height):
                start_x = y & 1
                for x in range(start_x, self.width, 2):
                    put_pixel((x, y), color)

        del buf
        del view
        return overlay

    def draw_slanted_badge(
        self,
        x: int,
        y: int,
        w: int,
        h: int,
        radius: int,
        slant: int,
        color: Color,
        surface: pygame.Surface | None = None,
    ) -> None:
        if w <= 0 or h <= 0:
            return

        target = self._surface if surface is None else surface
        tw, th = target.get_width(), target.get_height()

        r = max(0, min(radius, w // 2, h // 2))
        s = max(0, min(slant, w - r))

        for dy in range(h):
            py = y + dy
            if py < 0 or py >= th:
                continue

            if dy < r:
                cy_off = r - dy
                x_start = x + r - int(math.sqrt(r * r - cy_off * cy_off))
            elif dy >= h - r:
                cy_off = dy - (h - r - 1)
                x_start = x + r - int(math.sqrt(r * r - cy_off * cy_off))
            else:
                x_start = x

            t = dy / (h - 1) if h > 1 else 0.0
            x_end = x + w - int(round(s * t))

            px0 = max(x_start, 0)
            px1 = min(x_end, tw)
            for px in range(px0, px1):
                target.set_at((px, py), color)

    def blit_text_images(self, images: dict[str, pygame.Surface | None], text: str, center_x: int, top: int, gap: int = 2) -> None:
        surfaces = [images.get(char) for char in text]
        if any(surface is None for surface in surfaces):
            return
        total = (sum(s.get_width() for s in surfaces)
                 + gap * (len(surfaces) - 1))
        x = center_x - total // 2
        for surface in surfaces:
            self._surface.blit(surface, (x, top))
            x += surface.get_width() + gap

    def _get_transparent_row(self, width: int, bpp: int) -> memoryview:
        """Met en cache une ligne de pixels TRANSPARENT pour éviter toute allocation par frame."""
        needed = width * bpp
        row = getattr(self, "_transparent_row", None)
        if row is None or len(row) < needed:
            tmp = pygame.Surface((1, 1))
            tmp.set_at((0, 0), TRANSPARENT)
            view = tmp.get_view("0")
            px = bytes(memoryview(view)[:bpp])
            del view
            self._transparent_row = memoryview(px * width)
        return self._transparent_row

    def draw_fog(
        self,
        map_x: int,
        map_y: int,
        width: int,
        height: int,
        color: Color,
        x: int,
        y: int,
        radius: int,
        surface: pygame.Surface | None = None,
    ) -> None:
        """
        Dessine un rectangle opaque de couleur `color` placé en (map_x, map_y)
        avec un trou circulaire transparent centré en (x, y) de rayon `radius`.
        (x, y) sont en coordonnées fenêtre (même repère que map_x, map_y).
        """
        if width <= 0 or height <= 0:
            return

        fog = getattr(self, "_fog_surface", None)
        if fog is None or fog.get_width() != width or fog.get_height() != height:
            fog = self.new_image(width, height, color)
            fog.set_colorkey(TRANSPARENT)
            self._fog_surface = fog
        else:
            fog.fill(color)

        cx = int(x - map_x)
        cy = int(y - map_y)
        r = int(radius)

        if r > 0:
            y0 = max(0, cy - r)
            y1 = min(height, cy + r + 1)
            if y0 < y1:
                bpp = fog.get_bytesize()
                pitch = fog.get_pitch()
                trans_mv = self._get_transparent_row(min(width, 2 * r + 1), bpp)

                dst_view = fog.get_view("0")
                dst_buf = memoryview(dst_view)
                r2 = r * r

                for py in range(y0, y1):
                    dy = py - cy
                    dx_max = math.isqrt(r2 - dy * dy)
                    px0 = max(0, cx - dx_max)
                    px1 = min(width, cx + dx_max + 1)
                    if px0 < px1:
                        n_bytes = (px1 - px0) * bpp
                        start = py * pitch + px0 * bpp
                        dst_buf[start:start + n_bytes] = trans_mv[:n_bytes]

                del dst_buf
                del dst_view

        target = self._surface if surface is None else surface
        target.blit(fog, (map_x, map_y))
