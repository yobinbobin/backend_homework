"""Проверки заданий по функциям и обработке граничных случаев."""

import string

import pytest


@pytest.mark.parametrize(
    ("text", "shift", "expected"),
    [
        ("xyz", 3, "abc"),
        ("Привет, Ёж!", 1, "Рсйгжу, Жз!"),
        ("aAяЯ", 1, "bBаА"),
        ("abc 123", 0, "abc 123"),
    ],
)
def test_caesar(load_script, text, shift, expected):
    """Шифрование сохраняет регистр и циклически сдвигает алфавиты."""
    task = load_script(3, 1)
    result = task.caesar_cipher(text, shift)
    assert result == expected
    assert task.caesar_cipher(result, -shift) == text


@pytest.mark.parametrize(
    ("score", "expected"),
    [
        (52, "Вы в тройке победителей!"),
        (48, "Вы в тройке победителей!"),
        (41, "Вы в тройке победителей!"),
        (38, "Вы не попали в тройку победителей."),
    ],
)
def test_winners(load_script, capsys, score, expected):
    """Ранг определяется без изменения списка баллов."""
    task = load_script(3, 2)
    scores = [20, 48, 52, 38, 36, 13, 7, 41]
    old = scores.copy()
    assert task.check_winners(scores, score) is None
    assert capsys.readouterr().out.strip() == expected
    assert scores == old


def test_small_olympiad(load_script, capsys):
    """При двух участниках оба действительно входят в тройку."""
    load_script(3, 2).check_winners([3, 5], 3)
    assert "в тройке" in capsys.readouterr().out


def test_pack_report(load_script, capsys):
    """Проверка всех четырёх вариантов фасовки."""
    task = load_script(3, 3)
    task.print_pack_report(15)
    lines = capsys.readouterr().out.splitlines()
    assert lines[0] == "15 - расфасуем по 3 или по 5"
    assert lines[5] == "10 - расфасуем по 5"
    assert lines[6] == "9 - расфасуем по 3"
    assert lines[-1] == "1 - не заказываем!"


@pytest.mark.parametrize(
    ("settings", "allowed"),
    [
        ({"lower": True, "upper": False, "digits": False,
          "special": False}, string.ascii_lowercase),
        ({"lower": False, "upper": True, "digits": True,
          "special": True}, string.ascii_uppercase + string.digits
         + "!@#$%^&*"),
    ],
)
def test_password_settings(load_script, settings, allowed):
    """Генератор не включает отключённые типы символов."""
    task = load_script(3, 4)
    for _ in range(20):
        password = task.generate_password(20, **settings)
        assert len(password) == 20
        assert set(password).issubset(set(allowed))
        if settings["upper"]:
            assert any(char.isupper() for char in password)
        if settings["digits"]:
            assert any(char.isdigit() for char in password)
        if settings["special"]:
            assert any(char in "!@#$%^&*" for char in password)


@pytest.mark.parametrize("value", [1, 4, 9, 42, 99, 2023, 3999])
def test_roman_roundtrip(load_script, value):
    """Каноническая римская запись преобразуется в обе стороны."""
    task = load_script(3, 5)
    assert task.roman_to_int(task.int_to_roman(value)) == value


@pytest.mark.parametrize("bad", ["", "IIII", "VX", "IC", "MMMM", "ABC"])
def test_invalid_roman(load_script, bad):
    """Ошибочные римские числа не принимаются без проверки."""
    with pytest.raises(ValueError):
        load_script(3, 5).roman_to_int(bad)


def test_hangman_helpers(load_script):
    """Повтор буквы не должен списывать ещё одну попытку."""
    task = load_script(3, 6)
    guessed = set()
    assert task.masked_word("кот", guessed) == "_ _ _"
    assert task.check_letter("кот", guessed, "к")
    assert task.masked_word("кот", guessed) == "к _ _"
    with pytest.raises(ValueError):
        task.check_letter("кот", guessed, "к")
    assert not task.is_won("кот", guessed)
    guessed.update({"о", "т"})
    assert task.is_won("кот", guessed)
