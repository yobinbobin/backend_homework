"""Решето Эратосфена: поиск простых чисел в диапазоне [1, n].

Запрашивает у пользователя число n, строит список чисел от 1 до n
и последовательно вычёркивает составные числа.
"""

n = int(input())
candidates = list(range(1, n + 1))

# k — индекс следующего простого числа в списке,
# divisor — текущий делитель (потенциальное простое число)
prime_index = 2
divisor = 2

while divisor <= int(n ** (1 / 2)):
    # Вычёркиваем все числа, кратные divisor, кроме самого divisor
    for num in candidates:
        if divisor != num:
            if num % divisor == 0:
                candidates.remove(num)


    # Переходим к следующему числу в списке
    divisor = candidates[prime_index]
    prime_index += 1

print(candidates)