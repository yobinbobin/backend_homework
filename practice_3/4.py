"""Практика 4: симулятор управления космическим кораблём."""


class SpaceShip:
    """Корабль с запасом топлива, прочностью корпуса и скоростью."""

    def __init__(self, fuel: int, hull: int = 100, speed: int = 0) -> None:
        """Инициализировать состояние корабля."""
        if fuel < 0 or not 0 <= hull <= 100 or speed < 0:
            raise ValueError("Некорректные параметры корабля.")
        self.fuel = fuel
        self.hull = hull
        self.speed = speed

    def accelerate(self, amount: int) -> None:
        """Увеличить скорость, расходуя топливо."""
        if amount <= 0 or amount > self.fuel:
            raise ValueError("Недостаточно топлива или неверное ускорение.")
        self.fuel -= amount
        self.speed += amount

    def damage(self, amount: int) -> None:
        """Уменьшить прочность корпуса до минимального значения ноль."""
        if amount < 0:
            raise ValueError("Повреждение не может быть отрицательным.")
        self.hull = max(0, self.hull - amount)

    def repair(self, amount: int) -> None:
        """Восстановить корпус, не превышая 100 процентов."""
        if amount < 0:
            raise ValueError("Ремонт не может быть отрицательным.")
        self.hull = min(100, self.hull + amount)


class CrewMember:
    """Член экипажа с ролью, здоровьем и набором навыков."""

    def __init__(
        self, name: str, role: str, skills: list[str], health: int = 100
    ) -> None:
        """Сохранить данные члена экипажа."""
        if not 0 <= health <= 100:
            raise ValueError("Здоровье должно быть от 0 до 100.")
        self.name = name
        self.role = role
        self.skills = skills.copy()
        self.health = health

    def injure(self, amount: int) -> None:
        """Уменьшить здоровье при происшествии."""
        if amount < 0:
            raise ValueError("Урон не может быть отрицательным.")
        self.health = max(0, self.health - amount)

    def can(self, skill: str) -> bool:
        """Проверить наличие навыка и способность выполнять работу."""
        return self.health > 0 and skill in self.skills


class Mission:
    """Миссия с целями, экипажем, ресурсами и событиями."""

    def __init__(
        self, ship: SpaceShip, crew: list[CrewMember],
        goals: list[str], resources: dict[str, int]
    ) -> None:
        """Задать корабль, команду, цели и расходуемые ресурсы."""
        if any(value < 0 for value in resources.values()):
            raise ValueError("Ресурсы не могут быть отрицательными.")
        self.ship = ship
        self.crew = crew.copy()
        self.goals = goals.copy()
        self.resources = resources.copy()
        self.completed_goals: list[str] = []
        self.events = {
            "asteroid": 20,
            "accident": 30,
        }

    def complete_goal(self, goal: str) -> None:
        """Отметить выполненную цель миссии."""
        if goal not in self.goals:
            raise ValueError("Неизвестная цель.")
        if self.ship.hull == 0:
            raise ValueError("Корабль разрушен.")
        if goal not in self.completed_goals:
            self.completed_goals.append(goal)

    def handle_event(self, event: str) -> None:
        """Обработать столкновение с астероидом или аварию."""
        if event not in self.events:
            raise ValueError("Неизвестное событие.")
        self.ship.damage(self.events[event])
        if event == "accident":
            for member in self.crew:
                member.injure(10)

    def repair_ship(self) -> bool:
        """Починить корабль, используя навык инженера и ремонтный набор."""
        if self.resources.get("repair_kits", 0) <= 0:
            return False
        if not any(member.can("repair") for member in self.crew):
            return False
        if self.ship.hull == 0 or self.ship.hull == 100:
            return False
        self.resources["repair_kits"] -= 1
        self.ship.repair(25)
        return True

    def is_successful(self) -> bool:
        """Проверить, выполнены ли цели и сохранился ли корабль."""
        return self.ship.hull > 0 and all(
            goal in self.completed_goals for goal in self.goals
        )


def main() -> None:
    """Продемонстрировать полёт, аварию, ремонт и завершение миссии."""
    ship = SpaceShip(fuel=100)
    crew = [
        CrewMember("Анна", "Пилот", ["navigation"]),
        CrewMember("Иван", "Инженер", ["repair"]),
    ]
    mission = Mission(ship, crew, ["Достичь орбиты"], {"repair_kits": 2})
    ship.accelerate(20)
    mission.handle_event("asteroid")
    mission.repair_ship()
    mission.complete_goal("Достичь орбиты")
    print(f"Топливо: {ship.fuel}; корпус: {ship.hull}; скорость: {ship.speed}")
    print(f"Миссия завершена: {mission.is_successful()}")


if __name__ == "__main__":
    main()
