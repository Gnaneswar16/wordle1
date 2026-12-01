from collections import Counter

MAX_GUESSES = 6
WORD_LENGTH = 5


class GuessResult:
    def __init__(self, guess: str, statuses: list[str]) -> None:
        valid_statuses = {"correct", "present", "absent"}

        if len(statuses) != WORD_LENGTH:
            raise ValueError(f"Expected {WORD_LENGTH} statuses, got {len(statuses)}.")

        if any(status not in valid_statuses for status in statuses):
            raise ValueError("Invalid status provided.")

        self.guess = guess
        self.statuses = statuses.copy()

    def __str__(self) -> str:

        symbols = {
            "correct": "✓",
            "present": "~",
            "absent": "✗",
        }

        letters = "  ".join(self.guess.upper())
        results = "  ".join(symbols[status] for status in self.statuses)

        return f"{letters}\n{results}"


def evaluate_guess(secret: str, guess: str) -> GuessResult:
    if len(secret) != WORD_LENGTH or len(guess) != WORD_LENGTH:
        raise ValueError("Secret and guess must contain exactly 5 letters.")

    statuses = ["absent"] * WORD_LENGTH

    remaining_letters = Counter(secret)

    for index in range(WORD_LENGTH):
        if guess[index] == secret[index]:
            statuses[index] = "correct"
            remaining_letters[guess[index]] -= 1

    for index in range(WORD_LENGTH):
        if statuses[index] == "correct":
            continue

        letter = guess[index]

        if remaining_letters[letter] > 0:
            statuses[index] = "present"
            remaining_letters[letter] -= 1

    return GuessResult(guess, statuses)

class CustomException(Exception):
    pass

class Game:
    def __init__(self, secret_word: str, word_list: set[str]) -> None:
        self.secret_word = secret_word.lower()
        self.word_list = {word.lower() for word in word_list}
        self.guesses: list[GuessResult] = []

        if len(self.secret_word) != WORD_LENGTH:
            raise ValueError(f"Secret word must contain exactly {WORD_LENGTH} letters.")

        if self.secret_word not in self.word_list:
            raise ValueError("Secret word must exist in the word list.")

    def make_guess(self, word: str) -> GuessResult:
        word = word.lower()

        try:
            if self.is_over:
                raise RuntimeError("The game is already over.")

            if word != word.strip():
                raise ValueError("Guess cannot contain surrounding spaces.")

            if len(word) != WORD_LENGTH:
                raise ValueError(f"Guess must contain exactly {WORD_LENGTH} letters.")

            if word not in self.word_list:
                raise ValueError("Word is not in the word list.")

            result = evaluate_guess(self.secret_word, word)

            self.guesses.append(result)

            return result

        except Exception as error:
            raise CustomException(str(error)) from error

    @property
    def guess_count(self) -> int:
        return len(self.guesses)

    @property
    def is_won(self) -> bool:
        return any(result.guess == self.secret_word for result in self.guesses)

    @property
    def is_over(self) -> bool:
        return self.is_won or self.guess_count >= MAX_GUESSES
