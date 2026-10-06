"""Тесты для модуля calculator."""

import pytest

from calculator import add_numbers


def test_add_positive_numbers() -> None:
    """Проверяет сложение двух положительных чисел."""
    assert add_numbers(2, 3) == 5


def test_add_negative_numbers() -> None:
    """Проверяет сложение двух отрицательных чисел."""
    assert add_numbers(-2, -3) == -5


def test_add_zero() -> None:
    """Проверяет сложение с нулём."""
    assert add_numbers(0, 7) == 7


def test_add_floats() -> None:
    """Проверяет сложение чисел с плавающей точкой."""
    assert add_numbers(0.1, 0.2) == pytest.approx(0.3)
