"""Loading and validation of the game configuration."""

import json
from typing import Any

MAX_LIVES = 99


class ConfigError(Exception):
    """The configuration file cannot be read or parsed."""


class Config:
    """Validated game settings.

    Invalid values are replaced by their default, and a message is added
    to config_file_errors for each of them.

    Attributes:
        default: Default value of each setting.
        config_file_errors: Messages describing the invalid values.
        highscore_filename: Name of the highscores JSON file.
        lives: Number of lives at the start of the game.
        points_per_pacgum: Points earned for each pacgum.
        points_per_super_pacgum: Points earned for each super pacgum.
        points_per_ghost: Points earned for each ghost eaten.
        seed: Seed used to generate the first level.
        level_max_time: Time limit of a level, in seconds.
    """

    default: dict[str, Any] = {
        "highscore_filename": "highscores.json",
        "lives": 3,
        "points_per_pacgum": 10,
        "points_per_super_pacgum": 50,
        "points_per_ghost": 200,
        "seed": 42,
        "level_max_time": 90,
    }

    def __init__(self,
                 highscore_filename: str = default["highscore_filename"],
                 lives: int = default["lives"],
                 points_per_pacgum: int = default["points_per_pacgum"],
                 points_per_super_pacgum: int = (
                     default["points_per_super_pacgum"]),
                 points_per_ghost: int = default["points_per_ghost"],
                 seed: int = default["seed"],
                 level_max_time: int = default["level_max_time"]) -> None:
        """Validate and store the settings.

        Args:
            highscore_filename: Non-empty name ending with ".json".
            lives: Number of lives, from 1 to MAX_LIVES.
            points_per_pacgum: Points per pacgum, at least 1.
            points_per_super_pacgum: Points per super pacgum, at least 1.
            points_per_ghost: Points per ghost eaten, at least 1.
            seed: Seed of the first level, at least 1.
            level_max_time: Time limit in seconds, at least 10.
        """
        self.config_file_errors: list[str] = []

        self._set_highscore_filename(highscore_filename)
        self._set_lives(lives)
        self._set_points_per_pacgum(points_per_pacgum)
        self._set_points_per_super_pacgum(points_per_super_pacgum)
        self._set_points_per_ghost(points_per_ghost)
        self._set_seed(seed)
        self._set_level_max_time(level_max_time)

    def _set_highscore_filename(self, highscore_filename: str) -> None:
        """Set the highscores filename, or its default if invalid.

        Args:
            highscore_filename: Value to validate.
        """
        error_msg = "highscore_filename"
        if not isinstance(highscore_filename, str):
            error_msg += " must be a string"
        elif len(highscore_filename) == 0:
            error_msg += " must contain characters"
        elif not highscore_filename.endswith(".json"):
            error_msg += " must be a JSON file"
        else:
            self.highscore_filename: str = highscore_filename
            return

        self.highscore_filename = self.default["highscore_filename"]
        self.config_file_errors.append(error_msg)

    def _set_lives(self, lives: int) -> None:
        """Set the number of lives, or its default if invalid.

        Args:
            lives: Value to validate.
        """
        error_msg = "lives"
        if not isinstance(lives, int) or isinstance(lives, bool):
            error_msg += " must be an int"
        elif lives < 1:
            error_msg += " must be > 0"
        elif lives > MAX_LIVES:
            error_msg += f" must be <= {MAX_LIVES}"
        else:
            self.lives: int = lives
            return

        self.lives = self.default["lives"]
        self.config_file_errors.append(error_msg)

    def _set_points_per_pacgum(self, points_per_pacgum: int) -> None:
        """Set the points per pacgum, or their default if invalid.

        Args:
            points_per_pacgum: Value to validate.
        """
        error_msg = "points_per_pacgum"
        if (not isinstance(points_per_pacgum, int)
                or isinstance(points_per_pacgum, bool)):
            error_msg += " must be an int"
        elif points_per_pacgum < 1:
            error_msg += " must be > 0"
        else:
            self.points_per_pacgum: int = points_per_pacgum
            return

        self.points_per_pacgum = self.default["points_per_pacgum"]
        self.config_file_errors.append(error_msg)

    def _set_points_per_super_pacgum(
            self, points_per_super_pacgum: int) -> None:
        """Set the points per super pacgum, or their default if invalid.

        Args:
            points_per_super_pacgum: Value to validate.
        """
        error_msg = "points_per_super_pacgum"
        if (not isinstance(points_per_super_pacgum, int)
                or isinstance(points_per_super_pacgum, bool)):
            error_msg += " must be an int"
        elif points_per_super_pacgum < 1:
            error_msg += " must be > 0"
        else:
            self.points_per_super_pacgum: int = points_per_super_pacgum
            return

        self.points_per_super_pacgum = (
            self.default["points_per_super_pacgum"]
        )
        self.config_file_errors.append(error_msg)

    def _set_points_per_ghost(self, points_per_ghost: int) -> None:
        """Set the points per ghost, or their default if invalid.

        Args:
            points_per_ghost: Value to validate.
        """
        error_msg = "points_per_ghost"
        if (not isinstance(points_per_ghost, int)
                or isinstance(points_per_ghost, bool)):
            error_msg += " must be an int"
        elif points_per_ghost < 1:
            error_msg += " must be > 0"
        else:
            self.points_per_ghost: int = points_per_ghost
            return

        self.points_per_ghost = self.default["points_per_ghost"]
        self.config_file_errors.append(error_msg)

    def _set_seed(self, seed: int) -> None:
        """Set the seed of the first level, or its default if invalid.

        Args:
            seed: Value to validate.
        """
        error_msg = "seed"
        if not isinstance(seed, int) or isinstance(seed, bool):
            error_msg += " must be an int"
        elif seed < 1:
            error_msg += " must be > 0"
        else:
            self.seed: int = seed
            return

        self.seed = self.default["seed"]
        self.config_file_errors.append(error_msg)

    def _set_level_max_time(self, level_max_time: int) -> None:
        """Set the time limit of a level, or its default if invalid.

        Args:
            level_max_time: Value to validate, in seconds.
        """
        error_msg = "level_max_time"
        if (not isinstance(level_max_time, int)
                or isinstance(level_max_time, bool)):
            error_msg += " must be an int"
        elif level_max_time < 10:
            error_msg += " must be >= 10"
        else:
            self.level_max_time: int = level_max_time
            return

        self.level_max_time = self.default["level_max_time"]
        self.config_file_errors.append(error_msg)


