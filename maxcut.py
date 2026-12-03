"""Algoritmos de corte máximo para grafos simples com pesos inteiros não negativos."""
import random
import time


def gerar_instancia(n, densidade=0.5, peso_max=10, semente=0):
    """Grafo aleatório: cada par de vértices vira aresta com prob. `densidade`,
    com peso inteiro uniforme em [1, peso_max]."""
    rng = random.Random(semente)
    arestas = []
    for u in range(n):
        for v in range(u + 1, n):
            if rng.random() < densidade:
                arestas.append((u, v, rng.randint(1, peso_max)))
    return arestas


def construir_adjacencia(n, arestas):
    adj = [[] for _ in range(n)]
    for u, v, w in arestas:
        adj[u].append((v, w))
        adj[v].append((u, w))
    return adj


def valor_corte(arestas, lado):
    """Soma o peso das arestas entre lados diferentes."""
    return sum(w for u, v, w in arestas if lado[u] != lado[v])


def exato_basico(n, arestas):
    """Enumera as partições e recalcula o corte de cada uma."""
    melhor_valor, melhor_lado = -1, None
    for mascara in range(1 << (n - 1)):
        lado = [0] + [(mascara >> i) & 1 for i in range(n - 1)]
        valor = valor_corte(arestas, lado)
        if valor > melhor_valor:
            melhor_valor, melhor_lado = valor, lado
    return melhor_valor, melhor_lado


def exato_gray(n, adj, limite_tempo=None):
    """Percorre as partições em Gray e retorna (valor, lados, concluiu)."""
    if n == 1:
        return 0, [0], True
    inicio = time.perf_counter()
    lado = [0] * n  # O vértice 0 permanece no lado 0.
    valor = 0
    melhor_valor, melhor_codigo = 0, 0
    total = 1 << (n - 1)
    for i in range(1, total):
        # O bit 1 menos significativo de i indica o vértice que troca.
        v = (i & -i).bit_length()
        delta = 0
        lv = lado[v]
        for u, w in adj[v]:
            delta += w if lado[u] == lv else -w
        lado[v] = 1 - lv
        valor += delta
        if valor > melhor_valor:
            melhor_valor, melhor_codigo = valor, i ^ (i >> 1)
        if limite_tempo is not None and (i & 0xFFF) == 0:
            if time.perf_counter() - inicio > limite_tempo:
                return melhor_valor, _decodificar(melhor_codigo, n), False
    return melhor_valor, _decodificar(melhor_codigo, n), True


def _decodificar(codigo, n):
    # bit k do código de Gray corresponde ao vértice k+1
    return [0] + [(codigo >> k) & 1 for k in range(n - 1)]


def guloso_busca_local(n, adj, rng):
    """Constrói um corte guloso e aplica trocas com ganho positivo."""
    ordem = list(range(n))
    rng.shuffle(ordem)
    lado = [-1] * n
    # Atribui os vértices em ordem aleatória.
    for v in ordem:
        peso = [0, 0]
        for u, w in adj[v]:
            if lado[u] != -1:
                peso[lado[u]] += w
        if peso[1] > peso[0]:
            lado[v] = 0
        elif peso[0] > peso[1]:
            lado[v] = 1
        else:
            lado[v] = rng.randint(0, 1)
    # Calcula o ganho de trocar cada vértice de lado.
    ganho = [0] * n
    valor = 0
    for v in range(n):
        for u, w in adj[v]:
            if lado[u] == lado[v]:
                ganho[v] += w
            else:
                ganho[v] -= w
                valor += w
    valor //= 2  # Cada aresta aparece duas vezes na adjacência.
    # Repete as varreduras enquanto houver trocas.
    melhorou = True
    while melhorou:
        melhorou = False
        rng.shuffle(ordem)
        for v in ordem:
            g = ganho[v]
            if g > 0:
                lado[v] = 1 - lado[v]
                valor += g
                ganho[v] = -g
                for u, w in adj[v]:
                    if lado[u] == lado[v]:
                        ganho[u] += 2 * w
                    else:
                        ganho[u] -= 2 * w
                melhorou = True
    return valor, lado


def demonstrar():
    """Compara os algoritmos em um triângulo ponderado."""
    n = 3
    arestas = [(0, 1, 5), (1, 2, 4), (0, 2, 2)]
    adj = construir_adjacencia(n, arestas)
    exato, lado_exato, concluiu = exato_gray(n, adj)
    heur, lado_heur = guloso_busca_local(n, adj, random.Random(0))
    assert concluiu and exato == 9
    for nome, valor, lado in [
        ("Exato Gray", exato, lado_exato),
        ("Guloso + busca local", heur, lado_heur),
    ]:
        grupos = [[v for v in range(n) if lado[v] == grupo] for grupo in (0, 1)]
        print(f"{nome}: grupos {grupos[0]} e {grupos[1]}, corte {valor}")
        assert valor_corte(arestas, lado) == valor


if __name__ == "__main__":
    demonstrar()
