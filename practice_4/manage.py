"""Точка входа для административных команд Django."""

import os
import sys


def main() -> None:
    """Запустить инструменты командной строки Django."""
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "library.settings")
    from django.core.management import execute_from_command_line

    execute_from_command_line(sys.argv)


if __name__ == "__main__":
    main()
