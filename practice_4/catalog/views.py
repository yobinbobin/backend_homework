"""Обработчики страниц с использованием шаблонов Django."""

from django.shortcuts import render
from django.views.decorators.http import require_http_methods

from .api import (
    ExternalAPIError,
    all_dog_breeds,
    dog_image,
    get_pokemon,
    training_battle,
)


def book_detail(request):
    """Отобразить сведения о книге с помощью контекста и шаблона."""
    book = {
        "title": "Мастер и Маргарита",
        "author": "Михаил Булгаков",
        "year": 1967,
        "description": "Роман о свободе, добре, зле и ответственности.",
    }
    return render(request, "catalog/book_detail.html", {"book": book})


def dog_gallery(request):
    """Получить список пород и показать фотографии выбранных собак."""
    breeds = []
    photos = []
    errors = []
    selected = request.GET.get("breeds", "").strip()
    try:
        breeds = all_dog_breeds()
        requested = {
            name.strip().casefold() for name in selected.split(",")
            if name.strip()
        }
        for breed in sorted(requested):
            if breed not in breeds:
                errors.append(f"Порода {breed} отсутствует в списке.")
                continue
            try:
                photos.append({"breed": breed, "url": dog_image(breed)})
            except ExternalAPIError as error:
                errors.append(str(error))
    except ExternalAPIError as error:
        errors.append(str(error))
    return render(
        request,
        "catalog/dog_gallery.html",
        {"breeds": breeds, "photos": photos,
         "errors": errors, "selected": selected},
    )


def change_team(request, team: list[str]) -> tuple[str, str]:
    """Обработать действие с командой и вернуть сообщение и итог боя.

    Raises:
        ValueError: Неверное действие или состав команды.
        ExternalAPIError: Ошибка получения данных Pokémon.
    """
    action = request.POST.get("action", "")
    name = request.POST.get("name", "").strip().casefold()
    if action == "add":
        pokemon = get_pokemon(name)
        name = pokemon["name"]
        if name in team:
            raise ValueError("Покемон уже есть в команде.")
        team.append(name)
        request.session["pokemon_team"] = team
        return f"{name} добавлен в команду.", ""
    if action == "remove":
        if name not in team:
            raise ValueError("Такого покемона нет в команде.")
        team.remove(name)
        request.session["pokemon_team"] = team
        return f"{name} удалён из команды.", ""
    if action == "battle":
        first = request.POST.get("first", "").strip().casefold()
        second = request.POST.get("second", "").strip().casefold()
        if first == second or first not in team or second not in team:
            raise ValueError("Выбери двух разных покемонов своей команды.")
        return "", training_battle(get_pokemon(first), get_pokemon(second))
    raise ValueError("Неизвестное действие.")


@require_http_methods(["GET", "POST"])
def pokemon_team(request):
    """Управлять составом команды, поиском и учебным боем."""
    team = request.session.get("pokemon_team", [])
    error = ""
    message = ""
    battle = ""
    search = request.GET.get("search", "").strip()
    found = None

    if request.method == "POST":
        try:
            message, battle = change_team(request, team)
        except (ValueError, ExternalAPIError) as exception:
            error = str(exception)

    if search:
        try:
            found = get_pokemon(search)
        except (ValueError, ExternalAPIError) as exception:
            error = str(exception)

    pokemons = []
    for name in team:
        try:
            pokemons.append(get_pokemon(name))
        except (ValueError, ExternalAPIError) as exception:
            error = str(exception)

    return render(
        request,
        "catalog/pokemon_team.html",
        {"team": team, "pokemons": pokemons, "error": error,
         "message": message, "battle": battle, "found": found,
         "search": search},
    )
