"""Автоматические проверки арифметических операций калькулятора."""

import pytest

from calculator import add_numbers, divide


@pytest.mark.parametrize(
    ("a", "b", "expected"),
    [(2, 3, 5), (-2, -3, -5), (0, 7, 7), (0, 0, 0)],
)
def test_add_numbers(a: float, b: float, expected: float) -> None:
    """Сложение корректно для положительных, отрицательных чисел и нуля."""
    assert add_numbers(a, b) == expected


def test_add_float_numbers() -> None:
    """Результат вещественного сложения сравнивается с допуском."""
    assert add_numbers(0.1, 0.2) == pytest.approx(0.3)


@pytest.mark.parametrize(
    ("a", "b", "expected"),
    [(10, 2, 5), (-9, 3, -3), (0, 7, 0)],
)
def test_divide(a: float, b: float, expected: float) -> None:
    """Деление возвращает ожидаемый результат."""
    assert divide(a, b) == expected


def test_division_by_zero() -> None:
    """Нулевой делитель вызывает понятную ошибку вместо падения."""
    with pytest.raises(ValueError, match="Деление на ноль"):
        divide(10, 0)
