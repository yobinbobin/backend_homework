def find_digit(n):
    """Находит цифру на N-й позиции в последовательности 123456789101112...

    Args:
        n (int): Позиция в последовательности (1 ≤ n ≤ 10^9).

    Returns:
        int: Цифра (от 0 до 9), стоящая на позиции n.

    Example:
        >>> find_digit(10)
        1
        >>> find_digit(15)
        2
    """
    # Длина чисел в текущем блоке: 1 для 1-9, 2 для 10-99, 3 для 100-999...
    digits_in_number = 1

    # Сколько чисел в текущем блоке: 9, 90, 900, ...
    count_in_block = 9

    # Первое число блока: 1, 10, 100, ...
    first_number = 1

    # Ищем блок, в который попадает позиция n
    while n > digits_in_number * count_in_block:
        n -= digits_in_number * count_in_block
        digits_in_number += 1
        count_in_block *= 10
        first_number *= 10

    # Определяем, в каком по счёту числе внутри блока находится цифра
    # n - 1 нужно, чтобы корректно работало для первой позиции блока
    number_index = (n - 1) // digits_in_number

    # Само число
    target_number = first_number + number_index

    # Позиция цифры внутри числа (слева направо, 0-индексация)
    digit_index = (n - 1) % digits_in_number

    # Извлекаем цифру и возвращаем как int
    return int(str(target_number)[digit_index])


# Точка входа
n = int(input())
print(find_digit(n))