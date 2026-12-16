"""Регрессионные проверки шести заданий первой практики."""

import collections
import string

import pytest


@pytest.mark.parametrize(
    ("celsius", "fahrenheit", "kelvin"),
    [(0, 32, 273.15), (100, 212, 373.15), (-40, -40, 233.15)],
)
def test_temperature(load_script, celsius, fahrenheit, kelvin):
    """Конвертер применяет обе формулы без ошибок округления."""
    task = load_script(1, 1)
    result = task.convert_temperature(celsius)
    assert result == pytest.approx((fahrenheit, kelvin))


def test_absolute_zero(load_script):
    """Температура ниже абсолютного нуля отклоняется."""
    with pytest.raises(ValueError):
        load_script(1, 1).convert_temperature(-274)


@pytest.mark.parametrize(
    ("number", "expected"),
    [(0, ("чётное", "ноль", False)),
     (-3, ("нечётное", "отрицательное", False)),
     (10, ("чётное", "положительное", True)),
     (50, ("чётное", "положительное", True)),
     (51, ("нечётное", "положительное", False))],
)
def test_number(load_script, number, expected):
    """Проверяются границы, ноль и отрицательные числа."""
    assert load_script(1, 2).analyze_number(number) == expected


def test_eight_character_password(load_script):
    """Пароль соответствует составу из лекции во многих запусках."""
    task = load_script(1, 3)
    for _ in range(100):
        password = task.generate_password()
        assert len(password) == 8
        assert sum(char in string.ascii_uppercase for char in password) == 3
        assert sum(char in string.digits for char in password) == 3
        assert sum(char in task.SPECIAL_CHARACTERS for char in password) == 2


@pytest.mark.parametrize("text", ["", "АаБбв", "Hello HELLO!", "!!! aA"])
def test_character_counts(load_script, text):
    """Ручной алгоритм совпадает с библиотечным."""
    task = load_script(1, 4)
    expected = collections.Counter(text.casefold()).most_common(3)
    assert task.count_characters(text) == expected
    assert task.count_characters_manual(text) == expected


@pytest.mark.parametrize(
    ("n", "expected"),
    [(0, []), (1, []), (2, [2]), (10, [2, 3, 5, 7]),
     (30, [2, 3, 5, 7, 11, 13, 17, 19, 23, 29])],
)
def test_sieve(load_script, n, expected):
    """Решето правильно исключает единицу и составные числа."""
    assert load_script(1, 5).sieve_of_eratosthenes(n) == expected


@pytest.mark.parametrize(
    ("position", "digit"),
    [(1, 1), (9, 9), (10, 1), (11, 0), (12, 1),
     (15, 2), (189, 9), (190, 1)],
)
def test_digit(load_script, position, digit):
    """Правильно обрабатываются переходы между блоками чисел."""
    assert load_script(1, 6).find_digit(position) == digit


def test_digit_large(load_script):
    """Большая позиция не требует хранения всей последовательности."""
    task = load_script(1, 6)
    value = task.find_digit(10**9)
    assert isinstance(value, int) and 0 <= value <= 9
    with pytest.raises(ValueError):
        task.find_digit(0)
