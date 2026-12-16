# Основы backend-разработки на Python

Практики по лекциям курса.

| Практика | Папка |
| --- | --- |
| 1 — Основы Python | [practice_1](practice_1/) |
| 2 — Настройка рабочего места и функции | [practice_2](practice_2/) |
| 3 — ООП | [practice_3](practice_3/) |
| 4 — Шаблоны Django | [practice_4](practice_4/) |

## Запуск

Python 3.11+. Установка зависимостей в виртуальное окружение:

~~~bash
python -m venv .venv
# Windows: .venv\Scripts\Activate.ps1
# Linux/macOS: source .venv/bin/activate
python -m pip install -r requirements-dev.txt
~~~

Проверка оформления: python -m flake8 practice_1 practice_2 practice_3 practice_4

Инструкции для каждой практики находятся в соответствующей папке.
