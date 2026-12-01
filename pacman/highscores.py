"""Loading, validation and saving of the highscores."""

import json
import os
import re
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import TypeGuard

MAX_PLAYERS = 10
NAME_PATTERN = re.compile(r"[A-Za-z0-9 ]{1,10}")


@dataclass
class Entry:
    """Best result of a player.

    Attributes:
        score: Final score.
        level: Level reached, or 0 if unknown.
        won: Whether the player completed the game.
    """

    score: int
    level: int
    won: bool


class Highscores:
    """Leaderboard stored in a JSON file.

    Attributes:
        scores: Best entry of each player, as a name-to-entry mapping.
    """

    def __init__(self, path: Path) -> None:
        """Load the leaderboard from a file.

        Args:
            path: Path to the highscores file.
        """
        self._path = path
        self.scores: dict[str, Entry] = self._load()

    @staticmethod
    def _is_int(value: object, minimum: int) -> TypeGuard[int]:
        """Check that a value is an integer, but not a boolean, and in range.

        Args:
            value: Value to check.
            minimum: Smallest accepted value.

        Returns:
            True if the value is an integer not lower than the minimum.
        """
        return (isinstance(value, int) and not isinstance(value, bool)
                and value >= minimum)

    @classmethod
    def is_valid_entry(cls, player: object, entry: Entry) -> bool:
        """Check a player name and the associated entry.

        Args:
            player: Player name to check.
            entry: Entry to check.

        Returns:
            True if both the name and the entry are valid.
        """
        return (isinstance(player, str)
                and NAME_PATTERN.fullmatch(player) is not None
                and cls._is_int(entry.score, 0)
                and cls._is_int(entry.level, 0)
                and isinstance(entry.won, bool))

    @classmethod
    def _parse(cls, value: object) -> Entry | None:
        """Convert a JSON value to an entry.

        A lone integer is read as a score with an unknown level.

        Args:
            value: Integer or dictionary read from the highscores file.

        Returns:
            The entry, or None if the value is invalid.
        """
        if cls._is_int(value, 0):
            return Entry(score=value, level=0, won=False)
        if isinstance(value, dict):
            score = value.get("score")
            level = value.get("level")
            won = value.get("won")
            if (cls._is_int(score, 0) and cls._is_int(level, 0)
                    and isinstance(won, bool)):
                return Entry(score=score, level=level, won=won)
        return None

    @staticmethod
    def _top(scores: dict[str, Entry]) -> dict[str, Entry]:
        """Keep the best scores, in descending order.

        Args:
            scores: Entries to rank, by player name.

        Returns:
            At most MAX_PLAYERS entries, sorted by score.
        """
        ranking = sorted(scores.items(), key=lambda item: item[1].score,
                         reverse=True)
        return dict(ranking[:MAX_PLAYERS])

    def _load(self) -> dict[str, Entry]:
        """Read the highscores file, ignoring invalid entries.

        Returns:
            The best valid entries, or an empty dictionary if the file is
            missing or unusable.
        """
        path = self._path
        try:
            with open(path) as f:
                data = json.load(f)
        except FileNotFoundError:
            return {}
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as e:
            print(f"[WARNING] Cannot read '{path}' ({e}),"
                  " starting with an empty leaderboard")
            return {}

        if not isinstance(data, dict):
            print(f"[WARNING] '{path}' must contain a JSON object,"
                  " starting with an empty leaderboard")
            return {}

        scores: dict[str, Entry] = {}
        for player, value in data.items():
            entry = self._parse(value)
            if entry is None or not self.is_valid_entry(player, entry):
                print(f"[WARNING] Ignoring invalid highscore entry"
                      f" {player!r}: {value!r}")
                continue
            scores[player] = entry
        return self._top(scores)

    def update(self, player: str, score: int, level: int,
               won: bool) -> dict[str, Entry]:
        """Record and save a result if it is the player's best score.

        Args:
            player: Player name.
            score: Final score.
            level: Level reached.
            won: Whether the player completed the game.

        Returns:
            The current leaderboard.
        """
        entry = Entry(score=score, level=level, won=won)
        if not self.is_valid_entry(player, entry):
            print(f"[WARNING] Invalid highscore {player!r}: {entry}")
            return self.scores
        old = self.scores.get(player)
        if old is not None and score <= old.score:
            return self.scores
        self.scores[player] = entry
        self.scores = self._top(self.scores)
        self.save()
        return self.scores

    def save(self) -> None:
        """Save the leaderboard, printing a warning on failure.

        A temporary file is written first, then replaces the old file, so
        that a failed write does not corrupt the existing highscores.
        """
        path = self._path
        tmp = path.with_name(path.name + ".tmp")
        data = {player: asdict(entry) for player, entry in self.scores.items()}
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            with open(tmp, "w") as f:
                json.dump(data, f, indent=4)
            os.replace(tmp, path)
        except OSError as e:
            print(f"[WARNING] Could not save highscores to '{path}':"
                  f" {e.strerror}")
