import numpy as np
from scipy.optimize import minimize

# --------------------------
# Параметры сети
# --------------------------

N = 5

# Ценность узлов (ущерб)
V = np.array([100, 80, 120, 90, 110])

# Стоимость защиты
C = np.array([10, 15, 20, 12, 18])

# Вероятность успеха атаки
Psucc_no_def = 0.9
Psucc_def = 0.2

# Бюджет защитника
B = 40

# --------------------------
# Функция ожидаемого ущерба
# --------------------------

def node_damage(x, i):
    p = x[i] * Psucc_def + (1 - x[i]) * Psucc_no_def
    return V[i] * p

# --------------------------
# Целевая функция защитника
# Минимизируем максимальный ущерб
# --------------------------

def objective(x):
    damages = [node_damage(x, i) for i in range(N)]
    return max(damages)

# --------------------------
# Ограничение бюджета
# --------------------------

constraints = [
    {
        'type': 'ineq',
        'fun': lambda x: B - np.dot(C, x)
    }
]

# Вероятности защиты находятся в [0,1]
bounds = [(0, 1) for _ in range(N)]

# Начальное приближение
x0 = np.full(N, 0.5)

# --------------------------
# Поиск равновесия Штакельберга
# --------------------------

result = minimize(
    objective,
    x0,
    method='SLSQP',
    bounds=bounds,
    constraints=constraints
)

x_opt = result.x

# --------------------------
# Анализ решения
# --------------------------

damages = np.array([node_damage(x_opt, i) for i in range(N)])

target = np.argmax(damages)

print("Оптимальная стратегия защитника:")
for i in range(N):
    print(f"Узел {i+1}: вероятность защиты = {x_opt[i]:.3f}")

print("\nИспользованный бюджет:")
print(np.dot(C, x_opt))

print("\nОжидаемый ущерб по узлам:")
for i in range(N):
    print(f"Узел {i+1}: {damages[i]:.2f}")

print(f"\nАтакующий выберет узел {target+1}")
print(f"Максимальный ожидаемый ущерб: {damages[target]:.2f}")