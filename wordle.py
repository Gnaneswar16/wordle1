import random
from pathlib import Path

from game import MAX_GUESSES, WORD_LENGTH, Game, CustomException
from history import GameHistory


def load_words(filename: str = "words.txt") -> set[str]:

    file_path = Path(filename)

    if not file_path.exists():
        raise FileNotFoundError(f"Word list not found: {filename}")

    words = set()

    with file_path.open("r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            word = line.strip().lower()

            if len(word) != WORD_LENGTH or not word.isalpha():
                raise ValueError(f"Invalid word at line {line_number}: {word!r}")

            words.add(word)

    if len(words) < 50:
        raise ValueError("Word list must contain at least 50 unique words.")

    return words


def play_game(words: set[str], history: GameHistory) -> None:

    secret_word = random.choice(list(words))
    game = Game(secret_word, words)

    print("\nWelcome to Wordle!")
    print(f"Guess the {WORD_LENGTH}-letter word.")
    print(f"You have {MAX_GUESSES} attempts.")

    while not game.is_over:
        guess = input(f"\nAttempt {game.guess_count + 1}/{MAX_GUESSES}: ").strip()

        try:
            result = game.make_guess(guess)
            print(result)

        except CustomException as error:
            print(f"Invalid guess: {error}")
            continue

    if game.is_won:
        print(f"\nCongratulations! You guessed '{secret_word}'.")
    else:
        print(f"\nGame over! The word was '{secret_word}'.")

    history.record_game(
        won=game.is_won,
        attempts=game.guess_count,
        word=secret_word,
    )


def display_stats(history: GameHistory) -> None:

    print("\n========== STATISTICS ==========")
    print(f"Games played: {history.total_games}")
    print(f"Games won: {history.total_wins}")
    print(f"Win percentage: {history.win_percentage:.2f}%")
    print(f"Current streak: {history.current_streak}")
    print(f"Best streak: {history.best_streak}")
    print("================================")


def main() -> None:

    words = load_words()
    history = GameHistory()

    while True:
        play_game(words, history)
        display_stats(history)

        choice = input("\nPlay again? (y/n): ").strip().lower()

        if choice != "y":
            print("\nThanks for playing Wordle!")
            break


if __name__ == "__main__":
    main()
