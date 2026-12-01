"""Pac-Man, the ghosts and their movement rules."""

import random
import math
from typing import Optional, Callable
from enum import Enum, auto
from abc import ABC, abstractmethod

from .maze import Direction, Map


class Entity(ABC):
    """Base class for the entities moving from cell to cell.

    Attributes:
        x: Column of the cell being left, or occupied when stopped.
        y: Row of the cell being left, or occupied when stopped.
        speed: Speed in cells per second.
        direction: Current direction, or None when stopped.
        progress: Fraction of the way to the next cell.
    """

    def __init__(self, x: int, y: int, speed: float) -> None:
        """Initialize a stopped entity.

        Args:
            x: Starting column.
            y: Starting row.
            speed: Speed in cells per second.
        """
        self.x = x
        self.y = y
        self.speed = speed
        self.direction: Optional[Direction] = None
        self.progress = 0.0

    @property
    def position(self) -> tuple[float, float]:
        """Return the exact position, including progress between cells.

        Returns:
            The (x, y) position in cells.
        """
        if self.direction is None:
            return float(self.x), float(self.y)
        return (self.x + self.direction.dx * self.progress,
                self.y + self.direction.dy * self.progress)

    def place(self, x: int, y: int) -> None:
        """Move the entity directly to a cell and stop it.

        Args:
            x: Destination column.
            y: Destination row.
        """
        self.x, self.y = x, y
        self.direction = None
        self.progress = 0.0

    def update(self, dt: float, maze: Map) -> list[tuple[int, int]]:
        """Move the entity, choosing a direction at each cell reached.

        Args:
            dt: Elapsed time in seconds.
            maze: Maze in which the entity moves.

        Returns:
            The positions of the cells reached, in order.
        """
        reached: list[tuple[int, int]] = []
        if self.direction is None:
            self._choose_direction(maze)
        while self.direction is not None:
            self.progress += self.speed * dt
            if self.progress < 1.0:
                break
            dt = (self.progress - 1.0) / self.speed
            self.x += self.direction.dx
            self.y += self.direction.dy
            self.progress = 0.0
            reached.append((self.x, self.y))
            self._choose_direction(maze)
        return reached

    @abstractmethod
    def _choose_direction(self, maze: Map) -> None:
        """Update the direction when the entity is on a cell.

        Args:
            maze: Maze in which the entity moves.
        """


class Pacman(Entity):
    """Entity controlled by the player.

    Attributes:
        last_direction: Last recorded movement direction.
        wanted: Direction requested by the player, or None.
    """

    def __init__(self, x: int, y: int, speed: float) -> None:
        """Initialize Pac-Man, stopped and facing up.

        Args:
            x: Starting column.
            y: Starting row.
            speed: Speed in cells per second.
        """
        super().__init__(x, y, speed)
        self.last_direction = Direction.UP
        self.wanted: Optional[Direction] = None

    def place(self, x: int, y: int) -> None:
        """Move Pac-Man directly to a cell and clear the requested direction.

        Args:
            x: Destination column.
            y: Destination row.
        """
        super().place(x, y)
        self.wanted = None

    def update(self, dt: float, maze: Map) -> list[tuple[int, int]]:
        """Move Pac-Man, allowing it to turn back between two cells.

        Args:
            dt: Elapsed time in seconds.
            maze: Maze in which Pac-Man moves.

        Returns:
            The positions of the cells reached, in order.
        """
        if self.direction and self.direction != self.last_direction:
            self.last_direction = self.direction
        if (self.direction is not None and self.wanted is not None
                and self.wanted is self.direction.opposite
                and self.progress > 0.0):
            self.x += self.direction.dx
            self.y += self.direction.dy
            self.progress = 1.0 - self.progress
            self.direction = self.wanted
        return super().update(dt, maze)

    def _choose_direction(self, maze: Map) -> None:
        """Take the requested direction if possible, or stop at a wall.

        Args:
            maze: Maze in which Pac-Man moves.
        """
        if (self.wanted is not None
                and maze.can_move(self.x, self.y, self.wanted)):
            self.direction = self.wanted
        elif (self.direction is not None
              and not maze.can_move(self.x, self.y, self.direction)):
            self.direction = None


class GhostMode(Enum):
    """Ghost behavior modes."""

    CHASE = auto()
    SCATTER = auto()
    FRIGHTENED = auto()


