"""URL-маршруты учебного проекта."""

from django.urls import path

from catalog import views

urlpatterns = [
    path("", views.book_detail, name="book_detail"),
    path("dogs/", views.dog_gallery, name="dog_gallery"),
    path("pokemon/", views.pokemon_team, name="pokemon_team"),
]
