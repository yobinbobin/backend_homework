"""Перевод целых чисел в классическую римскую запись и обратно."""

ROMAN_VALUES = (
    (1000, "M"), (900, "CM"), (500, "D"), (400, "CD"),
    (100, "C"), (90, "XC"), (50, "L"), (40, "XL"),
    (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I"),
)
SINGLE_VALUES = {"I": 1, "V": 5, "X": 10, "L": 50,
                 "C": 100, "D": 500, "M": 1000}


def int_to_roman(number: int) -> str:
    """Представить число от 1 до 3999 римскими цифрами.

    Raises:
        ValueError: Число выходит за пределы классической записи.
    """
    if not isinstance(number, int) or isinstance(number, bool):
        raise ValueError("Нужно целое число.")
    if not 1 <= number <= 3999:
        raise ValueError("Число должно находиться в интервале [1, 3999].")

    parts = []
    for value, numeral in ROMAN_VALUES:
        count, number = divmod(number, value)
        parts.append(numeral * count)
    return "".join(parts)


def roman_to_int(roman: str) -> int:
    """Преобразовать корректную каноническую римскую запись в int.

    Raises:
        ValueError: Пустая, неизвестная или неканоническая запись.
    """
    if not isinstance(roman, str) or not roman:
        raise ValueError("Необходимо указать римское число.")

    roman = roman.upper()
    if any(character not in SINGLE_VALUES for character in roman):
        raise ValueError("Недопустимый римский символ.")

    result = 0
    for index, character in enumerate(roman):
        value = SINGLE_VALUES[character]
        if index + 1 < len(roman):
            if value < SINGLE_VALUES[roman[index + 1]]:
                result -= value
                continue
        result += value

    if not 1 <= result <= 3999 or int_to_roman(result) != roman:
        raise ValueError("Некорректная римская запись.")
    return result


def main() -> None:
    """Показать конвертацию в обе стороны из примеров лекции."""
    for roman in ["IV", "IX", "XLII", "XCIX", "MMXXIII"]:
        value = roman_to_int(roman)
        print(f"{roman} = {value} = {int_to_roman(value)}")


if __name__ == "__main__":
    main()