class Ghost(Entity, ABC):
    """Base class for the ghosts.

    Attributes:
        name: Ghost name, also used to select its sprites.
        home: Starting position and scatter mode target.
        mode: Current behavior mode.
        direction_function: Method choosing the direction in this mode.
        respawn_time: Time before the ghost is active again, in seconds.
        frightened: Whether Pac-Man can eat the ghost.
        pacman: Pac-Man, used to choose targets.
    """

    def __init__(self,
                 name: str,
                 x: int,
                 y: int,
                 speed: float,
                 rng: random.Random,
                 pacman: Pacman,
                 ) -> None:
        """Initialize a ghost in chase mode on its home cell.

        Args:
            name: Ghost name.
            x: Home column.
            y: Home row.
            speed: Speed in cells per second.
            rng: Random generator used to choose the first direction.
            pacman: Pac-Man, used to choose targets.
        """
        super().__init__(x, y, speed)
        self.name = name
        self.home = (x, y)
        self.mode = GhostMode.CHASE
        self.direction_function: Callable[[Map], None] = self._chase
        self.respawn_time = 0.0
        self.frightened = False
        self._rng = rng
        self.pacman = pacman

    @property
    def is_active(self) -> bool:
        """Tell whether the ghost is in play rather than respawning.

        Returns:
            True if the respawn delay is over.
        """
        return self.respawn_time <= 0.0

    def go_home(self) -> None:
        """Move the ghost directly to its home cell and stop it."""
        self.place(*self.home)

    def set_mode(self, mode: GhostMode) -> None:
        """Change the behavior mode, turning back if it becomes frightened.

        Args:
            mode: New behavior mode.
        """
        if mode is self.mode:
            return
        if mode is GhostMode.FRIGHTENED:
            self._turn_back()
        self.mode = mode
        self.direction_function = {
            GhostMode.CHASE: self._chase,
            GhostMode.SCATTER: self._scatter,
            GhostMode.FRIGHTENED: self._frightened,
        }[mode]

    def _turn_back(self) -> None:
        """Reverse the direction if the ghost is between two cells."""
        if self.direction is None or self.progress == 0.0:
            return
        self.x += self.direction.dx
        self.y += self.direction.dy
        self.progress = 1.0 - self.progress
        self.direction = self.direction.opposite

    def _choose_direction(self, maze: Map) -> None:
        """Choose a direction according to the current cell.

        The choice is random when stopped, reversed in a dead end and made
        by the current mode at an intersection.

        Args:
            maze: Maze in which the ghost moves.
        """
        if self.direction is None:
            options = [d for d in Direction
                       if maze.can_move(self.x, self.y, d)]
            self.direction = self._rng.choice(options) if options else None

        elif maze.cells[self.y][self.x].is_dead_end:
            self.direction = self.direction.opposite

        elif maze.cells[self.y][self.x].is_intersection:
            self.direction_function(maze)

    @abstractmethod
    def _chase(self, maze: Map) -> None:
        """Choose a direction in chase mode.

        Args:
            maze: Maze in which the ghost moves.
        """

    def _scatter(self, maze: Map) -> None:
        """Head towards the home cell.

        Args:
            maze: Maze in which the ghost moves.
        """
        self._head_towards_position(maze, self.home)

    def _frightened(self, maze: Map) -> None:
        """Move away from Pac-Man.

        Args:
            maze: Maze in which the ghost moves.
        """
        self._head_towards_position(maze, self.pacman.position, flee=True)

    def _head_towards_position(self,
                               maze: Map,
                               position: tuple[int | float, int | float],
                               flee: bool = False) -> None:
        """Choose the direction leading closest to or farthest from a target.

        Turning back is not allowed. Nothing changes if the ghost is stopped.

        Args:
            maze: Maze in which the ghost moves.
            position: Target (x, y) position, in cells.
            flee: Whether to move away from the target.
        """
        if self.direction:
            options = [d for d in Direction if maze.can_move(self.x, self.y, d)
                       and d is not self.direction.opposite]

            distances = [
                self._distance((self.position[0] + option.dx,
                                self.position[1] + option.dy), position)
                for option in options
            ]

            best = max(distances) if flee else min(distances)
            self.direction = options[distances.index(best)]

    @staticmethod
    def _distance(a: tuple[int | float, int | float],
                  b: tuple[int | float, int | float]) -> int | float:
        """Compute the Euclidean distance between two positions.

        Args:
            a: First (x, y) position.
            b: Second (x, y) position.

        Returns:
            The distance in cells.
        """
        x_a, y_a = a
        x_b, y_b = b
        return math.sqrt((x_b - x_a)**2 + (y_b - y_a)**2)


