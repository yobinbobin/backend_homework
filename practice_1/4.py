from collections import Counter


def count_chars_manual(text: str) -> list[tuple[str, int]]:
    """Подсчитывает частоту символов вручную (без Counter).

    Args:
        text: Входная строка.

    Returns:
        list[tuple[str, int]]: Топ-3 самых частых символов в виде
        списка кортежей (символ, количество), отсортированных по убыванию.
    """
    # Считаем количество вхождений каждого символа
    symb_count: dict[str, int] = {}
    for char in text:
        symb_count[char] = symb_count.get(char, 0) + 1

    # Сортируем по убыванию частоты и берём топ-3
    sorted_chars = sorted(symb_count.items(), key=lambda item: item[1], reverse=True)
    return sorted_chars[:3]


def count_chars(text: str) -> list[tuple[str, int]]:
    """Подсчитывает частоту символов с помощью collections.Counter.

    Args:
        text: Входная строка.

    Returns:
        list[tuple[str, int]]: Топ-3 самых частых символов.
    """
    return Counter(text).most_common(3)


if __name__ == "__main__":
    user_input = input("Введите строку: ").lower()

    print("Через Counter:", count_chars(user_input))
    print("Вручную:", count_chars_manual(user_input))