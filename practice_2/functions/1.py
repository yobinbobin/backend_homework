"""Шифр Цезаря для английских и русских букв, включая Ё."""

import string

ALPHABETS = (
    string.ascii_lowercase,
    string.ascii_uppercase,
    "абвгдеёжзийклмнопрстуфхцчшщъыьэюя",
    "АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ",
)


def caesar_cipher(text: str, shift: int) -> str:
    """Сместить каждую букву в её алфавите по кругу.

    Язык определяется для каждого символа автоматически.
    Пробелы, цифры и пунктуация сохраняются.
    Отрицательный сдвиг выполняет дешифрование.
    """
    result = []
    for character in text:
        for alphabet in ALPHABETS:
            index = alphabet.find(character)
            if index != -1:
                result.append(alphabet[(index + shift) % len(alphabet)])
                break
        else:
            result.append(character)
    return "".join(result)


def encoder(text: str, shift: int) -> str:
    """Совместимость с исходным названием функции."""
    return caesar_cipher(text, shift)


def main() -> None:
    """Спросить действие, текст и величину сдвига."""
    action = input("Шифровать [1] или расшифровать [2]? ").strip()
    if action not in {"1", "2"}:
        print("Ошибка: выбери 1 или 2.")
        return
    text = input("Текст: ")
    try:
        shift = int(input("Сдвиг: "))
    except ValueError:
        print("Ошибка: сдвиг должен быть целым.")
        return
    signed_shift = shift if action == "1" else -shift
    print(caesar_cipher(text, signed_shift))


if __name__ == "__main__":
    main()
