"""Генератор паролей: 3 заглавные буквы, 3 цифры и 2 спецсимвола."""

import secrets
import string

SPECIAL_CHARACTERS = "!@#$%^&*"
RNG = secrets.SystemRandom()


def generate_password() -> str:
    """Создать перемешанный восьмисимвольный пароль указанного состава.

    Returns:
        Пароль с тремя заглавными буквами, тремя цифрами и
        двумя символами из SPECIAL_CHARACTERS.
    """
    characters = (
        [RNG.choice(string.ascii_uppercase) for _ in range(3)]
        + [RNG.choice(string.digits) for _ in range(3)]
        + [RNG.choice(SPECIAL_CHARACTERS) for _ in range(2)]
    )
    RNG.shuffle(characters)
    return "".join(characters)


def main() -> None:
    """Показать сгенерированный пароль."""
    print(generate_password())


if __name__ == "__main__":
    main()
