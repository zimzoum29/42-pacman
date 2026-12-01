# Testing, bugs and blocking points

## Acceptance test plan

Each mandatory feature was checked by hand in the game. The robustness tests were also scripted
(the game logic runs without a window).

| Area | Test | Expected | Result |
|---|---|---|---|
| Launch | No argument, two arguments, a folder, a missing file | Clear error message, no traceback | ✅ |
| Config | Empty file, invalid JSON, root is not an object | Clear error message, clean exit | ✅ |
| Config | Wrong types (`"seed": "abc"`, `true` as points, negative values), unknown keys, `#` comments | Warning and default value used, unknown keys ignored | ✅ |
| Maze | 300 generated mazes | Every pacgum reachable, a super-pacgum in each corner, walls consistent between neighbours | ✅ |
| Maze | Generator failure | Clean `MazeError` message | ✅ |
| Gameplay | 40 scripted random games until game over | No crash, score and lives never negative | ✅ |
| Gameplay | Eat all pacgums / skip 10 levels with the cheat | Next level, then the victory screen | ✅ |
| Gameplay | Touch a ghost, let the timer run out | One life lost; 0 lives → game over | ✅ |
| Ghosts | Eat a super-pacgum, then a ghost | Ghosts flee and blink at the end; eaten ghost returns to its corner | ✅ |
| Cheats | Immortality, frozen ghosts, speed, extra life, skip level | Each works and appears in the cheat bubble | ✅ |
| Pause | Escape in game | Game frozen; resume and back to menu work | ✅ |
| Highscores | Empty name, spaces only, lowercase, 11+ characters | Refused / normalised to uppercase / capped at 10 | ✅ |
| Highscores | Corrupted or unreadable file | Warning, empty leaderboard, no crash | ✅ |
| Input | Keys not handled by the game (é, è, à, ²…) | Ignored | ✅ |
| Launch | Run from another directory | All assets found | ✅ |

## Bugs found and fixed

| Bug | Cause | Fix |
|---|---|---|
| CPU spike when displaying the leaderboard | Row backgrounds redrawn shape by shape every frame, now built once and cached | `b1fc6ab` |
| Transparency did not follow the MLX rule | Alpha blending replaced by a colour key, images cached | `2a7a76b` |
| Wrong walls drawn next to the "42" blocks | Inverted wall condition | `ebedea7` |
| Eaten ghost respawned still frightened | Frightened flag not reset | `c77291f` |
| Highscore file path could escape the folder | Path taken from the config as-is | `e2b1ff9` |
| `"seed": true` or a seed ≤ 0 accepted (0 makes the generator random) | Missing checks in the config validation | `63feea2` |
| Crash on a key unknown to pygame (é, è, à…) | `Key(event.key)` raised `ValueError` | `e773da0` |
| Lowercase names created duplicates in the leaderboard | Text input kept the case | `0b10a4a` |
| Pac-Man missing on the home screen when launched from another folder | Relative asset path | `bdba25b` |
| Maze errors shown as "unexpected error" | `except` blocks in the wrong order | `bd0307e` |
| Lives capped at 3 (config ignored, extra-life cheat useless) | `MAX_LIVES = 3` | `dc01bd2` |
| Timer could kill an immortal player | Timer kept running with immortality | `fec1c73` |
| `true` accepted as a number in the config | `bool` is a subclass of `int` in Python | `56b3811` |
| Empty name or spaces only lost the score | Name not checked before leaving the screen | `2ba7120`, `9f01d73` |

**Known limitation:** with the speed cheat, a very slow frame can let a ghost pass through Pac-Man.

## Blocking points and conflicts

| Problem | How we handled it |
|---|---|
| Merge conflicts between `game-ui`, `leaderboard` and `pause-menu`, which all edited `Window` | Merged `game-ui` into the dependent branches early; agreed that rendering helpers live only in `Window` |
| A rebase duplicated a series of CI commits (each one appears three times) | Left in the history, excluded from the statistics |
| An experimental CI workflow (16 Nov) brought nothing useful | Workflow removed (`a3a2217`, `5bf023f`) |
| Animations were not smooth on macOS | Images converted once at load time; animations driven by elapsed time instead of frame count |
| The generator's "42" pattern disappeared at 12×12 | Accepted: the map size was chosen to fit the window and the assets |
| One month without activity (19 Sep → 19 Oct) | Re-planned: core gameplay first, then menus, then polish and audit |