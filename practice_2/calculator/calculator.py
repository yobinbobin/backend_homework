"""Небольшой калькулятор для практики Git, PEP 8, тестов и отладки."""


def add_numbers(a: float, b: float) -> float:
    """Сложить два числа.

    Args:
        a: Первое слагаемое.
        b: Второе слагаемое.

    Returns:
        Сумма переданных чисел.
    """
    return a + b


def divide(a: float, b: float) -> float:
    """Разделить a на b.

    Raises:
        ValueError: Если делитель равен нулю.
    """
    if b == 0:
        raise ValueError("Деление на ноль запрещено.")
    return a / b


def main() -> None:
    """Продемонстрировать работу обеих функций без исключений."""
    print(f"2 + 3 = {add_numbers(2, 3)}")
    print(f"10 / 2 = {divide(10, 2)}")


if __name__ == "__main__":
    main()
