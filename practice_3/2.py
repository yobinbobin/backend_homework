"""Проверка попадания участника олимпиады в тройку лидеров."""


def check_winners(scores: list[int], student_score: int) -> None:
    """Напечатать, находится ли балл участника среди трёх максимальных.

    Args:
        scores: Баллы участников (по условию все различны).
        student_score: Балл Стаса, обязательно присутствует в scores.

    Raises:
        ValueError: Балл Стаса не найден в таблице участников.

    Returns:
        None: Выводит строку строго в соответствии с условием.
    """
    if student_score not in scores:
        raise ValueError("Балл Стаса отсутствует в списке участников.")

    higher_scores = sum(score > student_score for score in scores)
    if higher_scores < 3:
        print("Вы в тройке победителей!")
    else:
        print("Вы не попали в тройку победителей.")


def main() -> None:
    """Проверить функцию на небольшом примере."""
    scores = [20, 48, 52, 38, 36, 13, 7, 41]
    check_winners(scores, 48)


if __name__ == "__main__":
    main()
