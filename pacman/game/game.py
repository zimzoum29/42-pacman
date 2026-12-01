"""Game rules, level progression and cheats."""

import random
from enum import Enum, auto

from ..config import MAX_LIVES, Config
from .entities import Ghost, Blinky, Inky, Pinky, Clyde, GhostMode, Pacman
from .maze import Direction, Map

MAP_WIDTH = 12
MAP_HEIGHT = 12
LEVEL_COUNT = 10
RANDOM_SEED = 0

PACMAN_SPEED = 5.0
GHOST_SPEED = 3.0
FAST_FACTOR = 2.0

CHASE_DURATION = 10.0
SCATTER_DURATION = 5.0
FRIGHTENED_DURATION = 8.0
GHOST_RESPAWN_DELAY = 5.0
HIT_DISTANCE = 0.42

COUNTDOWN_DURATION = 4.0
GO_DURATION = 0.7


class Status(Enum):
    """Possible states of a game."""

    PLAYING = auto()
    PAUSE = auto()
    GAME_OVER = auto()
    VICTORY = auto()


class Game:
    """State and rules of a game, independent of its display."""

    def __init__(self, config: Config) -> None:
        """Start a new game at the first level.

        Args:
            config: Game configuration.
        """
        self.config = config
        self.score = 0
        self.lives = config.lives
        self.status = Status.PLAYING
        self.current_mode = GhostMode.CHASE
        self.mode_timer = CHASE_DURATION
        self._rng = random.Random()
        self._start_level(1)
        self._init_cheat_variables()

    def _init_cheat_variables(self) -> None:
        """Initialize the cheat options as disabled."""
        self.cheat = False
        self.player_immortality: bool = False
        self.ghosts_frozen = False
        self.fast = False

    def disable_cheat(self) -> None:
        """Leave cheat mode and disable its toggleable options."""
        self.cheat = False
        self.player_immortality = False
        self.ghosts_frozen = False
        self.fast = False

    def toggle_immortality(self) -> None:
        """Toggle immortality, which also stops the level timer."""
        self.player_immortality = not self.player_immortality

    def toggle_ghost_freeze(self) -> None:
        """Toggle whether the ghosts are frozen."""
        self.ghosts_frozen = not self.ghosts_frozen

    def toggle_fast(self) -> None:
        """Toggle Pac-Man's speed boost."""
        self.fast = not self.fast

    def add_life(self) -> None:
        """Add a life, up to MAX_LIVES."""
        if self.lives < MAX_LIVES:
            self.lives += 1

    def skip_level(self) -> None:
        """Complete the current level if the game is being played."""
        if self.status is Status.PLAYING:
            self._next_level()

    def _start_level(self, level: int) -> None:
        """Create a level and reset its entities and timers.

        Args:
            level: Level number, starting at 1.
        """
        self.level = level
        seed = self.config.seed if level == 1 else RANDOM_SEED
        self.map = Map(MAP_WIDTH, MAP_HEIGHT, seed)
        self.spawn = self.map.spawn_cell()
        self._init_entities()
        self.pacgums_left = self.map.count_pacgums()
        self.time_left = float(self.config.level_max_time)
        self.frightened_time = 0.0
        self._start_countdown()

    def _start_countdown(self) -> None:
        """Start the countdown shown before a level."""
        self.countdown = COUNTDOWN_DURATION
        self.go_time = 0.0

    def _init_entities(self) -> None:
        """Create Pac-Man on the spawn cell and the ghosts in the corners."""
        self.pacman = Pacman(*self.spawn, PACMAN_SPEED)
        pinky = Pinky(*self.map.corners()[0], GHOST_SPEED,
                      self._rng, self.pacman)
        blinky = Blinky(*self.map.corners()[1], GHOST_SPEED,
                        self._rng, self.pacman)
        clyde = Clyde(*self.map.corners()[2], GHOST_SPEED,
                      self._rng, self.pacman)
        inky = Inky(*self.map.corners()[3], GHOST_SPEED,
                    self._rng, self.pacman, blinky)
        self.ghosts: list[Ghost] = [pinky, blinky, clyde, inky]

    def _next_level(self) -> None:
        """Start the next level, or win the game after the last one."""
        if self.level >= LEVEL_COUNT:
            self.status = Status.VICTORY
        else:
            self._start_level(self.level + 1)

    def set_direction(self, direction: Direction) -> None:
        """Set the direction requested by the player.

        Args:
            direction: Direction Pac-Man should take when possible.
        """
        self.pacman.wanted = direction

    def switch_pause(self) -> None:
        """Pause or resume the game, unless it is over."""
        match self.status:
            case Status.PLAYING:
                self.status = Status.PAUSE
            case Status.PAUSE:
                self.status = Status.PLAYING

    def update(self, dt: float) -> None:
        """Advance the game if it is being played.

        Only the countdown advances until it is over.

        Args:
            dt: Elapsed time in seconds.
        """
        if self.status is not Status.PLAYING:
            return
        if self.countdown > 0.0:
            self.countdown = max(0.0, self.countdown - dt)
            if self.countdown == 0.0:
                self.go_time = GO_DURATION
            return
        self.go_time = max(0.0, self.go_time - dt)
        level = self.level
        self._check_collisions()
        self._move_pacman(dt)
        if self.level != level or self.status is not Status.PLAYING:
            return
        self._update_timers(dt)
        self._update_ghost_modes()
        self._move_ghosts(dt)

    def _move_pacman(self, dt: float) -> None:
        """Move Pac-Man and eat the pacgums on the cells reached.

        Movement stops if the level or the game status changes.

        Args:
            dt: Elapsed time in seconds.
        """
        factor = FAST_FACTOR if self.fast else 1.0
        self.pacman.speed = PACMAN_SPEED * factor
        level = self.level
        for x, y in self.pacman.update(dt, self.map):
            self._eat(x, y)
            if self.level != level or self.status is not Status.PLAYING:
                return

    def _eat(self, x: int, y: int) -> None:
        """Eat the contents of a cell and end the level if it is cleared.

        Args:
            x: Column of the cell.
            y: Row of the cell.
        """
        cell = self.map.cells[y][x]
        if cell.pacgum:
            cell.pacgum = False
            self.score += self.config.points_per_pacgum
            self.pacgums_left -= 1
        elif cell.super_pacgum:
            cell.super_pacgum = False
            self.score += self.config.points_per_super_pacgum
            self.pacgums_left -= 1
            self._frighten_ghosts()
        if self.pacgums_left == 0:
            self._next_level()

    def _frighten_ghosts(self) -> None:
        """Frighten the active ghosts and restart the frightened timer."""
        self.frightened_time = FRIGHTENED_DURATION
        for ghost in self.ghosts:
            if ghost.is_active:
                ghost.frightened = True

    def _calm_ghosts(self) -> None:
        """End the frightened state of all the ghosts."""
        self.frightened_time = 0.0
        for ghost in self.ghosts:
            ghost.frightened = False

    def _check_collisions(self) -> None:
        """Handle collisions between Pac-Man and the active ghosts.

        Frightened ghosts are eaten. Others cost a life, unless Pac-Man is
        immortal.
        """
        px, py = self.pacman.position
        for ghost in self.ghosts:
            if not ghost.is_active:
                continue
            gx, gy = ghost.position
            if abs(px - gx) < HIT_DISTANCE and abs(py - gy) < HIT_DISTANCE:
                if ghost.frightened:
                    self._eat_ghost(ghost)
                elif not self.player_immortality:
                    self.lose_life()
                    return

    def _eat_ghost(self, ghost: Ghost) -> None:
        """Add the points for a ghost and send it home to respawn.

        Args:
            ghost: Ghost that was eaten.
        """
        self.score += self.config.points_per_ghost
        ghost.go_home()
        ghost.respawn_time = GHOST_RESPAWN_DELAY
        ghost.frightened = False

    def _update_timers(self, dt: float) -> None:
        """Update the timers and remove a life when time runs out.

        The mode timer is paused while the frightened timer is running.

        Args:
            dt: Elapsed time in seconds.
        """
        if self.frightened_time > 0.0:
            self.frightened_time = max(0.0, self.frightened_time - dt)
            if self.frightened_time == 0.0:
                self._calm_ghosts()
        else:
            self.mode_timer = max(0.0, self.mode_timer - dt)
        for ghost in self.ghosts:
            if not ghost.is_active:
                ghost.respawn_time = max(0.0, ghost.respawn_time - dt)
        if not self.player_immortality:
            self.time_left -= dt
        if self.time_left <= 0:
            self.time_left = float(self.config.level_max_time)
            self.lose_life()

    def lose_life(self) -> None:
        """Remove a life, then reset the entities or end the game."""
        self.lives -= 1
        if self.lives <= 0:
            self.status = Status.GAME_OVER
            return
        self.pacman.place(*self.spawn)
        self._calm_ghosts()
        for ghost in self.ghosts:
            ghost.go_home()
            ghost.respawn_time = 0.0

    def _switch_mode(self) -> GhostMode:
        """Switch between chase and scatter modes and reset the mode timer.

        Returns:
            The new mode.
        """
        match self.current_mode:
            case GhostMode.CHASE:
                self.current_mode = GhostMode.SCATTER
                self.mode_timer = SCATTER_DURATION
                return GhostMode.SCATTER
            case _:
                self.current_mode = GhostMode.CHASE
                self.mode_timer = CHASE_DURATION
                return GhostMode.CHASE

    def _update_ghost_modes(self) -> None:
        """Update the shared mode if needed and apply each ghost's mode."""
        if self.mode_timer == 0.0:
            self._switch_mode()
        for ghost in self.ghosts:
            if ghost.frightened:
                ghost.set_mode(GhostMode.FRIGHTENED)
            else:
                ghost.set_mode(self.current_mode)

    def _move_ghosts(self, dt: float) -> None:
        """Move the active ghosts, unless they are frozen.

        Args:
            dt: Elapsed time in seconds.
        """
        if self.ghosts_frozen:
            return
        for ghost in self.ghosts:
            if ghost.is_active:
                ghost.update(dt, self.map)

    def abandon(self) -> None:
        """End the game if it is being played or paused."""
        if self.status in (Status.PLAYING, Status.PAUSE):
            self.status = Status.GAME_OVER
