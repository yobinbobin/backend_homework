# Основы backend-разработки на Python

Учебный репозиторий с практиками по лекциям. Код снабжён docstrings,
проверками ввода, тестами и автоматической проверкой стиля.

| Практика | Папка | Содержание |
| --- | --- | --- |
| 1 | practice_1 | Базовый Python: 6 заданий |
| 2 | practice_2 | Окружение, Git, PEP 8, отладка и тестирование |
| 3 | practice_3 | Функции: шифр, олимпиада, фасовка, пароли, числа, виселица |
| 4 | practice_4 | Django, шаблоны, HTTP, Dog CEO, PokéAPI |
 
## Требования

Python 3.11 или новее. Для тестов и Django:
 
~~~bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# Unix: source .venv/bin/activate
python -m pip install -r requirements-dev.txt
~~~

## Проверка качества

~~~bash
python -m flake8 practice_1 practice_2 practice_3 practice_4 tests
python -m pytest -q tests practice_2/calculator/test_calculator.py
cd practice_4
python manage.py test catalog
~~~

В каталоге каждой практики расположен README с описанием задач
и командами запуска. Консольные программы запускаются отдельно.

## Git

~~~bash
git status
git add .
git commit -m "Solve Python backend exercises"
git push origin main
~~~

Конфиденциальные данные и виртуальные окружения не включаются в Git.
Проверки GitHub Actions запускаются при каждом push.