def _strip_comments(text: str) -> str:
    """Remove the lines starting with "#", ignoring leading whitespace.

    Args:
        text: Text to filter.

    Returns:
        The text without its comment lines.
    """
    lines = [line for line in text.splitlines()
             if not line.lstrip().startswith("#")]
    return "\n".join(lines)


def load_config(path: str) -> Config:
    """Load a JSON configuration file that may contain comment lines.

    A warning is printed for each unknown, missing or invalid setting.

    Args:
        path: Path to the configuration file.

    Returns:
        The validated configuration.

    Raises:
        ConfigError: If the file cannot be read, is not valid JSON or
            does not contain a JSON object.
    """
    try:
        with open(path) as f:
            text = f.read()
    except OSError as e:
        raise ConfigError(f"Could not open '{path}': {e.strerror}")
    except UnicodeDecodeError:
        raise ConfigError(f"Could not open '{path}': invalid file type")

    try:
        data = json.loads(_strip_comments(text))
    except json.JSONDecodeError as e:
        raise ConfigError(f"Bad JSON format in '{path}':"
                          f" {e.msg} (line {e.lineno}, column {e.colno})")
    if not isinstance(data, dict):
        raise ConfigError(f"Bad format in '{path}': data must be"
                          " represented in an object")

    for key in data:
        if key not in Config.default:
            print(f"[WARNING] {path}: unknown key '{key}' ignored")
    for key in Config.default:
        if key not in data:
            print(f"[WARNING] {path}: missing key '{key}',"
                  f" using default value {Config.default[key]!r}")

    known = {key: value for key, value in data.items()
             if key in Config.default}
    config = Config(**known)
    for error in config.config_file_errors:
        print(f"[WARNING] {path}: {error}, using default value")
    return config
