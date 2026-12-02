# Organization

How we organised the Pac-Man project: team, method, task split, key decisions and risks.
Every figure comes from the Git history of the repository (15 Sep → 2 Dec 2026).

| Document | Content |
|---|---|
| [organisation.md](organisation.md) | Team, method, task split, key decisions, risks |
| [timeline.md](timeline.md) | Gantt chart of the features, weekly activity, progress against the subject |
| [test.md](test.md) | Acceptance test plan, bugs found and fixed, blocking points |

---

## Team

| Member | Login | Main areas |
|---|---|---|
| Timéo | `tigondra` | Project setup, maze integration, game backend, game visuals and assets, menus, cheat mode, HUD, packaging and release, documentation |
| Aymeric | `ayteyssi` | Config parsing and highscores I/O, rendering layer (`Window`), leaderboard, pause menu, end screen and name input, fog of war bonus, code quality pass (flake8, mypy, PEP 257) |

## Method

- **One feature = one branch.** Each feature was developed on its own branch (`parsing`, `game-visual`,
  `mazegenerator`, `leaderboard`, `game-ui`, `pause-menu`, `rework-map`, `end-game-menu`,
  `fog_gamemode`, `fix-bug`, `norm`, `project-management`, …) and merged into `main` once working.
- **Merging `main` back into feature branches** when a feature depended on another one
  (e.g. `game-ui` merged into `pause-menu`, because the pause menu is drawn over the game).
- **Backend / UI separation**, decided early so that we could work in parallel without conflicts:
  `pacman/game/` holds all the rules and never imports pygame; `pacman/ui/` only draws the state and forwards input.
- **Audit-and-fix loop at the end.** Once all features were in, we audited the project against the subject
  and fixed the problems one at a time, one commit per fix (see [test.md](test.md)).
- **Release last.** Code quality pass (flake8, mypy, docstrings), then README, packaging with PyInstaller
  and publication on itch.io.

```mermaid
gitGraph
    commit id: "setup"
    branch parsing
    commit id: "config + highscores"
    checkout main
    branch game-visual
    commit id: "home menu"
    checkout main
    merge parsing
    merge game-visual
    branch mazegenerator
    commit id: "Map / Cell"
    checkout main
    merge mazegenerator
    branch game-ui
    commit id: "backend + assets"
    branch pause-menu
    commit id: "pause"
    checkout game-ui
    commit id: "ghost AI"
    checkout pause-menu
    merge game-ui
    checkout main
    merge pause-menu
    branch end-game-menu
    commit id: "end screen"
    checkout main
    merge end-game-menu
    commit id: "cheats, HUD, countdown"
    branch fix-bug
    commit id: "fog + fixes"
    checkout main
    merge fix-bug
    branch norm
    commit id: "flake8 + mypy + PEP 257"
    checkout main
    merge norm
    commit id: "README + itch.io"
```

## Task split

**Commits** (117 unique commits; merges and the commits duplicated by a rebase are excluded):

```mermaid
pie showData
    title Commits per member
    "Timéo (tigondra)" : 78
    "Aymeric (ayteyssi)" : 39
```

**Python lines added** (this includes renames and the docstrings added during the code quality pass,
so it over-counts refactors; it gives an order of magnitude):

```mermaid
pie showData
    title Python lines added per member
    "Timéo (tigondra)" : 2471
    "Aymeric (ayteyssi)" : 2774
```

Timéo also designed and integrated the **129 PNG assets** (maze tiles, Pac-Man and ghost animations,
HUD, menus, countdown).

**Who did what, feature by feature:**

| Feature | Timéo | Aymeric |
|---|:---:|:---:|
| Project setup (uv, Makefile, local `mazegenerator` wheel) | ● | |
| Config file parsing and validation | ◐ | ● |
| Highscores file (load, save, validation) | ◐ | ● |
| Maze integration (`Map`, `Cell`) | ● | ◐ |
| Game state: levels, lives, score, timer | ● | |
| Ghost AI (chase / scatter / frightened) | ● | ◐ |
| Rendering layer (`Window`, transparency, MLX rule) | ◐ | ● |
| Home menu and instructions screen | ● | |
| In-game visuals, animations, HUD | ● | |
| Leaderboard screen | ◐ | ● |
| Pause menu | ◐ | ● |
| End screen and name input | ◐ | ● |
| Cheat mode | ● | ◐ |
| Countdown (READY 3 2 1 GO) | ● | |
| Fog of war (bonus) | | ● |
| Code quality (flake8, mypy, docstrings) | ◐ | ● |
| Packaging (PyInstaller) and itch.io release | ● | |
| README and project management documents | ● | |

● main author ◐ contributed (rework, design, fixes)

## Key decisions

| Decision | Why |
|---|---|
| **pygame-ce, restricted to functions that have an MLX equivalent** | The subject requires a graphical library usable like the MLX. Before using any pygame function we checked that an MLX equivalent exists. For example we use no `pygame.draw` and no scaling at runtime, and transparency is done with pixel buffers and a colour key. |
| **Everything drawn with PNG assets** | Same reason: blitting images is the one operation every graphics library has. It also gave the game a consistent look. |
| **Backend independent from the UI** | Lets two people work in parallel, and makes the rules testable without opening a window. |
| **Maze always produced by the provided `mazegenerator` package**, used as-is with `perfect=False` | Required by the subject. Its output is validated and any failure is raised as a clean `MazeError`. |
| **12×12 maze, 76 px cells** | Fits a 1800×1000 window with the panels on both sides. Drawback: too small for the generator's "42" pattern. |
| **Level 1 uses the config seed, levels 2–10 are random** | Required by the subject. Seeds of 0 or less are refused, because the generator treats them as random. |
| **Removed pydantic, wrote our own validation** | Lighter, and lets us replace faulty values with safe defaults and a clear warning instead of rejecting the whole file. |
| **Wide limits in the configuration** (1 to 99 lives, time limit from 10 s) | The configuration is changed during the defense: an evaluator can test with many lives or a very short timer. |
| **One leaderboard entry per player name, best score kept** | Prevents a single player from filling the top 10. |
| **"Back to menu" in the pause menu goes through the save screen** | The player can still record their score when quitting a game early. |
| **Immortality cheat also stops the level timer** | An immortal player must not lose a life at all, including when time runs out. |
| **Standalone build with PyInstaller** | Players on itch.io can run the game without installing Python. The packaged game reads the `config.json` next to it and saves highscores beside it. |

## Risks

| Risk | Likelihood | Impact | Mitigation |
|---|:---:|:---:|---|
| Using a pygame feature with no MLX equivalent | Medium | High | Systematic check of each new function; assets instead of drawing primitives |
| The `mazegenerator` wheel is replaced during the evaluation | Medium | High | Output validated, errors turned into a clean `MazeError` message |
| Faulty configuration given during the defense | High | Medium | Every key validated; bad values replaced by defaults with a warning; unknown keys ignored |
| Merge conflicts between parallel branches | High | Medium | Backend/UI split; `main` merged back into long-lived branches |
| Poor performance on some machines (macOS) | Medium | Medium | Images converted once at load time; time-based (`dt`) animations instead of frame-based |
| The packaged game cannot find its files (assets, config, highscores) | Medium | High | Assets bundled in the executable; config and highscores resolved next to the executable; build tested from another folder |
| Running late on the deliverables | Medium | High | Features frozen at the end of November, then a dedicated audit-and-fix phase and a release phase |