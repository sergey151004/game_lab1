import math

# Дерево решений:
# Стратегия -> Состояние среды -> [(результат, вероятность, выигрыш)]

tree = {
    "Быстрый релиз": {
        "Стабильная нагрузка": [
            ("Успех", 0.7, 120000),
            ("Частичный успех", 0.2, 60000),
            ("Провал", 0.1, -50000)
        ],
        "Пиковая нагрузка": [
            ("Успех", 0.4, 100000),
            ("Частичный успех", 0.3, 30000),
            ("Провал", 0.3, -80000)
        ],
        "Сбой зависимости": [
            ("Успех", 0.2, 80000),
            ("Частичный успех", 0.3, 20000),
            ("Провал", 0.5, -120000)
        ]
    },

    "Тестирование": {
        "Стабильная нагрузка": [
            ("Успех", 0.85, 100000),
            ("Частичный успех", 0.1, 50000),
            ("Провал", 0.05, -20000)
        ],
        "Пиковая нагрузка": [
            ("Успех", 0.7, 90000),
            ("Частичный успех", 0.2, 40000),
            ("Провал", 0.1, -30000)
        ],
        "Сбой зависимости": [
            ("Успех", 0.5, 70000),
            ("Частичный успех", 0.3, 30000),
            ("Провал", 0.2, -50000)
        ]
    },

    "Отмена": {
        "Стабильная нагрузка": [
            ("Успех", 1.0, 0)
        ],
        "Пиковая нагрузка": [
            ("Успех", 1.0, 0)
        ],
        "Сбой зависимости": [
            ("Успех", 1.0, 0)
        ]
    }
}

# Вероятности состояний среды
environment_probs = {
    "Стабильная нагрузка": 0.5,
    "Пиковая нагрузка": 0.3,
    "Сбой зависимости": 0.2
}


def calculate_emv_and_risk(strategy_name):
    outcomes = []

    for environment, env_prob in environment_probs.items():
        for result, result_prob, payoff in tree[strategy_name][environment]:
            total_prob = env_prob * result_prob
            outcomes.append((total_prob, payoff))

    # EMV
    emv = sum(prob * payoff for prob, payoff in outcomes)

    # Дисперсия
    variance = sum(prob * (payoff - emv) ** 2
                   for prob, payoff in outcomes)

    sigma = math.sqrt(variance)

    return emv, sigma


print("Результаты анализа стратегий:\n")

results = {}

for strategy in tree.keys():
    emv, sigma = calculate_emv_and_risk(strategy)

    results[strategy] = {
        "EMV": emv,
        "Risk": sigma
    }

    print(f"Стратегия: {strategy}")
    print(f"EMV = {emv:,.2f} руб.")
    print(f"σ = {sigma:,.2f}")
    print("-" * 40)

# Выбор оптимальной стратегии:
# Максимальный EMV при умеренном риске

best_strategy = max(results, key=lambda x: results[x]["EMV"])

print("\nОптимальная стратегия по критерию максимального EMV:")
print(best_strategy)
print(f"EMV = {results[best_strategy]['EMV']:,.2f} руб.")
print(f"σ = {results[best_strategy]['Risk']:,.2f}")


import networkx as nx
import matplotlib.pyplot as plt

G = nx.DiGraph()

# Корень
G.add_edge("Старт", "Быстрый релиз")
G.add_edge("Старт", "Тестирование")
G.add_edge("Старт", "Отмена")

strategies = ["Быстрый релиз", "Тестирование", "Отмена"]
environments = [
    "Стабильная нагрузка",
    "Пиковая нагрузка",
    "Сбой зависимости"
]
results = ["Успех", "Частичный успех", "Провал"]

# Добавляем уровни дерева
for strategy in strategies:
    for env in environments:
        G.add_edge(strategy, f"{strategy}\n{env}")

        if strategy == "Отмена":
            G.add_edge(f"{strategy}\n{env}",
                       f"{strategy}\n{env}\nБез изменений")
        else:
            for result in results:
                G.add_edge(
                    f"{strategy}\n{env}",
                    f"{strategy}\n{env}\n{result}"
                )

# Ручное расположение узлов
pos = {
    "Старт": (0, 0),

    "Быстрый релиз": (-4, -2),
    "Тестирование": (0, -2),
    "Отмена": (4, -2),

    "Быстрый релиз\nСтабильная нагрузка": (-6, -4),
    "Быстрый релиз\nПиковая нагрузка": (-4, -4),
    "Быстрый релиз\nСбой зависимости": (-2, -4),

    "Тестирование\nСтабильная нагрузка": (-2, -4),
    "Тестирование\nПиковая нагрузка": (0, -4),
    "Тестирование\nСбой зависимости": (2, -4),

    "Отмена\nСтабильная нагрузка": (2, -4),
    "Отмена\nПиковая нагрузка": (4, -4),
    "Отмена\nСбой зависимости": (6, -4),
}

# Автоматическое размещение остальных узлов
for node in G.nodes():
    if node not in pos:
        pos[node] = (hash(node) % 20 - 10, -6)

plt.figure(figsize=(18, 10))

nx.draw(
    G,
    pos,
    with_labels=True,
    node_size=2500,
    font_size=8,
    arrows=True
)

plt.title("Дерево решений выпуска нового функционала")
plt.show()