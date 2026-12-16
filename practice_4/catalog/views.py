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
    """Отобразить сведения о книге с помощью контекста и HTML-шаблона."""
    book = {
        "title": "Мастер и Маргарита",
        "author": "Михаил Булгаков",
        "year": 1967,
        "description": "Роман о свободе, добре, зле и ответственности.",
    }
    return render(request, "catalog/book_detail.html", {"book": book})


def dog_gallery(request):
    """Получить породы собак и показать фото выбранных через запятую."""
    breeds = []
    photos = []
    errors = []
    selected = request.GET.get("breeds", "").strip()
    try:
        breeds = all_dog_breeds()
        if selected:
            requested = [
                name.strip().casefold() for name in selected.split(",")
                if name.strip()
            ]
            if len(requested) > 5:
                errors.append("Выбери не более пяти пород за один запрос.")
            else:
                for breed in dict.fromkeys(requested):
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


@require_http_methods(["GET", "POST"])
def pokemon_team(request):
    """Управлять составом команды, поиском и учебным боем через cookie-сессию."""
    team = request.session.get("pokemon_team", [])
    error = ""
    message = ""
    battle = ""
    search = request.GET.get("search", "").strip()
    found = None

    if request.method == "POST":
        action = request.POST.get("action", "")
        name = request.POST.get("name", "").strip().casefold()
        try:
            if action == "add":
                if name in team:
                    error = "Покемон уже есть в команде."
                elif len(team) >= 6:
                    error = "В команде может быть не более шести покемонов."
                else:
                    pokemon = get_pokemon(name)
                    team.append(pokemon["name"])
                    request.session["pokemon_team"] = team
                    message = f"{pokemon['name']} добавлен в команду."
            elif action == "remove":
                if name in team:
                    team.remove(name)
                    request.session["pokemon_team"] = team
                    message = f"{name} удалён из команды."
                else:
                    error = "Такого покемона нет в команде."
            elif action == "battle":
                first = request.POST.get("first", "").strip().casefold()
                second = request.POST.get("second", "").strip().casefold()
                if first == second or first not in team or second not in team:
                    error = "Выбери двух разных покемонов своей команды."
                else:
                    battle = training_battle(
                        get_pokemon(first), get_pokemon(second)
                    )
            else:
                error = "Неизвестное действие."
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
