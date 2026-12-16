"""Практика 2: полиморфизм транспортных средств."""


class Vehicle:
    """Базовое транспортное средство."""

    def __init__(self, brand: str) -> None:
        """Сохранить марку транспортного средства."""
        self.brand = brand

    def description(self) -> str:
        """Вернуть общее описание транспортного средства."""
        return f"Транспортное средство марки {self.brand}"


class Car(Vehicle):
    """Автомобиль."""

    def description(self) -> str:
        """Вернуть описание автомобиля."""
        return f"Автомобиль {self.brand} ездит по дорогам."


class Bicycle(Vehicle):
    """Велосипед."""

    def description(self) -> str:
        """Вернуть описание велосипеда."""
        return f"Велосипед {self.brand} приводится в движение педалями."


class Airplane(Vehicle):
    """Самолёт."""

    def description(self) -> str:
        """Вернуть описание самолёта."""
        return f"Самолёт {self.brand} летает по воздуху."


def main() -> None:
    """Вызвать одинаковый метод у объектов разных классов."""
    vehicles = [
        Vehicle("Транспорт"),
        Car("Toyota"),
        Bicycle("Stels"),
        Airplane("Boeing"),
    ]
    for vehicle in vehicles:
        print(vehicle.description())


if __name__ == "__main__":
    main()
