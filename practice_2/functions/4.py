"""Настраиваемый криптографически стойкий генератор паролей."""

import secrets
import string

SPECIAL_CHARACTERS = "!@#$%^&*"
RNG = secrets.SystemRandom()


def generate_password(
    length: int,
    lower: bool = True,
    upper: bool = True,
    digits: bool = True,
    special: bool = False,
) -> str:
    """Создать пароль с обязательным символом каждой выбранной категории.

    Args:
        length: Итоговая длина пароля.
        lower: Использовать строчные латинские буквы.
        upper: Использовать заглавные латинские буквы.
        digits: Использовать цифры.
        special: Использовать специальные символы.

    Raises:
        ValueError: Неверная длина или не выбраны группы символов.
    """
    groups = []
    if lower:
        groups.append(string.ascii_lowercase)
    if upper:
        groups.append(string.ascii_uppercase)
    if digits:
        groups.append(string.digits)
    if special:
        groups.append(SPECIAL_CHARACTERS)

    if not groups:
        raise ValueError("Выбери хотя бы одну группу символов.")
    if length < len(groups):
        raise ValueError("Длина меньше количества выбранных групп.")

    alphabet = "".join(groups)
    characters = [RNG.choice(group) for group in groups]
    characters.extend(
        RNG.choice(alphabet) for _ in range(length - len(groups))
    )
    RNG.shuffle(characters)
    return "".join(characters)


def ask_yes_no(message: str) -> bool:
    """Считать ответ пользователя на вопрос о наличии категории."""
    while True:
        answer = input(f"{message} [д/н]: ").strip().casefold()
        if answer in {"д", "да", "y", "yes"}:
            return True
        if answer in {"н", "нет", "n", "no"}:
            return False
        print("Введи «д» или «н».")


def main() -> None:
    """Предложить настройки и вывести готовый пароль."""
    print("Генератор паролей")
    lower = ask_yes_no("Строчные буквы?")
    upper = ask_yes_no("Заглавные буквы?")
    digits = ask_yes_no("Цифры?")
    special = ask_yes_no("Специальные символы?")
    try:
        length = int(input("Длина пароля: "))
        password = generate_password(length, lower, upper, digits, special)
    except ValueError as error:
        print(f"Ошибка: {error}")
        return
    print(f"Новый пароль: {password}")


if __name__ == "__main__":
    main()
