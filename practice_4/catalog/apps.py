"""Конфигурация приложения каталога."""

from django.apps import AppConfig


class CatalogConfig(AppConfig):
    """Конфигурация учебного приложения."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "catalog"
