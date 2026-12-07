
# Trabalho de Pesquisa Operacional - Subset Sum
# Alunos: Iasmin Oliveira, Thomas, André e Felipe

import random
import math

# Instâncias fornecidas no trabalho
INSTANCIAS = [
    (10, [2, 4, 6, 8]),

    (26, [3, 7, 8, 12, 15, 18]),

    (55, [5, 10, 15, 20, 25, 30, 35, 40]),

    (123, [12, 19, 24, 33, 41, 50, 58, 62, 70, 85]),

    (250, [22, 38, 45, 51, 60, 67, 72, 80,
           89, 95, 105, 112]),

    (415, [14, 28, 35, 42, 56, 63, 78, 85,
           91, 104, 118, 127, 135, 142, 150]),

    (780, [23, 31, 45, 52, 68, 75, 84, 96,
           103, 115, 124, 136, 148, 152, 165,
           172, 186, 194, 205, 218]),

    (1500, [18, 25, 34, 41, 49, 58, 62, 75,
            83, 91, 105, 114, 122, 136, 143,
            157, 165, 178, 185, 192, 206, 215,
            228, 235, 244, 256, 263, 275, 281, 294]),

    (3200, [42, 55, 68, 74, 85, 96, 102, 115,
            128, 134, 147, 156, 168, 175, 189,
            196, 208, 215, 227, 239, 245, 258,
            266, 278, 287, 295, 308, 316, 325,
            338, 345, 357, 368, 375, 388, 396,
            405, 418, 427, 436]),

    (5000, [51, 63, 75, 88, 94, 106, 118, 125,
            137, 149, 158, 166, 179, 185, 197,
            208, 214, 226, 238, 247, 255, 269,
            276, 288, 295, 307, 319, 328, 341,
            352, 364, 375, 386, 398, 405, 417,
            429, 436, 448, 455, 467, 478, 489,
            496, 508, 515, 527, 538, 546, 559])
]


# ==========================================
# 1. ALGORITMO FIRST FIT
# ==========================================

def first_fit(s, t):
    chosen = []
    total = 0

    for x in s:
        if total + x <= t:
            chosen.append(x)
            total += x

    return chosen, len(s)


# ==========================================
# 2. GERAÇÃO DA SOLUÇÃO INICIAL
# ==========================================

def initial(s, t, rng):
    # Gera uma solução aleatória válida.
    a = s[:]
    rng.shuffle(a)

    chosen = set()
    total = 0

    for x in a:
        if rng.random() < 0.5 and total + x <= t:
            chosen.add(x)
            total += x

    return chosen


# ==========================================
# 3. GERAÇÃO DE VIZINHOS
# ==========================================

def neighbors(s, t, a):
    total = sum(a)
    outside = set(s) - a

    # Adição de elementos
    for x in sorted(outside):
        if total + x <= t:
            yield a | {x}, total + x

    # Remoção e troca de elementos
    for y in sorted(a):
        yield a - {y}, total - y

        for x in sorted(outside):
            if total - y + x <= t:
                yield (a - {y}) | {x}, total - y + x


# ==========================================
# 4. HILL CLIMBING - SUBIDA DE ENCOSTA
# ==========================================

def hill(s, t, seed=42):
    a = initial(s, t, random.Random(seed))
    steps = 0

    while sum(a) < t:

        # Seleciona o melhor vizinho disponível
        b, v = max(
            neighbors(s, t, a),
            key=lambda z: z[1],
            default=(a, sum(a))
        )

        steps += 1

        # Encerra quando não existe melhoria
        if v <= sum(a):
            break

        a = b

    return sorted(a), steps


# ==========================================
# 5. SIMULATED ANNEALING
# ==========================================

def anneal(s, t, temp=50, end=0.1,
           alpha=0.99, seed=42):

    rng = random.Random(seed)

    a = initial(s, t, rng)
    best = a.copy()
    steps = 0

    while temp > end and steps < 10000 and sum(best) < t:

        ns = list(neighbors(s, t, a))

        if not ns:
            break

        # Seleciona um vizinho aleatoriamente
        b, v = rng.choice(ns)

        delta = v - sum(a)

        # Aceita soluções melhores ou,
        # probabilisticamente, soluções piores
        if delta >= 0 or rng.random() < math.exp(delta / temp):
            a = b

        # Armazena a melhor solução encontrada
        if sum(a) > sum(best):
            best = a.copy()

        # Reduz a temperatura
        temp *= alpha

        steps += 1

    return sorted(best), steps


# ==========================================
# 6. CONFIGURAÇÕES DE TEMPERATURA
# ==========================================

# Temperatura inicial, temperatura final
# e taxa de resfriamento

PARAMS = [
    (20, 0.1, 0.95),
    (50, 0.1, 0.99),
    (100, 0.01, 0.995)
]


# ==========================================
# 7. EXPERIMENTOS COM OS ALGORITMOS
# ==========================================

def experiment():

    trials = []

    # Testa diferentes parâmetros do
    # Simulated Annealing

    for p in PARAMS:

        results = [
            anneal(s, t, *p)
            for t, s in INSTANCIAS
        ]

        total_gap = sum(
            t - sum(a)
            for (t, s), (a, k)
            in zip(INSTANCIAS, results)
        )

        total_steps = sum(
            k for a, k in results
        )

        trials.append(
            (total_gap, total_steps, p, results)
        )

    # Seleciona a melhor configuração considerando
    # a diferença para o alvo e as iterações

    best = min(trials, key=lambda x: x[:2])

    rows = []

    for (t, s), sa in zip(INSTANCIAS, best[3]):

        rows.append((
            t,
            len(s),
            first_fit(s, t),
            first_fit(sorted(s, reverse=True), t),
            hill(s, t),
            sa
        ))

    return trials, best, rows


# ==========================================
# 8. EXECUÇÃO PRINCIPAL
# ==========================================

if __name__ == "__main__":

    trials, best, rows = experiment()

    print("=" * 60)
    print("TRABALHO DE PESQUISA OPERACIONAL")
    print("PROBLEMA SUBSET SUM")
    print("Alunos: Iasmin Oliveira, Thomas, André e Felipe")
    print("=" * 60)

    print("\nTESTE DE PARÂMETROS - SIMULATED ANNEALING")

    for gap, steps, params, results in trials:

        print("\nTemperatura inicial:", params[0])
        print("Temperatura final:", params[1])
        print("Taxa de resfriamento:", params[2])
        print("Diferença total:", gap)
        print("Total de iterações:", steps)

    print("\nMELHOR CONFIGURAÇÃO:", best[2])

    algorithms = [
        "First Fit",
        "First Fit Decrescente",
        "Hill Climbing",
        "Simulated Annealing"
    ]

    for i, (t, n, *results) in enumerate(rows, 1):

        print("\n" + "=" * 60)
        print(f"INSTÂNCIA {i:02d}")
        print(f"Quantidade de elementos: {n}")
        print(f"Alvo: {t}")

        for name, (a, k) in zip(algorithms, results):

            print(f"\nAlgoritmo: {name}")
            print(f"Subconjunto: {a}")
            print(f"Soma obtida: {sum(a)}")
            print(f"Diferença para o alvo: {t - sum(a)}")
            print(f"Iterações: {k}")

    print("\n" + "=" * 60)
    print("EXPERIMENTOS FINALIZADOS")
