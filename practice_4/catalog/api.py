"""Клиенты публичных PokéAPI и Dog CEO API с проверкой ответов."""

import re

import requests

POKE_API = "https://pokeapi.co/api/v2/pokemon"
DOG_API = "https://dog.ceo/api"
TIMEOUT_SECONDS = 7


class ExternalAPIError(Exception):
    """Внешний сервис недоступен или вернул некорректные данные."""


def fetch_json(url: str) -> dict:
    """Отправить GET-запрос и вернуть JSON-объект.

    Args:
        url: Полный адрес API.

    Raises:
        ExternalAPIError: Ошибка HTTP, соединения или JSON.
    """
    try:
        response = requests.get(url, timeout=TIMEOUT_SECONDS)
        response.raise_for_status()
        data = response.json()
    except (requests.RequestException, ValueError) as error:
        raise ExternalAPIError(f"Ошибка запроса: {error}") from error
    if not isinstance(data, dict):
        raise ExternalAPIError("API вернул не JSON-объект.")
    return data


def first_pokemon(limit: int = 20) -> list[str]:
    """Получить имена первых limit покемонов."""
    if not 1 <= limit <= 100:
        raise ValueError("Можно запрашивать от 1 до 100 покемонов.")
    data = fetch_json(f"{POKE_API}/?limit={limit}")
    try:
        return [entry["name"] for entry in data["results"]]
    except (KeyError, TypeError) as error:
        raise ExternalAPIError("Неожиданный формат списка Pokémon.") from error


def get_pokemon(name: str) -> dict:
    """Вернуть информацию о покемоне, включая характеристики и способности.

    Рост и вес PokéAPI переводятся соответственно из дециметров в метры
    и из гектограммов в килограммы.
    """
    name = name.strip().casefold()
    if not re.fullmatch(r"[a-z0-9-]{1,60}", name):
        raise ValueError("Имя покемона должно состоять из латинских букв.")

    data = fetch_json(f"{POKE_API}/{name}/")
    try:
        return {
            "name": data["name"],
            "types": [item["type"]["name"] for item in data["types"]],
            "weight_kg": data["weight"] / 10,
            "height_m": data["height"] / 10,
            "abilities": [
                item["ability"]["name"] for item in data["abilities"]
            ],
            "stats": {
                item["stat"]["name"]: item["base_stat"]
                for item in data["stats"]
            },
            "image": data.get("sprites", {}).get("front_default"),
        }
    except (KeyError, TypeError) as error:
        raise ExternalAPIError("Неожиданные поля у Pokémon.") from error


def all_dog_breeds() -> list[str]:
    """Получить упорядоченный список пород и подпород Dog CEO."""
    data = fetch_json(f"{DOG_API}/breeds/list/all")
    if data.get("status") != "success" or not isinstance(
        data.get("message"), dict
    ):
        raise ExternalAPIError("Неожиданный ответ Dog CEO.")

    names = []
    for breed, subbreeds in sorted(data["message"].items()):
        if not isinstance(subbreeds, list):
            raise ExternalAPIError("Некорректный список подпород.")
        if subbreeds:
            names.extend(f"{breed}/{sub}" for sub in sorted(subbreeds))
        else:
            names.append(breed)
    return names


def dog_image(breed: str) -> str:
    """Запросить ссылку на случайное изображение указанной породы."""
    if not re.fullmatch(r"[a-z]+(?:/[a-z]+)?", breed):
        raise ValueError("Некорректное название породы.")
    data = fetch_json(f"{DOG_API}/breed/{breed}/images/random")
    image = data.get("message")
    if data.get("status") != "success" or not isinstance(image, str):
        raise ExternalAPIError("Dog CEO не вернул фотографию.")
    if not image.startswith("https://"):
        raise ExternalAPIError("Некорректный адрес изображения.")
    return image


def training_battle(first: dict, second: dict) -> str:
    """Смоделировать детерминированный тренировочный бой двух покемонов.

    Урон за раунд: max(1, attack - defense_оппонента // 2).
    Учитываются базовые HP, Attack, Defense из PokéAPI.
    Это учебная модель, а не официальные правила Pokémon.
    """
    first_stats = first["stats"]
    second_stats = second["stats"]
    first_hp = max(1, first_stats["hp"])
    second_hp = max(1, second_stats["hp"])
    first_damage = max(
        1, first_stats["attack"] - second_stats["defense"] // 2
    )
    second_damage = max(
        1, second_stats["attack"] - first_stats["defense"] // 2
    )

    while first_hp > 0 and second_hp > 0:
        second_hp -= first_damage
        if second_hp <= 0:
            return f"Победил {first['name']}!"
        first_hp -= second_damage
    return f"Победил {second['name']}!"
