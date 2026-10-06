"""Шифр Цезаря для английского и русского алфавитов.

Шифрует или дешифрует текст, сдвигая каждый символ на заданное
количество позиций внутри его алфавита.
"""

import string


# Пары (алфавит, длина) для всех поддерживаемых алфавитов
ALPHABETS = [
    (string.ascii_lowercase, 26),
    (string.ascii_uppercase, 26),
    ('абвгдеёжзийклмнопрстуфхцчшщъыьэюя', 33),
    ('АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ', 33),
]


def encoder(text, shift):
    """Шифрует или дешифрует текст сдвигом по алфавиту.

    Для каждого символа ищет подходящий алфавит и сдвигает символ
    на shift позиций (с циклическим переходом через край).

    Args:
        text (str): Исходный текст.
        shift (int): Величина сдвига. Положительный — шифрование,
            отрицательный — дешифрование.

    Returns:
        str: Преобразованный текст той же длины.
    """
    chars = list(text)

    for i in range(len(text)):
        for alphabet, length in ALPHABETS:
            if chars[i] in alphabet:
                new_index = (alphabet.find(chars[i]) + shift) % length
                chars[i] = alphabet[new_index]
                break

    return ''.join(chars)


# Точка входа
while __name__ == '__main__':
    action = input("Что хотите, шифровать или дешифровать? \n(Шифровать - 1 / Дешифровать - 0): ")
    text = input("Введите текст: ")
    shift = int(input("Введите сдвиг: "))

    if action == "0":
        shift *= -1

    print("Вот что получилось: '" + encoder(text, shift) + "'")