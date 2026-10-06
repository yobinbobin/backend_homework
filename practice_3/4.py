"""Генератор паролей с настраиваемыми параметрами."""

import random
import string


def start_of_program() -> None:
    """Запрашивает параметры пароля и запускает генерацию."""
    print("Привет, это генератор паролей\n"
          "Ответь на пару вопросов про свой будущий пароль\n")

    register = int(input(
        "Какого регистра должны быть буквы?\n"
        "(0 - только нижнего, 1 - только верхнего, 2 - любого) "
    ))
    need_special = int(input(
        'В пароле нужны специальные символы "!@#$%^&*" ? (Да - 1 / Нет - 0) '
    ))
    need_digits = int(input(
        "В пароле нужны цифры? (Да - 1 / Нет - 0) "
    ))
    password_length = int(input("Укажите длину желаемого пароля: "))

    generate_password(register, need_special, need_digits, password_length)


def generate_password(
    register: int,
    need_special: int,
    need_digits: int,
    password_length: int,
) -> None:
    """Генерирует и печатает пароль ровно заданной длины.

    Args:
        register (int): Регистр букв (0 — нижний, 1 — верхний, 2 — любой).
        need_special (int): 1 — добавить спецсимволы, 0 — не добавлять.
        need_digits (int): 1 — добавить цифры, 0 — не добавлять.
        password_length (int): Желаемая длина пароля.

    Returns:
        None: Функция только печатает пароль.
    """
    # Минимальные количества каждого типа символов
    min_letters = 1
    min_digits = 1 if need_digits else 0
    min_special = 1 if need_special else 0

    # Проверяем, что длины хватает на все обязательные минимумы
    if password_length < min_letters + min_digits + min_special:
        print("Пароль слишком короткий для заданных параметров.")
        return

    # Сколько символов остаётся после обязательных минимумов
    extra = password_length - min_letters - min_digits - min_special

    # Список категорий, между которыми распределяем «лишние» символы
    categories = ["letters"]
    if need_digits:
        categories.append("digits")
    if need_special:
        categories.append("special")

    # Случайно распределяем extra между категориями
    extras = {"letters": 0, "digits": 0, "special": 0}
    remaining = extra
    for i, cat in enumerate(categories):
        if i == len(categories) - 1:
            # Последней категории отдаём всё, что осталось
            extras[cat] = remaining
        else:
            extras[cat] = random.randint(0, remaining)
            remaining -= extras[cat]

    letters_count = min_letters + extras["letters"]
    digits_count = min_digits + extras["digits"]
    special_count = min_special + extras["special"]

    # Собираем пароль
    password = generate_letters(register, letters_count)

    if digits_count:
        password += random.choices(string.digits, k=digits_count)

    if special_count:
        password += random.choices("!@#$%^&*", k=special_count)

    # Перемешиваем и печатаем
    random.shuffle(password)
    password_str = "".join(password)
    print(password_str, len(password_str))


def generate_letters(register: int, letters_count: int) -> list[str]:
    """Генерирует список случайных букв указанного регистра.

    Args:
        register (int): 0 — нижний регистр, 1 — верхний, 2 — смешанный.
        letters_count (int): Сколько букв сгенерировать.

    Returns:
        list[str]: Список случайных букв.
    """
    if register == 0:
        return random.choices(string.ascii_lowercase, k=letters_count)

    if register == 1:
        return random.choices(string.ascii_uppercase, k=letters_count)

    # register == 2: смешанный регистр
    if letters_count == 1:
        alphabet = random.choice(
            [string.ascii_uppercase, string.ascii_lowercase]
        )
        return random.choices(alphabet, k=1)

    # letters_count >= 2: гарантированно есть хотя бы одна буква каждого регистра
    upper_count = random.randint(1, letters_count - 1)
    return (
        random.choices(string.ascii_uppercase, k=upper_count)
        + random.choices(string.ascii_lowercase, k=letters_count - upper_count)
    )


# Точка входа (заодно убрал бесконечный цикл — было while)
if __name__ == "__main__":
    start_of_program()