# Конвертер температур: Цельсий → Фаренгейт и Кельвин

# Ввод температуры в градусах Цельсия
celsius = float(input("Введите температуру в °C: "))

# Вычисление температур по формулам
fahrenheit = celsius * 9 / 5 + 32
kelvin = celsius + 273.15

# Вывод результатов с точностью до сотых
print(f"{celsius:.2f}°C = {fahrenheit:.2f}°F")
print(f"{celsius:.2f}°C = {kelvin:.2f}K")