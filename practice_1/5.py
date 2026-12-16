"""Поиск всех простых чисел из [2, N] решетом Эратосфена."""


def sieve_of_eratosthenes(limit: int) -> list[int]:
    """Вернуть список простых чисел, не превышающих limit.

    Args:
        limit: Правая граница диапазона, включительно.

    Returns:
        Простые числа по возрастанию; пустой список при limit < 2.
    """
    if limit < 2:
        return []
    is_prime = bytearray(b"\x01") * (limit + 1)
    is_prime[0:2] = b"\x00\x00"
    for divisor in range(2, int(limit**0.5) + 1):
        if is_prime[divisor]:
            start = divisor * divisor
            is_prime[start:limit + 1:divisor] = (
                b"\x00" * ((limit - start) // divisor + 1)
            )
    return [number for number in range(2, limit + 1)
            if is_prime[number]]


def main() -> None:
    """Считать границу и вывести простые числа."""
    try:
        limit = int(input("Введите N: "))
    except ValueError:
        print("Ошибка: требуется целое число.")
        return
    print(sieve_of_eratosthenes(limit))


if __name__ == "__main__":
    main()
