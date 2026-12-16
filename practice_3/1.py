"""Практика 1: расчёт зарплат сотрудников с помощью наследования."""


class Employee:
    """Сотрудник компании с фиксированным окладом."""

    def __init__(self, name: str, salary: float) -> None:
        """Сохранить имя и базовый оклад."""
        if salary < 0:
            raise ValueError("Оклад не может быть отрицательным.")
        self.name = name
        self.salary = salary

    def calculate_salary(self) -> float:
        """Вернуть базовый оклад сотрудника."""
        return self.salary


class Manager(Employee):
    """Менеджер получает оклад и премию."""

    def __init__(self, name: str, salary: float, bonus: float) -> None:
        """Добавить размер премии к базовым данным."""
        super().__init__(name, salary)
        if bonus < 0:
            raise ValueError("Премия не может быть отрицательной.")
        self.bonus = bonus

    def calculate_salary(self) -> float:
        """Рассчитать зарплату менеджера с учётом премии."""
        return super().calculate_salary() + self.bonus


class Developer(Employee):
    """Разработчик получает доплату за дополнительные часы."""

    def __init__(
        self, name: str, salary: float, hours: int, hourly_rate: float
    ) -> None:
        """Сохранить число дополнительных часов и ставку."""
        super().__init__(name, salary)
        if hours < 0 or hourly_rate < 0:
            raise ValueError("Часы и ставка не могут быть отрицательными.")
        self.hours = hours
        self.hourly_rate = hourly_rate

    def calculate_salary(self) -> float:
        """Рассчитать оклад с оплатой дополнительных часов."""
        return super().calculate_salary() + self.hours * self.hourly_rate


def main() -> None:
    """Вывести зарплаты сотрудников трёх типов."""
    employees = [
        Employee("Иван", 40000),
        Manager("Пётр", 60000, 15000),
        Developer("Алексей", 50000, 10, 1000),
    ]
    for employee in employees:
        print(f"{employee.name}: {employee.calculate_salary():.2f} руб.")


if __name__ == "__main__":
    main()
