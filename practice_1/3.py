import random
import string


def generate_password() -> str:
    """Генерирует пароль из 8 символов.

    Состав пароля:
        - 3 заглавные буквы латинского алфавита (без повторов)
        - 3 цифры (повторы допускаются)
        - 2 специальных символа из набора !@#$%^&* (повторы допускаются)

    Returns:
        str: Сгенерированный пароль длиной 8 символов.
    """
    # 3 случайные заглавные буквы (random.sample гарантирует уникальность)
    chars = random.sample(string.ascii_uppercase, 3)

    # 3 случайные цифры (random.choices допускает повторы)
    chars += random.choices(string.digits, k=3)

    # 2 случайных специальных символа
    chars += random.choices("!@#$%^&*", k=2)

    # Перемешиваем символы, чтобы порядок был случайным
    random.shuffle(chars)

    # Объединяем список символов в строку
    return "".join(chars)


if __name__ == "__main__":
    print(generate_password())