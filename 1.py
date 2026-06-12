import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import linprog

# -----------------------------
# 1. Генерация платежной матрицы
# -----------------------------
np.random.seed(42)

n, m = 12, 15  # n > 10, m > 10
A = np.random.randint(-100, 101, size=(n, m))

print("Платежная матрица:")
print(A)

# -----------------------------
# 2. Метод Брауна–Робинсона
# -----------------------------
iterations = 5000

row_counts = np.zeros(n)
col_counts = np.zeros(m)

row_payoffs = np.zeros(n)
col_payoffs = np.zeros(m)

# Начальная стратегия
current_row = np.random.randint(n)

lower_values = []
upper_values = []

for k in range(1, iterations + 1):

    # Первый игрок выбирает строку
    row_counts[current_row] += 1

    # Обновление выигрышей второго игрока
    col_payoffs += A[current_row]

    # Лучший ответ второго игрока (минимизация выигрыша первого)
    current_col = np.argmin(col_payoffs)

    col_counts[current_col] += 1

    # Обновление выигрышей первого игрока
    row_payoffs += A[:, current_col]

    # Лучший ответ первого игрока (максимизация выигрыша)
    current_row = np.argmax(row_payoffs)

    lower_price = np.max(row_payoffs) / k
    upper_price = np.min(col_payoffs) / k

    lower_values.append(lower_price)
    upper_values.append(upper_price)

approx_value = (lower_values[-1] + upper_values[-1]) / 2

print(f"\nПриближенная цена игры (Браун-Робинсон): {approx_value:.4f}")

# -----------------------------
# 3. Решение через линейное программирование
# -----------------------------

# Сдвиг матрицы, чтобы все элементы были положительными
shift = 0
if np.min(A) <= 0:
    shift = abs(np.min(A)) + 1

A_pos = A + shift

# Задача ЛП для первого игрока
c = np.ones(n)

A_ub = -A_pos.T
b_ub = -np.ones(m)

bounds = [(0, None)] * n

res = linprog(c, A_ub=A_ub, b_ub=b_ub,
              bounds=bounds, method='highs')

if res.success:
    x = res.x
    game_value_lp = 1 / np.sum(x) - shift

    p = x / np.sum(x)

    print(f"Цена игры (линейное программирование): {game_value_lp:.4f}")
    print("\nОптимальная смешанная стратегия первого игрока:")
    print(p)
else:
    print("Линейное программирование не нашло решение.")

# -----------------------------
# 4. График сходимости
# -----------------------------
plt.figure(figsize=(10, 6))
plt.plot(lower_values, label='Нижняя цена')
plt.plot(upper_values, label='Верхняя цена')
plt.xlabel('Номер итерации')
plt.ylabel('Цена игры')
plt.title('Сходимость метода Брауна–Робинсона')
plt.legend()
plt.grid(True)
plt.show()