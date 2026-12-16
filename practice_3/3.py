"""Отчёт о фасовке пирожных по коробкам на 3 и 5 штук."""


def print_pack_report(number: int) -> None:
    """Напечатать возможность фасовки для всех количеств от number до 1.

    Args:
        number: Целое положительное число, строго больше единицы.

    Raises:
        ValueError: При number <= 1.
    """
    if number <= 1:
        raise ValueError("Количество должно быть больше единицы.")

    for count in range(number, 0, -1):
        if count % 15 == 0:
            result = "расфасуем по 3 или по 5"
        elif count % 5 == 0:
            result = "расфасуем по 5"
        elif count % 3 == 0:
            result = "расфасуем по 3"
        else:
            result = "не заказываем!"
        print(f"{count} - {result}")


def main() -> None:
    """Запросить верхнюю границу и вывести полный отчёт."""
    try:
        number = int(input("Сколько пирожных рассматриваем? "))
        print_pack_report(number)
    except ValueError as error:
        print(f"Ошибка: {error}")


if __name__ == "__main__":
    main()
