import json
import os
import re
from dataclasses import asdict, dataclass
from pathlib import Path

MAX_PLAYERS = 10
NAME_PATTERN = re.compile(r"[A-Za-z0-9 ]{1,10}")


@dataclass
class Entry:

    score: int
    level: int
    won: bool


class Highscores:

    def __init__(self, path: Path) -> None:
        self._path = path
        self.scores: dict[str, Entry] = self._load()

    @staticmethod
    def _is_int(value: object, minimum: int) -> bool:
        return (isinstance(value, int) and not isinstance(value, bool)
                and value >= minimum)

    @classmethod
    def is_valid_entry(cls, player: object, entry: Entry) -> bool:
        return (isinstance(player, str)
                and NAME_PATTERN.fullmatch(player) is not None
                and cls._is_int(entry.score, 0)
                and cls._is_int(entry.level, 0)
                and isinstance(entry.won, bool))

    @classmethod
    def _parse(cls, value: object) -> Entry | None:
        
        if cls._is_int(value, 0):
            return Entry(score=value, level=0, won=False)
        if isinstance(value, dict):
            entry = Entry(score=value.get("score"),
                          level=value.get("level"),
                          won=value.get("won"))
            if (cls._is_int(entry.score, 0) and cls._is_int(entry.level, 0) and isinstance(entry.won, bool)):
                return entry
        return None

    @staticmethod
    def _top(scores: dict[str, Entry]) -> dict[str, Entry]:
        ranking = sorted(scores.items(), key=lambda item: item[1].score, reverse=True)
        return dict(ranking[:MAX_PLAYERS])

    def _load(self) -> dict[str, Entry]:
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