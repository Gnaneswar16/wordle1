import json
from pathlib import Path


class GameHistory:
    def __init__(self, filename: str = "history.json") -> None:
        self.filename = Path(filename)
        self.games: list[dict[str, bool | int | str]] = []

        self.load()

    def load(self) -> None:

        if not self.filename.exists():
            self.save()
            return

        try:
            with self.filename.open("r", encoding="utf-8") as file:
                data = json.load(file)

        except json.JSONDecodeError:
            raise ValueError("History file contains invalid JSON.") from None

        if not isinstance(data, dict) or "games" not in data:
            raise ValueError("Invalid history file structure.")

        games = data["games"]

        if not isinstance(games, list):
            raise TypeError("History records must be stored in a list.")

        for game in games:
            if not isinstance(game, dict):
                raise TypeError("Each game record must be a dictionary.")

            if not all(key in game for key in ("won", "attempts", "word")):
                raise ValueError("Game record is missing required fields.")

            if type(game["won"]) is not bool:
                raise ValueError("'won' must be a boolean.")

            if type(game["attempts"]) is not int or not 1 <= game["attempts"] <= 6:
                raise ValueError("'attempts' must be an integer between 1 and 6.")

            if (
                not isinstance(game["word"], str)
                or len(game["word"]) != 5
                or not game["word"].islower()
                or not game["word"].isalpha()
            ):
                raise ValueError("'word' must be a lowercase five-letter word.")

        self.games = games

    def save(self) -> None:

        self.filename.parent.mkdir(parents=True, exist_ok=True)

        data = {"games": self.games}

        with self.filename.open("w", encoding="utf-8") as file:
            json.dump(data, file, indent=4)

    def record_game(self, won: bool, attempts: int, word: str) -> None:

        game_record = {
            "won": won,
            "attempts": attempts,
            "word": word,
        }

        self.games.append(game_record)
        self.save()

    @property
    def total_games(self) -> int:
        return len(self.games)

    @property
    def total_wins(self) -> int:
        return sum(game["won"] for game in self.games)

    @property
    def win_percentage(self) -> float:

        if self.total_games == 0:
            return 0.0

        return (self.total_wins / self.total_games) * 100

    @property
    def current_streak(self) -> int:

        streak = 0

        for game in reversed(self.games):
            if game["won"]:
                streak += 1
            else:
                break
        return streak

    @property
    def best_streak(self) -> int:

        best = 0
        current = 0

        for game in self.games:
            if game["won"]:
                current += 1
                best = max(best, current)
            else:
                current = 0
        return best
