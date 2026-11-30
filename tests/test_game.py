import pytest
import json

from game import Game, evaluate_guess
from history import GameHistory
from wordle import load_words

def test_fully_correct_guess():

    result = evaluate_guess("APPLE", "APPLE")
    assert result.statuses == ["correct"] * 5

def test_fully_incorrect_guess():

    result = evaluate_guess("APPLE", "fords")
    assert result.statuses == ["absent"] * 5

def test_mixed_guess():

    result = evaluate_guess("CRANE", "TRACE")
    assert result.statuses == ["absent", "correct", "correct", "present", "correct"]

def test_duplicate_letters():
    """Test that duplicate letters are evaluated correctly."""

    result = evaluate_guess("APPLE", "PUPPY")
    assert result.statuses == ["present", "absent", "correct", "absent", "absent"]

def test_invalid_guess_length():
    """Test that a guess with an invalid length raises ValueError."""

    with pytest.raises(ValueError):
        evaluate_guess("APPLE", "CAT")

def test_game_initialization():
    """Test that a game initializes with no guesses."""

    game = Game("apple", {"apple", "crane", "trace"})

    assert game.guess_count == 0
    assert game.is_won is False
    assert game.is_over is False


def test_make_valid_guess():
    """Test that a valid guess is recorded."""

    game = Game("apple", {"apple", "crane", "trace"})

    result = game.make_guess("crane")

    assert result.guess == "crane"
    assert game.guess_count == 1


def test_guess_not_in_word_list():
    """Test that a word outside the word list raises ValueError."""

    game = Game("apple", {"apple", "crane", "trace"})

    with pytest.raises(ValueError):
        game.make_guess("house")

    assert game.guess_count == 0


def test_game_won():
    """Test that guessing the secret word wins the game."""

    game = Game("apple", {"apple", "crane", "trace"})

    game.make_guess("apple")

    assert game.is_won is True
    assert game.is_over is True


def test_game_ends_after_max_guesses():
    """Test that the game ends after the maximum number of guesses."""

    game = Game("apple", {"apple", "crane", "trace"})

    for _ in range(6):
        game.make_guess("crane")

    assert game.guess_count == 6
    assert game.is_over is True
    assert game.is_won is False


def test_guess_after_game_over():
    """Test that another guess cannot be made after the game ends."""

    game = Game("apple", {"apple", "crane", "trace"})

    game.make_guess("apple")

    with pytest.raises(RuntimeError):
        game.make_guess("crane")


def test_empty_history(tmp_path):
    """Test that a new history starts with zero statistics."""

    history = GameHistory(tmp_path / "history.json")

    assert history.total_games == 0
    assert history.total_wins == 0
    assert history.win_percentage == 0.0
    assert history.current_streak == 0
    assert history.best_streak == 0


def test_record_game(tmp_path):
    """Test that a completed game is recorded."""

    history = GameHistory(tmp_path / "history.json")

    history.record_game(True, 3, "apple")

    assert history.total_games == 1
    assert history.total_wins == 1


def test_save_and_load_history(tmp_path):
    """Test that game history persists between instances."""

    filename = tmp_path / "history.json"

    history = GameHistory(filename)
    history.record_game(True, 3, "apple")

    loaded_history = GameHistory(filename)

    assert loaded_history.total_games == 1
    assert loaded_history.total_wins == 1


def test_win_percentage(tmp_path):
    """Test the win percentage calculation."""

    history = GameHistory(tmp_path / "history.json")

    history.record_game(True, 3, "apple")
    history.record_game(False, 6, "crane")

    assert history.win_percentage == 50.0


def test_current_streak(tmp_path):
    """Test that the current winning streak is calculated correctly."""

    history = GameHistory(tmp_path / "history.json")

    history.record_game(True, 3, "apple")
    history.record_game(True, 2, "crane")
    history.record_game(False, 6, "trace")
    history.record_game(True, 4, "grape")

    assert history.current_streak == 1


def test_best_streak(tmp_path):
    """Test that the best winning streak is calculated correctly."""

    history = GameHistory(tmp_path / "history.json")

    history.record_game(True, 3, "apple")
    history.record_game(True, 2, "crane")
    history.record_game(False, 6, "trace")
    history.record_game(True, 4, "grape")

    assert history.best_streak == 2


def test_history_file_contains_json(tmp_path):
    """Test that saved history contains valid JSON data."""

    filename = tmp_path / "history.json"

    history = GameHistory(filename)
    history.record_game(True, 3, "apple")

    with filename.open("r", encoding="utf-8") as file:
        data = json.load(file)

    assert data["games"][0] == {
        "won": True,
        "attempts": 3,
        "word": "apple",
    }

VALID_WORDS = [
    "apple", "crane", "trace", "grape", "bread",
    "plant", "chair", "table", "light", "water",
    "stone", "house", "mouse", "cloud", "smile",
    "happy", "green", "black", "white", "brown",
    "quick", "quiet", "flame", "sword", "heart",
    "dream", "space", "world", "music", "dance",
    "beach", "ocean", "river", "mount", "field",
    "grass", "earth", "storm", "shine", "sweet",
    "fresh", "fruit", "lemon", "peach", "mango",
    "candy", "chess", "horse", "tiger", "zebra",
]


def test_load_valid_words(tmp_path):
    """Test loading 50 valid five-letter words."""

    filename = tmp_path / "words.txt"

    filename.write_text(
        "\n".join(VALID_WORDS),
        encoding="utf-8",
    )

    words = load_words(filename)

    assert words == set(VALID_WORDS)
    assert len(words) == 50


def test_load_words_removes_duplicates(tmp_path):
    """Test that duplicate words are removed."""

    filename = tmp_path / "words.txt"

    filename.write_text(
        "\n".join(VALID_WORDS + ["apple", "crane"]),
        encoding="utf-8",
    )

    words = load_words(filename)

    assert words == set(VALID_WORDS)
    assert len(words) == 50


def test_missing_word_file(tmp_path):
    """Test that a missing word file raises FileNotFoundError."""

    filename = tmp_path / "missing.txt"

    with pytest.raises(FileNotFoundError):
        load_words(filename)


def test_invalid_word_length(tmp_path):
    """Test that an invalid word length raises ValueError."""

    filename = tmp_path / "words.txt"
    filename.write_text("apple\ncat\n", encoding="utf-8")

    with pytest.raises(ValueError):
        load_words(filename)


def test_insufficient_words(tmp_path):
    """Test that fewer than 50 unique words raises ValueError."""

    filename = tmp_path / "words.txt"
    filename.write_text("apple\ncrane\ntrace\n", encoding="utf-8")

    with pytest.raises(ValueError):
        load_words(filename)
