"""Изолированные тесты страниц и API без обращений в интернет."""

from unittest.mock import Mock, patch

from django.test import SimpleTestCase

from .api import (
    ExternalAPIError,
    all_dog_breeds,
    get_pokemon,
    training_battle,
)


def pokemon_fixture(name: str) -> dict:
    """Создать минимально необходимую карточку покемона для тестов."""
    return {
        "name": name,
        "types": ["electric"],
        "weight_kg": 6.0,
        "height_m": 0.4,
        "abilities": ["static"],
        "image": None,
        "stats": {"hp": 45, "attack": 49, "defense": 40},
    }


class BookPageTests(SimpleTestCase):
    """Проверка маршрутизации и подстановки переменных в шаблон."""

    def test_book_detail(self):
        """Главная страница отображает данные из view-функции."""
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Мастер и Маргарита")
        self.assertContains(response, "Михаил Булгаков")


class DogGalleryTests(SimpleTestCase):
    """Проверки страницы собак с заглушками API."""

    @patch(
        "catalog.views.all_dog_breeds",
        return_value=["african", "chow", "dingo"],
    )
    def test_numbered_breed_list(self, _mock_breeds):
        """Страница выводит нумерованный перечень доступных пород."""
        response = self.client.get("/dogs/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "<ol", html=False)
        self.assertContains(response, "dingo")

    @patch(
        "catalog.views.all_dog_breeds",
        return_value=["african", "chow", "dingo"],
    )
    @patch(
        "catalog.views.dog_image",
        return_value="https://images.dog.ceo/example.jpg",
    )
    def test_images_for_multiple_breeds(self, mock_image, _mock_breeds):
        """Выбранным породам соответствуют фотографии."""
        response = self.client.get("/dogs/?breeds=african,%20chow")
        self.assertContains(response, "images.dog.ceo")
        self.assertEqual(mock_image.call_count, 2)

    @patch(
        "catalog.views.all_dog_breeds",
        return_value=["african"],
    )
    def test_unknown_breed(self, _mock_breeds):
        """Неизвестная порода приводит к сообщению, а не исключению."""
        response = self.client.get("/dogs/?breeds=unknown")
        self.assertContains(response, "отсутствует")


class PokemonPagesTests(SimpleTestCase):
    """Проверка добавления, удаления, поиска и учебного боя."""

    @patch("catalog.views.get_pokemon", side_effect=pokemon_fixture)
    def test_team_lifecycle(self, _mock_pokemon):
        """Покемон добавляется один раз и может быть удалён."""
        response = self.client.post(
            "/pokemon/", {"action": "add", "name": "pikachu"}
        )
        self.assertContains(response, "добавлен")
        response = self.client.post(
            "/pokemon/", {"action": "add", "name": "pikachu"}
        )
        self.assertContains(response, "уже есть")
        self.assertEqual(self.client.session["pokemon_team"], ["pikachu"])
        response = self.client.post(
            "/pokemon/", {"action": "remove", "name": "pikachu"}
        )
        self.assertContains(response, "удалён")
        self.assertEqual(self.client.session["pokemon_team"], [])

    @patch("catalog.views.get_pokemon", side_effect=pokemon_fixture)
    def test_search_and_battle(self, _mock_pokemon):
        """Поиск и бой используют одну структуру данных PokéAPI."""
        self.assertContains(self.client.get("/pokemon/?search=eevee"), "Eevee")
        self.client.post("/pokemon/", {"action": "add", "name": "pikachu"})
        self.client.post("/pokemon/", {"action": "add", "name": "eevee"})
        response = self.client.post(
            "/pokemon/",
            {"action": "battle", "first": "pikachu", "second": "eevee"},
        )
        self.assertContains(response, "Победил")

    def test_battle_calculation(self):
        """Учебный бой завершается детерминированным результатом."""
        first = pokemon_fixture("pikachu")
        second = pokemon_fixture("eevee")
        self.assertEqual(training_battle(first, second), "Победил pikachu!")


class ExternalAPITests(SimpleTestCase):
    """Контроль обработки структуры ответов и ошибок сторонних API."""

    @patch("catalog.api.fetch_json")
    def test_dog_breeds(self, mock_fetch):
        """Список подпород разворачивается в пути для Dog CEO API."""
        mock_fetch.return_value = {
            "status": "success",
            "message": {"hound": ["afghan"], "chow": []},
        }
        self.assertEqual(all_dog_breeds(), ["chow", "hound/afghan"])

    @patch("catalog.api.fetch_json")
    def test_pokemon_fields(self, mock_fetch):
        """Числовые единицы PokéAPI конвертируются в метрические."""
        mock_fetch.return_value = {
            "name": "pikachu",
            "weight": 60,
            "height": 4,
            "types": [{"type": {"name": "electric"}}],
            "abilities": [{"ability": {"name": "static"}}],
            "stats": [
                {"stat": {"name": "hp"}, "base_stat": 35},
                {"stat": {"name": "attack"}, "base_stat": 55},
                {"stat": {"name": "defense"}, "base_stat": 40},
            ],
            "sprites": {"front_default": None},
        }
        self.assertEqual(get_pokemon("pikachu")["weight_kg"], 6)
        self.assertEqual(get_pokemon("pikachu")["height_m"], 0.4)

    @patch("catalog.api.requests.get")
    def test_network_failure(self, mock_get):
        """Ошибка HTTP не должна пробрасываться в Django."""
        import requests

        from .api import fetch_json

        mock_get.side_effect = requests.Timeout("timeout")
        with self.assertRaises(ExternalAPIError):
            fetch_json("https://pokeapi.co/api/v2/pokemon/")

    @patch("catalog.api.requests.get")
    def test_json_response(self, mock_get):
        """Валидный HTTP-ответ декодируется в словарь."""
        from .api import fetch_json

        response = Mock()
        response.json.return_value = {"results": []}
        mock_get.return_value = response
        self.assertEqual(
            fetch_json("https://pokeapi.co/api/v2/pokemon/"),
            {"results": []},
        )
