"""Анализ чётности, знака и принадлежности числа интервалу [10, 50]."""


def analyze_number(number: int) -> tuple[str, str, bool]:
    """Вернуть чётность, знак и признак попадания в диапазон [10, 50]."""
    parity = "чётное" if number % 2 == 0 else "нечётное"
    if number > 0:
        sign = "положительное"
    elif number < 0:
        sign = "отрицательное"
    else:
        sign = "ноль"
    return parity, sign, 10 <= number <= 50


def main() -> None:
    """Запросить число и вывести три его характеристики."""
    try:
        number = int(input("Введите целое число: "))
    except ValueError:
        print("Ошибка: требуется целое число.")
        return
    parity, sign, in_range = analyze_number(number)
    range_description = "входит" if in_range else "не входит"
    print(f"{number}: {parity}, {sign}, {range_description} в [10, 50]")


if __name__ == "__main__":
    main()
