import numpy as np

# Случайные индексы Саати
RI_TABLE = {
    1: 0.00,
    2: 0.00,
    3: 0.58,
    4: 0.90,
    5: 1.12,
    6: 1.24,
    7: 1.32,
    8: 1.41,
    9: 1.45,
    10: 1.49
}


def calculate_priority_vector(matrix):
    """
    Вычисление собственного вектора приоритетов.
    """
    eigenvalues, eigenvectors = np.linalg.eig(matrix)

    max_index = np.argmax(eigenvalues.real)
    max_eigenvalue = eigenvalues[max_index].real

    priority_vector = eigenvectors[:, max_index].real
    priority_vector = priority_vector / np.sum(priority_vector)

    return priority_vector, max_eigenvalue


def consistency_ratio(matrix):
    """
    Расчет CI и CR.
    """
    n = len(matrix)

    _, lambda_max = calculate_priority_vector(matrix)

    ci = (lambda_max - n) / (n - 1)

    ri = RI_TABLE.get(n, 1.49)

    if ri == 0:
        cr = 0
    else:
        cr = ci / ri

    return ci, cr


def input_pairwise_matrix(names, title):
    """
    Ввод матрицы парных сравнений с проверкой согласованности.
    """
    n = len(names)

    while True:
        matrix = np.ones((n, n))

        print(f"\n=== {title} ===")

        for i in range(n):
            for j in range(i + 1, n):
                while True:
                    try:
                        value = float(
                            input(
                                f"Насколько '{names[i]}' важнее '{names[j]}'? (1-9): "
                            )
                        )

                        if 1 <= value <= 9:
                            matrix[i][j] = value
                            matrix[j][i] = 1 / value
                            break
                        else:
                            print("Введите число от 1 до 9.")
                    except ValueError:
                        print("Ошибка ввода.")

        ci, cr = consistency_ratio(matrix)

        print("\nМатрица:")
        print(np.round(matrix, 3))

        print(f"CI = {ci:.4f}")
        print(f"CR = {cr:.4f}")

        if cr <= 0.1:
            print("Матрица согласована.")
            return matrix
        else:
            print(
                "\nCR > 0.1. Матрица недостаточно согласована."
            )
            print("Введите данные заново.\n")


def main():

    goal = "Выбор СУБД"

    criteria = [
        "Производительность",
        "Стоимость",
        "Масштабируемость",
        "Простота поддержки"
    ]

    alternatives = [
        "PostgreSQL",
        "MongoDB",
        "Redis",
        "Cassandra",
        "MySQL",
        "DynamoDB"
    ]

    print("=" * 50)
    print("Метод анализа иерархий (AHP)")
    print("Цель:", goal)
    print("=" * 50)

    # Матрица критериев
    criteria_matrix = input_pairwise_matrix(
        criteria,
        "Сравнение критериев относительно цели"
    )

    criteria_weights, _ = calculate_priority_vector(criteria_matrix)

    print("\nВеса критериев:")
    for c, w in zip(criteria, criteria_weights):
        print(f"{c}: {w:.4f}")

    # Матрицы альтернатив
    alternative_weights = []

    for criterion in criteria:
        matrix = input_pairwise_matrix(
            alternatives,
            f"Сравнение альтернатив по критерию '{criterion}'"
        )

        weights, _ = calculate_priority_vector(matrix)

        alternative_weights.append(weights)

        print(f"\nЛокальные приоритеты по критерию '{criterion}':")
        for alt, w in zip(alternatives, weights):
            print(f"{alt}: {w:.4f}")

    alternative_weights = np.array(alternative_weights)

    # Глобальные приоритеты
    global_priorities = criteria_weights @ alternative_weights

    print("\n" + "=" * 50)
    print("ГЛОБАЛЬНЫЕ ПРИОРИТЕТЫ")
    print("=" * 50)

    ranking = list(zip(alternatives, global_priorities))
    ranking.sort(key=lambda x: x[1], reverse=True)

    for i, (name, score) in enumerate(ranking, start=1):
        print(f"{i}. {name:<12} {score:.4f}")

    best = ranking[0]

    print("\nЛучшая альтернатива:")
    print(f"{best[0]} (приоритет = {best[1]:.4f})")

main()