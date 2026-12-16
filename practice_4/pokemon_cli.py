"""Практика #1: получение информации о покемоне через PokéAPI."""

from catalog.api import ExternalAPIError, first_pokemon, get_pokemon


def main() -> None:
    """Показать 20 покемонов и характеристики выбранного."""
    try:
        names = first_pokemon()
        print("Первые 20 покемонов:")
        for index, name in enumerate(names, start=1):
            print(f"{index:2}. {name}")
        name = input("Имя покемона: ").strip().casefold()
        pokemon = get_pokemon(name)
    except (ValueError, ExternalAPIError) as error:
        print(f"Ошибка: {error}")
        return

    print(f"\nИмя: {pokemon['name']}")
    print(f"Тип: {', '.join(pokemon['types'])}")
    print(f"Вес: {pokemon['weight_kg']:g} кг")
    print(f"Рост: {pokemon['height_m']:g} м")
    print(f"Способности: {', '.join(pokemon['abilities'])}")


if __name__ == "__main__":
    main()