class Blinky(Ghost):
    """Ghost that targets Pac-Man directly."""

    def __init__(self,
                 x: int,
                 y: int,
                 speed: float,
                 rng: random.Random,
                 pacman: Pacman
                 ) -> None:
        """Initialize Blinky.

        Args:
            x: Home column.
            y: Home row.
            speed: Speed in cells per second.
            rng: Random generator used to choose the first direction.
            pacman: Pac-Man, used to choose targets.
        """
        super().__init__("blinky", x, y, speed, rng, pacman)

    def _chase(self, maze: Map) -> None:
        """Head towards Pac-Man.

        Args:
            maze: Maze in which Blinky moves.
        """
        self._head_towards_position(maze, self.pacman.position)


class Pinky(Ghost):
    """Ghost that targets a position ahead of Pac-Man."""

    def __init__(self,
                 x: int,
                 y: int,
                 speed: float,
                 rng: random.Random,
                 pacman: Pacman
                 ) -> None:
        """Initialize Pinky.

        Args:
            x: Home column.
            y: Home row.
            speed: Speed in cells per second.
            rng: Random generator used to choose the first direction.
            pacman: Pac-Man, used to choose targets.
        """
        super().__init__("pinky", x, y, speed, rng, pacman)

    def _chase(self, maze: Map) -> None:
        """Head towards the position four cells ahead of Pac-Man.

        Args:
            maze: Maze in which Pinky moves.
        """
        self._head_towards_position(
            maze, self._four_tiles_ahead_pacman(self.pacman)
        )

    @staticmethod
    def _four_tiles_ahead_pacman(pacman: Pacman) -> tuple[int, int]:
        """Compute the position four cells ahead of Pac-Man.

        When Pac-Man faces up, the target is also shifted four cells left.

        Args:
            pacman: Pac-Man, whose position and direction are used.

        Returns:
            The target (x, y) position, possibly outside the maze.
        """
        if pacman.direction:
            c_direction = pacman.direction
        else:
            c_direction = pacman.last_direction

        match c_direction:
            case Direction.UP:
                return (pacman.x - 4, pacman.y - 4)
            case _:
                return (pacman.x + c_direction.value[0] * 4,
                        pacman.y + c_direction.value[1] * 4)


class Inky(Ghost):
    """Ghost whose target depends on both Pac-Man and Blinky.

    Attributes:
        blinky: Blinky, used to compute the target.
    """

    def __init__(self,
                 x: int,
                 y: int,
                 speed: float,
                 rng: random.Random,
                 pacman: Pacman,
                 blinky: Blinky
                 ) -> None:
        """Initialize Inky.

        Args:
            x: Home column.
            y: Home row.
            speed: Speed in cells per second.
            rng: Random generator used to choose the first direction.
            pacman: Pac-Man, used to choose targets.
            blinky: Blinky, used to compute the target.
        """
        self.blinky = blinky
        super().__init__("inky", x, y, speed, rng, pacman)

    def _chase(self, maze: Map) -> None:
        """Head towards Blinky's reflection across a point ahead of Pac-Man.

        The point is two cells ahead of Pac-Man.

        Args:
            maze: Maze in which Inky moves.
        """
        plus_two = self._two_tiles_ahead_pacman(self.pacman)
        v_blinky = (
            plus_two[0] - self.blinky.x,
            plus_two[1] - self.blinky.y
        )
        to_target = (
            plus_two[0] + v_blinky[0],
            plus_two[1] + v_blinky[1]
        )
        self._head_towards_position(maze, to_target)

    @staticmethod
    def _two_tiles_ahead_pacman(pacman: Pacman) -> tuple[int, int]:
        """Compute the position two cells ahead of Pac-Man.

        Args:
            pacman: Pac-Man, whose position and direction are used.

        Returns:
            The (x, y) position, possibly outside the maze.
        """
        if pacman.direction:
            c_direction = pacman.direction
        else:
            c_direction = pacman.last_direction

        return (pacman.x + c_direction.value[0] * 2,
                pacman.y + c_direction.value[1] * 2)


class Clyde(Ghost):
    """Ghost that chases Pac-Man from afar but retreats when close."""

    def __init__(self,
                 x: int,
                 y: int,
                 speed: float,
                 rng: random.Random,
                 pacman: Pacman
                 ) -> None:
        """Initialize Clyde.

        Args:
            x: Home column.
            y: Home row.
            speed: Speed in cells per second.
            rng: Random generator used to choose the first direction.
            pacman: Pac-Man, used to choose targets.
        """
        super().__init__("clyde", x, y, speed, rng, pacman)

    def _chase(self, maze: Map) -> None:
        """Chase Pac-Man beyond eight cells, otherwise head home.

        Args:
            maze: Maze in which Clyde moves.
        """
        if self._distance(self.position, self.pacman.position) > 8.0:
            self._head_towards_position(maze, self.pacman.position)
        else:
            self._scatter(maze)
