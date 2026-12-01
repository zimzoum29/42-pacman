# Timeline
 
Dates come from the commits of each feature (first commit → last commit).
 
## Gantt chart
 
```mermaid
gantt
    title Pac-Man — features over time
    dateFormat YYYY-MM-DD
    todayMarker off
    axisFormat %d %b
 
    section Foundations
    Project setup (uv, Makefile)          :done, t1, 2026-09-15, 2d
    Config parsing and highscores I/O     :done, a1, 2026-09-15, 3d
    Home menu                             :done, t2, 2026-09-15, 5d
    Map base classes                      :done, a2, 2026-09-17, 1d
    mazegenerator integration (Map/Cell)  :done, t3, 2026-10-19, 2d
 
    section Gameplay
    Game backend (entities, levels)       :done, t4, 2026-10-20, 8d
    Ghost AI modes                        :done, a3, 2026-10-23, 5d
    Frightened mode and ghost respawn     :done, t5, 2026-11-17, 1d
    Cheat mode                            :done, t6, 2026-11-28, 1d
    Timer and countdown                   :done, t7, 2026-11-29, 1d
 
    section Visuals
    Maze tiles and Pac-Man assets         :done, t8, 2026-10-20, 8d
    Leaderboard screen                    :done, a4, 2026-10-21, 9d
    Rendering layer (MLX rule, perf)      :done, a5, 2026-10-27, 2d
    Ghost assets and animations           :done, t9, 2026-11-17, 1d
    Instructions and pause assets         :done, t10, 2026-11-25, 1d
    HUD stats and leaderboard redesign    :done, t11, 2026-11-28, 2d
    Pac-Man animation                     :done, t12, 2026-11-30, 1d
 
    section Menus and flow
    Pause menu                            :done, a6, 2026-10-28, 15d
    End screen and name input             :done, a7, 2026-10-30, 27d
 
    section Finishing
    Audit and fixes                       :done, f1, 2026-11-29, 3d
    Fog of war (bonus)                    :done, a8, 2026-11-30, 1d
    Lint, README, packaging               :done, f2, 2026-12-01, 1d
```
 
## Weekly activity
 
Number of commits per week (merges and rebase duplicates excluded).
 
🟦 **Timéo** (`tigondra`)   🟧 **Aymeric** (`ayteyssi`)
 
```mermaid
%%{init: {"themeVariables": {"xyChart": {"plotColorPalette": "#3B88C3, #F4900C"}}}}%%
xychart-beta
    title "Commits per week"
    x-axis ["14 Sep", "21 Sep", "28 Sep", "5 Oct", "12 Oct", "19 Oct", "26 Oct", "2 Nov", "9 Nov", "16 Nov", "23 Nov", "30 Nov"]
    y-axis "Commits" 0 --> 25
    line [9, 0, 0, 0, 0, 16, 6, 0, 0, 9, 21, 11]
    line [6, 0, 0, 0, 0, 4, 12, 1, 1, 8, 2, 4]
```
 
| Week of | Timéo | Aymeric | Main work |
|---|:---:|:---:|---|
| 14 Sep | 9 | 6 | Setup, parsing, home menu |
| 21 Sep – 12 Oct | 0 | 0 | No activity on the project |
| 19 Oct | 16 | 4 | Maze integration, backend start, first game visuals |
| 26 Oct | 6 | 12 | Ghost AI, assets, rendering perf, pause menu, leaderboard |
| 2 – 9 Nov | 0 | 2 | End screen base, pause buttons |
| 16 Nov | 9 | 8 | Ghost assets and animations, map rework, name input |
| 23 Nov | 21 | 2 | Instructions, cheat mode, HUD, countdown, end screen |
| 30 Nov | 11 | 4 | Audit fixes, Pac-Man animation, fog of war, final push |
 
## Progress against the subject
 
| Requirement (subject) | Done | Commit / branch |
|---|:---:|---|
| Config file with error handling and defaults | 17 Sep | `parsing` |
| Highscores: top 10, names, robust file | 17 Sep | `parsing` |
| Main menu: Play, Highscores, Instructions, Exit | 19 Sep → 25 Nov | `game-visual`, `9c473c2` |
| Maze from `mazegenerator`, seed on level 1 | 20 Oct | PR #1 `mazegenerator`, `63feea2` |
| Pac-Man movement, pacgums, super-pacgums, score | 22 Oct | `5ecb35d` |
| 10 levels, lives, game over, victory | 22 Oct | `5ecb35d` |
| 4 autonomous ghosts that chase and flee | 27 Oct → 29 Nov | `dc77680`, `00e5923` |
| Eaten ghosts respawn in their corner | 17 Nov | `c77291f` |
| Pause menu (resume / back to menu) | 11 Nov | `pause-menu` |
| Game over / victory screen with name input | 25 Nov | `end-game-menu` |
| Cheat mode | 28 Nov | `ae5aeba` |
| HUD: score, lives, level, time | 28 → 29 Nov | `5379c0a`, `e593314` |
| Time limit per level | 29 Nov | `e593314` |
| Bonus: fog of war on levels 3, 6, 9 | 30 Nov | `fog_gamemode` |
| Lint, README, itch.io release | 1 Dec | final push |
 
The gameplay core landed in the second half of October. The menus, flow and polish landed in the second half of November.
The gap between 19 September and 19 October pushed most of the work into the last six weeks.
 
