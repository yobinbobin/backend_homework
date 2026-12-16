"""Консольная игра «Виселица» с контролем попыток и повторных букв."""

import secrets

WORDS = ("питон", "сервер", "класс", "функция", "шаблон")
MAX_ERRORS = 6


def masked_word(word: str, guessed: set[str]) -> str:
    """Вернуть слово, скрыв ещё не угаданные буквы символом подчёркивания."""
    return " ".join(letter if letter in guessed else "_" for letter in word)


def is_won(word: str, guessed: set[str]) -> bool:
    """Проверить, что все буквы слова уже названы."""
    return set(word).issubset(guessed)


def check_letter(word: str, guessed: set[str], letter: str) -> bool:
    """Запомнить новую букву и вернуть признак её наличия в слове.

    Raises:
        ValueError: Пустой, повторный или некорректный ответ.
    """
    if len(letter) != 1 or not letter.isalpha():
        raise ValueError("Введи ровно одну букву.")
    if letter in guessed:
        raise ValueError("Эту букву уже называли.")
    guessed.add(letter)
    return letter in word


def play(word: str) -> None:
    """Играть в терминале, пока слово не угадано или не кончились попытки."""
    guessed: set[str] = set()
    errors = 0
    print("Виселица. Угадай слово!")
    while errors < MAX_ERRORS and not is_won(word, guessed):
        print(f"\n{masked_word(word, guessed)}")
        print(f"Осталось ошибок: {MAX_ERRORS - errors}")
        letter = input("Буква: ").strip().casefold()
        try:
            correct = check_letter(word, guessed, letter)
        except ValueError as error:
            print(error)
            continue
        if not correct:
            errors += 1
            print("Нет такой буквы.")
        else:
            print("Есть такая буква!")
    if is_won(word, guessed):
        print(f"Победа! Слово: {word}")
    else:
        print(f"Попытки закончились. Загаданное слово: {word}")


def main() -> None:
    """Выбрать случайное слово и начать игру."""
    play(secrets.choice(WORDS))


if __name__ == "__main__":
    main()
