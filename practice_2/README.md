# Практика 2 — Настройка рабочего места

## Калькулятор

Из корня репозитория:

~~~bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# Linux/macOS: source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python practice_2/calculator/main.py
python -m pytest practice_2/calculator/test_calculator.py
python -m flake8 practice_2
~~~

В калькуляторе есть docstrings, тесты сложения и проверка деления на ноль.
Для отладки поставь точку останова в divide() и проверь значение b.
Git-история проекта находится в репозитории.

## Функции (слайды 40–45)

Папка functions содержит шесть задач лекции: шифр Цезаря, олимпиада,
фасовка пирожных, генератор паролей, римские числа и виселица.
Запуск: python practice_2/functions/1.py (аналогично 2–6).
