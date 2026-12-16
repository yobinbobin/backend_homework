"""Фикстуры для задач с числовыми именами файлов."""

import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def load_script():
    """Вернуть функцию для загрузки файла без запуска main()."""

    def load(practice: int, number: int):
        """Импортировать модуль по пути practice_N/K.py."""
        folder = ROOT / f"practice_{practice}"
        if practice == 2:
            folder = folder / "functions"
        path = folder / f"{number}.py"
        spec = importlib.util.spec_from_file_location(
            f"practice_{practice}_task_{number}", path
        )
        if spec is None or spec.loader is None:
            raise ImportError(f"Не удалось загрузить {path}")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    return load
