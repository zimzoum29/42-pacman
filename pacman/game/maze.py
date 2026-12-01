"""Maze generation, cells and directions."""

from dataclasses import dataclass
from enum import Enum
from functools import cached_property
from mazegenerator import MazeGenerator

NORTH_BIT = 1
EAST_BIT = 2
SOUTH_BIT = 4
WEST_BIT = 8


class MazeError(Exception):
    """The maze generator package failed or returned an unusable maze."""


class Direction(Enum):
    """Movement directions, as (dx, dy) offsets with y pointing down."""

    UP = (0, -1)
    RIGHT = (1, 0)
    DOWN = (0, 1)
    LEFT = (-1, 0)

    @property
    def dx(self) -> int:
        """Return the horizontal offset of the direction.

        Returns:
            The offset in cells: -1, 0 or 1.
        """
        return self.value[0]

    @property
    def dy(self) -> int:
        """Return the vertical offset of the direction.

        Returns:
            The offset in cells: -1, 0 or 1.
        """
        return self.value[1]

    @property
    def opposite(self) -> "Direction":
        """Return the opposite direction.

        Returns:
            The direction with both offsets negated.
        """
        return Direction((-self.dx, -self.dy))


@dataclass
class Cell:
    """Maze cell with its walls and contents.

    Attributes:
        north: Whether there is a wall to the north.
        east: Whether there is a wall to the east.
        south: Whether there is a wall to the south.
        west: Whether there is a wall to the west.
        pacgum: Whether the cell contains a pacgum.
        super_pacgum: Whether the cell contains a super pacgum.
    """

    north: bool
    east: bool
    south: bool
    west: bool
    pacgum: bool = False
    super_pacgum: bool = False

    @classmethod
    def from_value(cls, value: int) -> "Cell":
        """Create a cell from its encoded walls.

        Args:
            value: Bit mask in which each set bit represents a wall.

        Returns:
            The cell, without any pacgum.
        """
        return cls(
            north=bool(value & NORTH_BIT),
            east=bool(value & EAST_BIT),
            south=bool(value & SOUTH_BIT),
            west=bool(value & WEST_BIT),
        )

    @cached_property
    def is_closed(self) -> bool:
        """Tell whether the cell has walls on all four sides.

        Returns:
            True if the cell is closed.
        """
        return self.north and self.east and self.south and self.west

    @cached_property
    def is_intersection(self) -> bool:
        """Tell whether the cell is open both vertically and horizontally.

        This includes corners, where a change of direction is required.

        Returns:
            True if the cell has an opening on each axis.
        """
        return ((not self.north or not self.south)
                and (not self.east or not self.west))

    @cached_property
    def is_dead_end(self) -> bool:
        """Tell whether the cell has exactly three walls.

        Returns:
            True if the cell is a dead end.
        """
        return (True if sum([self.north, self.east,
                             self.south, self.west]) == 3 else False)

    def has_wall(self, direction: Direction) -> bool:
        """Tell whether there is a wall in a direction.

        Args:
            direction: Side of the cell to check.

        Returns:
            True if there is a wall on that side.
        """
        walls = {
            Direction.UP: self.north,
            Direction.RIGHT: self.east,
            Direction.DOWN: self.south,
            Direction.LEFT: self.west,
        }
        return walls[direction]


class Map:
    """Level maze with its pacgums.

    Attributes:
        width: Number of columns.
        height: Number of rows.
        cells: Grid of cells, indexed as cells[y][x].
    """

    def __init__(self, width: int, height: int, seed: int) -> None:
        """Generate a maze and place its pacgums.

        Args:
            width: Requested number of columns.
            height: Requested number of rows.
            seed: Seed passed to the maze generator.

        Raises:
            MazeError: If the generator fails or returns an invalid maze.
        """
        try:
            maze = MazeGenerator(size=(width, height), perfect=False,
                                 seed=seed).maze
        except Exception as e:
            raise MazeError(f"maze generation failed: {e!r}") from e
        if (not isinstance(maze, list) or not maze
                or not all(isinstance(row, list) and row for row in maze)
                or len({len(row) for row in maze}) != 1
                or not all(isinstance(v, int) and 0 <= v <= 15
                           for row in maze for v in row)):
            raise MazeError("maze generation failed: the generator returned"
                            " an invalid maze")
        self.width: int = len(maze[0])
        self.height: int = len(maze)
        self.cells: list[list[Cell]] = [
            [Cell.from_value(value) for value in row] for row in maze
        ]
        self._place_pacgums()

    def corners(self) -> list[tuple[int, int]]:
        """Return the positions of the corner cells.

        Returns:
            The top-left, top-right, bottom-left and bottom-right positions.
        """
        right, bottom = self.width - 1, self.height - 1
        return [(0, 0), (right, 0), (0, bottom), (right, bottom)]

    def spawn_cell(self) -> tuple[int, int]:
        """Find the open cell closest to the center of the maze.

        Ties are resolved by choosing the topmost, then leftmost cell.

        Returns:
            The (x, y) position of the cell.
        """
        cx, cy = self.width // 2, self.height // 2
        open_cells = []
        for y in range(self.height):
            for x in range(self.width):
                if not self.cells[y][x].is_closed:
                    open_cells.append((x, y))
        return min(open_cells,
                   key=lambda pos: (abs(pos[0] - cx) + abs(pos[1] - cy),
                                    pos[1], pos[0]))

    def _place_pacgums(self) -> None:
        """Place super pacgums in the corners and pacgums in other open cells.

        The spawn cell is left without a pacgum.
        """
        for row in self.cells:
            for cell in row:
                cell.pacgum = not cell.is_closed
        for x, y in self.corners():
            self.cells[y][x].pacgum = False
            self.cells[y][x].super_pacgum = True
        sx, sy = self.spawn_cell()
        self.cells[sy][sx].pacgum = False

    def count_pacgums(self) -> int:
        """Count the cells containing a pacgum or a super pacgum.

        Returns:
            The number of cells left to clear.
        """
        return sum(cell.pacgum or cell.super_pacgum
                   for row in self.cells for cell in row)

    def can_move(self, x: int, y: int, direction: Direction) -> bool:
        """Tell whether a move stays in the maze and crosses no wall.

        Args:
            x: Column of the starting cell.
            y: Row of the starting cell.
            direction: Direction of the move.

        Returns:
            True if the move is possible.
        """
        if self.cells[y][x].has_wall(direction):
            return False
        nx, ny = x + direction.dx, y + direction.dy
        return 0 <= nx < self.width and 0 <= ny < self.height
