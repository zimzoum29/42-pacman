*This project has been created as part of the 42 curriculum by tigondra, ayteyssi.*

# Pac-Man

## Description

This project is a remake of the arcade classic **Pac-Man**, written in Python with
[pygame-ce](https://pyga.me/). The goal of the project is to build a complete,
robust game on top of a maze generator written by another student (the *A-Maze-ing*
package): every level is a freshly generated maze.

The player guides Pac-Man through **10 levels**. In each level they eat every pacgum
before the timer runs out, while four ghosts chase them. Eating a super-pacgum turns
the tables for a few seconds: the ghosts become edible and run away.

**Features**

- 10 levels, each one a maze produced by the `mazegenerator` package. Level 1 uses the
  seed from the configuration file; the following levels are random.
- Four ghosts with distinct chase behaviours, inspired by the original game
  (Blinky, Pinky, Inky and Clyde). They alternate between chase and scatter mode,
  flee when frightened, and respawn in their corner after being eaten.
- Lives, score, time limit per level, game over and victory screens.
- A persistent **top 10 leaderboard** with player names.
- A pause menu, an instructions screen, and a "READY 3 2 1 GO" countdown at the start of each level.
- A **cheat mode** to help reviewers test the game quickly.
- Everything on screen is drawn from PNG assets (animated Pac-Man and ghosts).
- **Bonus: fog of war.** On levels 3, 6 and 9 the maze is dark, and only a circle
  around Pac-Man is visible.

## Instructions

### Play the packaged build (itch.io)

The game is published as a free, unlisted build on itch.io: **<https://zimzoum29.itch.io/42-pacman?secret=PoIckXpXZ6xNqydJWJ3ktN6C5M>**

1. Download the archive for your system (`pacman-darwin.zip` for macOS,
   `pacman-linux.zip` for Linux) and unzip it.
2. Run `pacman` (double-click, or `./pacman` in a terminal). No Python installation
   is needed.
3. macOS only: the app is not signed, so the first launch must be done with
   right-click → **Open** → **Open**, or with
   `xattr -dr com.apple.quarantine pacman` in a terminal.

The archive contains:

| File | Role |
|---|---|
| `pacman` | The game |
| `config.json` | Configuration of the packaged game, which can be edited (see [Configuration](#configuration)) |
| `README.md` | These instructions |

When it is launched without an argument, the packaged game reads the `config.json`
placed next to it; another file can be passed with `./pacman my_config.json`.
Highscores are saved in a `highscores/` folder created next to the executable.

The archive is built with [PyInstaller](https://pyinstaller.org/) by `make package`,
which creates `dist/pacman-<os>.zip` for the current system.

### Running from the sources

Requirements:

- Python **3.10 or later**
- [uv](https://docs.astral.sh/uv/)

Installation and execution:

```bash
make install    # creates the virtual environment and installs the dependencies
make run        # runs: uv run python3 pac-man.py config.json
```

Without `make`:

```bash
uv sync
uv run python3 pac-man.py config.json
```

The program takes **exactly one argument**: the path to a JSON configuration file
(only the packaged build may be started without one, see above).
Any problem (wrong number of arguments, missing or unreadable file, invalid JSON) is
reported with a clear error message, never with a Python traceback.

### Makefile targets

| Target | Action |
|---|---|
| `make install` | Install the project dependencies with uv |
| `make run` | Launch the game with `config.json` |
| `make debug` | Launch the game under `pdb` |
| `make clean` | Remove caches and build outputs (`__pycache__`, `.mypy_cache`, `build/`, `dist/`) |
| `make fclean` | `clean`, plus remove the virtual environment |
| `make lint` | `flake8` and `mypy` with the flags required by the subject |
| `make lint-strict` | `flake8` and `mypy --strict` |
| `make package` | Build the standalone game with PyInstaller and zip it in `dist/` |

### Controls

| Key | Action |
|---|---|
| Arrow keys | Move Pac-Man / navigate the menus |
| Enter | Confirm |
| Escape | Pause / resume in game, go back from a menu, or quit from the main menu |
| C | Toggle cheat mode (in game) |
| 1 to 5 | Cheats, when cheat mode is on |

Pac-Man remembers the last direction you pressed and takes it at the next possible
turn. An arrow next to him shows that buffered direction.

### Cheat mode

Press **C** during a game to open the cheat panel, then:

| Key | Cheat |
|---|---|
| 1 | Immortality (ghosts cannot kill you, and the level timer stops) |
| 2 | Freeze the ghosts |
| 3 | Double Pac-Man's speed |
| 4 | Add one life |
| 5 | Skip the current level |

Pressing **C** again turns cheat mode off and disables every active cheat.

## Configuration

The configuration file is standard JSON, with one addition: **lines starting with `#`
are comments** and are ignored (leading spaces allowed).

```json
# Pac-Man configuration
{
    "lives": 3,
    "points_per_pacgum": 10,
    "points_per_super_pacgum": 50,
    "points_per_ghost": 200,
    "seed": 42,
    "level_max_time": 120,
    "highscore_filename": "highscores.json"
}
```

| Key | Type | Default | Accepted values | Meaning |
|---|---|---|---|---|
| `lives` | int | `3` | 1 to 99 | Lives at the start of the game |
| `points_per_pacgum` | int | `10` | ≥ 1 | Points for a pacgum |
| `points_per_super_pacgum` | int | `50` | ≥ 1 | Points for a super-pacgum |
| `points_per_ghost` | int | `200` | ≥ 1 | Points for eating a frightened ghost |
| `seed` | int | `42` | ≥ 1 | Seed of the first level's maze |
| `level_max_time` | int | `90` | ≥ 10 | Time limit of each level, in seconds |
| `highscore_filename` | string | `"highscores.json"` | non-empty, ends with `.json` | Leaderboard file, stored in `highscores/` |

**Error handling**

- **Unreadable file, invalid JSON, or a root that is not an object:** the game prints a
  clear error and exits.
- **Faulty value:** wrong type, out of range, or a boolean where a number is expected
  (`true` is refused even though Python treats it as `1`). The game prints a warning,
  uses the default value and starts normally.
- **Missing key:** a warning, then the default value is used.
- **Unknown key:** a warning, then the key is ignored.
- **Seed of 0 or less:** refused, because the generator treats it as "random", which would
  break the requirement of a fixed first level.

## Highscore

The leaderboard is stored in a **JSON file** in the `highscores/` folder of the project.
Its name comes from the `highscore_filename` key. Only the file name is kept, so the
configuration cannot write outside this folder.

```json
{
    "TIMEO": { "score": 12450, "level": 10, "won": true },
    "AYMERIC": { "score": 8200, "level": 6, "won": false }
}
```

**How it works**

- **Loading.** The file is read when the game starts. It is validated entry by entry:
  invalid names or values are skipped with a warning. A missing, corrupted or unreadable
  file gives an empty leaderboard instead of a crash.
- **Entering a name.** At the end of a game (victory, game over, or quitting from the
  pause menu), the player types a name: **1 to 10 characters, letters, digits and
  spaces**. Letters are converted to uppercase. A name made only of spaces is refused.
  Pressing Escape skips the save.
- **Ranking.** Each name keeps **its best result only** (score, level reached, win or
  loss). Only the **top 10** scores are kept.
- **Saving.** The leaderboard is written as soon as it changes. It is first written to a
  temporary file, which then replaces the old one (`os.replace`), so a crash during the
  write cannot corrupt the existing scores.
- **Display.** The leaderboard is shown from the main menu, with the rank, name, level
  reached, win or loss, and score.

**Why this design**

- **JSON** is human-readable, easy to check during a defense, and needs no dependency.
- **One entry per name** prevents a single player from filling the whole top 10 with
  their own attempts.
- **Storing the level and the result** gives more context than a raw score: it shows
  how far each player went.
- **Strict validation on load** means a hand-edited or broken file can never crash the
  game.

## Maze Generation

Mazes come from the provided **`mazegenerator` 2.1.0** package. It is installed from the
wheel at the root of the repository (`mazegenerator-2.1.0-py3-none-any.whl`) and used
as-is, without modification.

```python
maze = MazeGenerator(size=(12, 12), perfect=False, seed=seed).maze
```

- **`perfect=False`**, as required: the maze contains loops, so Pac-Man can escape the
  ghosts instead of being trapped in dead ends.
- **Seed:** level 1 uses the `seed` from the configuration, so it is the same every time.
  Levels 2 to 10 use seed `0`, which the generator treats as random.
- **Conversion:** the generator returns a grid of integers in which each bit is a wall
  (North = 1, East = 2, South = 4, West = 8). `Map` (`pacman/game/maze.py`) turns each
  value into a `Cell` with four wall flags, and adds the gameplay data on top:
  - a pacgum in every open cell;
  - a super-pacgum in each of the four corners;
  - no pacgum on Pac-Man's spawn, which is the open cell closest to the centre.
- **Robustness:** any exception raised by the generator, or any malformed output
  (empty grid, rows of different lengths, values outside 0–15), is turned into a
  `MazeError`. The game then shows a clear message instead of a traceback.
- **Size:** the maze is 12×12, so that it fits the window together with the side panels.
  At this size the generator skips its "42" pattern, which needs a larger maze.

## Implementation

**Game loop.** `App` runs a 60 FPS loop. Each frame, it reads the keys, sends them to the
current screen, updates it with the elapsed time (`dt`), and draws it. Every movement,
timer and animation depends on `dt`, never on the number of frames, so the game runs at
the same speed on every machine.

**Movement.** An entity is stored as a cell `(x, y)`, a direction, and a `progress` from
0 to 1 towards the next cell. The speed is expressed in cells per second: Pac-Man moves
at 5, the ghosts at 3, and the speed cheat doubles Pac-Man's speed. Decisions are only
taken when an entity reaches the centre of a cell. The exception is a half-turn, which
Pac-Man can make at any time.

**Collisions.** Pac-Man and a ghost collide when they are less than 0.42 cell apart on
both axes. A normal ghost costs a life. A frightened ghost is eaten: the player scores
points, and the ghost goes back to its corner and stays inactive for 5 seconds.

**Ghost AI.** At each intersection, a ghost picks the direction that brings it closest
to its target (straight-line distance), without turning back. In a dead end, it turns back. The target depends on the mode:

| Mode | Target |
|---|---|
| Chase (10 s) | Blinky: Pac-Man. Pinky: 4 cells ahead of Pac-Man. Inky: the point opposite Blinky, through the cell 2 ahead of Pac-Man. Clyde: Pac-Man when more than 8 cells away, otherwise his corner. |
| Scatter (5 s) | Each ghost's own corner |
| Frightened (8 s) | The direction that gets farthest from Pac-Man |

The ghosts turn back when they become frightened, and blink during the last 3 seconds
of frightened mode. Pinky reproduces a bug of the original game: when Pac-Man faces up,
his target is also shifted 4 cells to the left.

**Levels and rules.**
- A level is won when every pacgum and super-pacgum is eaten. The score and lives carry
  over to the next level.
- Touching a ghost, or running out of time, costs a life. The positions are reset, but the
  pacgums already eaten stay eaten.
- Losing the last life ends the game.
- Every level starts with a 4-second countdown.

**Rendering.** Everything on screen is drawn from PNG assets, which are loaded and
converted once at start-up. We only used pygame features that have an equivalent in the
**MiniLibX**, the graphics library of the 42 curriculum:
- loading images, blitting them, writing individual pixels, and drawing text
  (the MiniLibX has `mlx_string_put` for this);
- no `pygame.draw` and no scaling at runtime;
- transparency done with a colour key instead of alpha blending.

The darkened background of the pause menu and the countdown is a pre-computed dither
pattern. The fog of war is a pixel buffer rebuilt around Pac-Man.

**Status codes.** The program returns `0` on a normal exit and `1` on a configuration,
window or maze error.

## General Software Architecture

```
pac-man.py                 Entry point: calls pacman.app.main(sys.argv)
pacman/
├── app.py                 App: main loop and navigation between screens
├── config.py              Config, load_config(): parsing and validation
├── highscores.py          Highscores, Entry: leaderboard file
├── path.py                Project paths (assets, highscores, packaged config)
├── game/                  Game logic: never imports pygame
│   ├── maze.py            Map, Cell, Direction, MazeError
│   ├── entities.py        Entity, Pacman, Ghost (Blinky, Pinky, Inky, Clyde)
│   └── game.py            Game: state, rules, levels, timers, cheats
└── ui/                    Display and input
    ├── window.py          Window, Key: pygame wrapper (MLX-equivalent API)
    ├── button.py          Button
    └── screen/
        ├── base.py        Screen (protocol) and Action
        ├── home.py        Main menu
        ├── game.py        In-game screen, HUD, pause menu
        ├── instructions.py
        ├── leaderboard.py
        └── save.py        End screen and name input
```

The project is split in two layers:

- **`game/` (logic).** It holds all the rules and knows nothing about the display. `Game`
  owns a `Map`, one `Pacman` and four `Ghost`s, and moves them forward with `update(dt)`.
- **`ui/` (presentation).** It reads the state of `Game` to draw it and turns key presses
  into calls such as `set_direction()` or `switch_pause()`. All pygame calls go through
  `Window`.

The screens follow the `Screen` protocol: `update(keys)` returns an `Action` or `None`,
and `draw()` renders the screen. `App` is a small state machine. When a screen returns
an `Action`, `App` creates the next screen. No screen knows about the others.

```mermaid
classDiagram
    App --> Window
    App --> Config
    App --> Highscores
    App --> Screen : current
    Screen <|.. HomeScreen
    Screen <|.. GameScreen
    Screen <|.. LeaderboardScreen
    Screen <|.. InstructionsScreen
    Screen <|.. EndScreen
    GameScreen --> Game
    Game --> Map
    Game --> Pacman
    Game --> "4" Ghost
    Map --> "*" Cell
    Entity <|-- Pacman
    Entity <|-- Ghost
    Ghost <|-- Blinky
    Ghost <|-- Pinky
    Ghost <|-- Inky
    Ghost <|-- Clyde
    Inky --> Blinky
```

## Project Management

We worked as a pair with one Git branch per feature. Each branch was merged into `main`
once it worked. Splitting the code into a logic layer and a display layer early on let us
work in parallel with few conflicts. Once every feature was in, we audited the project
against the subject and fixed the problems one at a time.

Everything is documented in the [`project_management/`](project_management/) folder:

- [`project_management/organisation.md`](project_management/organisation.md): team organisation, task split, key decisions and risks;
- [`project_management/timeline.md`](project_management/timeline.md): Gantt chart, weekly activity, and progress against the subject;
- [`project_management/test.md`](project_management/test.md): acceptance test plan, bugs found and fixed, and blocking points.

## Resources

**Documentation**

- [pygame-ce documentation](https://pyga.me/docs/)
- [Python documentation](https://docs.python.org/3/): `json`, `dataclasses`, `enum`,
  `typing.Protocol`, `abc`
- [uv documentation](https://docs.astral.sh/uv/)
- [PEP 8](https://peps.python.org/pep-0008/) and [PEP 257](https://peps.python.org/pep-0257/),
  [flake8](https://flake8.pycqa.org/), [mypy](https://mypy.readthedocs.io/)
- The `mazegenerator` package documentation (bundled in the wheel)
- [PyInstaller documentation](https://pyinstaller.org/en/stable/) and the
  [itch.io creator docs](https://itch.io/docs/creators/), for the packaging and the release

**About Pac-Man**

- Chad Birch, [*Understanding Pac-Man Ghost Behavior*](https://gameinternals.com/understanding-pac-man-ghost-behavior):
  the reference for the ghosts' targets, modes and the Pinky bug.
- Jamey Pittman, [*The Pac-Man Dossier*](https://pacman.holenet.info/): a detailed study of
  the original game.

**Use of AI**

We used Claude (Anthropic) as an assistant during the project:

- **Analysis and planning:** reading the subject, comparing it with the state of the
  repository, and help splitting the work into tasks.
- **Explanations:** Python concepts such as `property`, `classmethod`, `Protocol`,
  packages and `__init__.py`, plus Git workflows (branches, rebase, merge conflicts) and
  finding a MiniLibX equivalent for each pygame function.
- **Code review and debugging:** audits of the code against the subject, which found
  bugs such as the crash on non-ASCII keys, the wrong `except` order and the timer
  ignoring immortality. It also helped diagnose performance problems on macOS.
- **Some code suggestions**, which we read, adapted and integrated ourselves.
- **Assets:** generated first versions of most of the game's assets, which we then
  reworked and refined to speed up the design process.
- **Documentation:** first drafts of this README and of the project management files,
  built from our Git history, then reviewed by us.

The game design, the architecture and the final code are our own. Every suggestion was
reviewed and tested before being committed.
