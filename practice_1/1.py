"""Перевод температуры из градусов Цельсия в Фаренгейты и Кельвины."""


def convert_temperature(celsius: float) -> tuple[float, float]:
    """Вернуть температуру в °F и K.

    Args:
        celsius: Температура в градусах Цельсия.

    Returns:
        Кортеж (Фаренгейты, Кельвины).

    Raises:
        ValueError: Температура ниже абсолютного нуля.
    """
    if celsius < -273.15:
        raise ValueError("Температура не может быть ниже -273,15 °C.")
    return celsius * 9 / 5 + 32, celsius + 273.15


def main() -> None:
    """Прочитать температуру и напечатать результат преобразования."""
    try:
        celsius = float(input("Температура в °C: "))
        fahrenheit, kelvin = convert_temperature(celsius)
    except ValueError as error:
        print(f"Ошибка ввода: {error}")
        return
    print(f"{celsius:.2f}°C = {fahrenheit:.2f}°F")
    print(f"{celsius:.2f}°C = {kelvin:.2f} K")


if __name__ == "__main__":
    main()
