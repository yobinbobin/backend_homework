"""Задачи 1–4: классы Book, Ebook и абстракция Printable."""

from abc import ABC, abstractmethod
from datetime import date


class Printable(ABC):
    """Интерфейс объектов, информацию о которых можно напечатать."""

    @abstractmethod
    def print_info(self) -> None:
        """Напечатать информацию об объекте."""


class Book(Printable):
    """Книга с названием, автором и годом издания."""

    def __init__(self, title: str, author: str, year: int) -> None:
        """Инициализировать сведения о книге."""
        if not title.strip() or not author.strip():
            raise ValueError("Название и автор не должны быть пустыми.")
        self.title = title
        self.author = author
        self.year = year

    @property
    def year(self) -> int:
        """Вернуть год издания."""
        return self._year

    @year.setter
    def year(self, value: int) -> None:
        """Проверить и сохранить год издания."""
        if not isinstance(value, int) or not 1 <= value <= date.today().year:
            raise ValueError("Некорректный год издания.")
        self._year = value

    @property
    def age(self) -> int:
        """Вычислить возраст книги в полных календарных годах."""
        return date.today().year - self.year

    @age.setter
    def age(self, value: int) -> None:
        """Изменить год издания по заданному возрасту."""
        if not isinstance(value, int) or value < 0:
            raise ValueError("Возраст должен быть неотрицательным целым.")
        self.year = date.today().year - value

    def info(self) -> str:
        """Вернуть информацию о названии, авторе и годе издания."""
        return f"{self.title}, {self.author}, {self.year} г."

    def __str__(self) -> str:
        """Вернуть читаемое представление книги."""
        return self.info()

    def __eq__(self, other: object) -> bool:
        """Сравнить книги по названию, автору и году издания."""
        if not isinstance(other, Book):
            return NotImplemented
        return (
            self.title, self.author, self.year
        ) == (
            other.title, other.author, other.year
        )

    @classmethod
    def from_string(cls, data: str):
        """Создать книгу из строки формата название;автор;год."""
        title, author, year = data.split(";")
        return cls(title.strip(), author.strip(), int(year))

    def print_info(self) -> None:
        """Реализовать абстрактный метод Printable."""
        print(self.info())


class Ebook(Book):
    """Электронная книга с дополнительным форматом файла."""

    def __init__(
        self, title: str, author: str, year: int, format: str = "EPUB"
    ) -> None:
        """Создать электронную книгу на основе родительского класса."""
        super().__init__(title, author, year)
        self.format = format

    def info(self) -> str:
        """Добавить формат к базовой информации о книге."""
        return f"{super().info()}, формат: {self.format}"


def main() -> None:
    """Продемонстрировать наследование, свойства и магические методы."""
    book = Book.from_string("1984;Джордж Оруэлл;1949")
    ebook = Ebook("1984", "Джордж Оруэлл", 1949, "PDF")
    print(book)
    print(ebook)
    print(f"Возраст книги: {book.age}")
    print(f"Одинаковое издание: {book == ebook}")
    ebook.print_info()


if __name__ == "__main__":
    main()
