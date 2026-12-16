"""Подсчёт частот символов без учёта регистра двумя способами."""

from collections import Counter


def count_characters(text: str) -> list[tuple[str, int]]:
    """Вернуть три наиболее частых символа, используя Counter.

    При равной частоте раньше идёт символ, встретившийся первым.
    Пробелы и знаки препинания считаются наравне с буквами.
    """
    return Counter(text.casefold()).most_common(3)


def count_characters_manual(text: str) -> list[tuple[str, int]]:
    """Получить тот же результат с использованием обычного словаря."""
    frequencies: dict[str, int] = {}
    for character in text.casefold():
        frequencies[character] = frequencies.get(character, 0) + 1
    return sorted(
        frequencies.items(),
        key=lambda item: item[1],
        reverse=True,
    )[:3]


def main() -> None:
    """Показать сравнение двух способов анализа введённой строки."""
    text = input("Введите текст: ")
    print("Частоты всех символов:", dict(Counter(text.casefold())))
    print("Counter:", count_characters(text))
    print("Словарь:", count_characters_manual(text))


if __name__ == "__main__":
    main()
