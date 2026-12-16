"""Цифра на N-й позиции в бесконечной записи 123456789101112..."""


def find_digit(position: int) -> int:
    """Найти цифру в позиции position без формирования длинной строки.

    Позиции нумеруются с единицы. Время: O(log(position)).
    """
    if position < 1:
        raise ValueError("Номер позиции должен быть положительным.")

    width = 1
    count = 9
    first = 1
    while position > width * count:
        position -= width * count
        width += 1
        count *= 10
        first *= 10

    number = first + (position - 1) // width
    index = (position - 1) % width
    return int(str(number)[index])


def main() -> None:
    """Получить позицию из терминала и напечатать найденную цифру."""
    try:
        position = int(input("Введите N: "))
        print(find_digit(position))
    except ValueError as error:
        print(f"Ошибка: {error}")


if __name__ == "__main__":
    main()
