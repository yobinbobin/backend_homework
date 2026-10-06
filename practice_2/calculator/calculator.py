"""Модуль с простыми арифметическими функциями."""


def add_numbers(a: float, b: float) -> float:
    """Складывает два числа.

    Args:
        a (float): Первое слагаемое.
        b (float): Второе слагаемое.

    Returns:
        float: Сумма a и b.
    """
    return a + b


def divide(a: float, b: float) -> float:
    """Делит a на b."""
    return a / b


def main() -> None:
    """Запускает отладку."""
    a = 10
    b = 0
    result = divide(a, b)
    print(f"Результат: {result}")


if __name__ == "__main__":
    main()