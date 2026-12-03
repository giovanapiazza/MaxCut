"""Validação dos algoritmos de Max-Cut. Execute: python testes.py"""
import random
from unittest.mock import patch

from maxcut import (
    construir_adjacencia,
    exato_basico,
    exato_gray,
    gerar_instancia,
    guloso_busca_local,
    valor_corte,
)


def teste_grafo_completo():
    # K_n sem pesos: corte máximo = floor(n/2) * ceil(n/2)
    for n in range(2, 13):
        arestas = [(u, v, 1) for u in range(n) for v in range(u + 1, n)]
        adj = construir_adjacencia(n, arestas)
        val, lado, ok = exato_gray(n, adj)
        assert ok and val == (n // 2) * ((n + 1) // 2), (n, val)
        assert valor_corte(arestas, lado) == val
    print("OK  grafo completo K_n")


def teste_bipartido():
    # bipartido: corte máximo = peso total (todas as arestas podem ser cortadas)
    rng = random.Random(1)
    for a, b in [(3, 4), (5, 5), (2, 8)]:
        arestas = [(u, a + v, rng.randint(1, 9)) for u in range(a) for v in range(b)
                   if rng.random() < 0.7]
        n, W = a + b, sum(w for _, _, w in arestas)
        adj = construir_adjacencia(n, arestas)
        val, _, _ = exato_gray(n, adj)
        assert val == W, (val, W)
        for s in range(20):
            v2, l2 = guloso_busca_local(n, adj, random.Random(s))
            assert v2 >= W / 2 and valor_corte(arestas, l2) == v2
    print("OK  grafos bipartidos")


def teste_exatos_concordam_e_heuristica_limitada():
    for semente in range(30):
        n = 4 + semente % 9
        arestas = gerar_instancia(n, 0.6, 10, semente)
        adj = construir_adjacencia(n, arestas)
        W = sum(w for _, _, w in arestas)
        vb, lb = exato_basico(n, arestas)
        vg, lg, ok = exato_gray(n, adj)
        assert ok and vb == vg, (semente, vb, vg)
        assert valor_corte(arestas, lb) == vb and valor_corte(arestas, lg) == vg
        for s in range(10):
            vh, lh = guloso_busca_local(n, adj, random.Random(s))
            assert valor_corte(arestas, lh) == vh
            assert vh <= vg
            assert vh >= W / 2
    print("OK  exato básico == exato Gray; heurística <= ótimo e >= W/2")


def teste_grafos_sem_arestas_e_peso_zero():
    for n, arestas in [(1, []), (4, []), (3, [(0, 1, 0), (1, 2, 0)])]:
        adj = construir_adjacencia(n, arestas)
        valor, lado, concluiu = exato_gray(n, adj)
        assert concluiu and valor == valor_corte(arestas, lado) == 0
        valor, lado = guloso_busca_local(n, adj, random.Random(0))
        assert valor == valor_corte(arestas, lado) == 0
    print("OK  grafos sem arestas e com peso zero")


def teste_interrupcao_preserva_corte_valido():
    n = 14
    arestas = gerar_instancia(n, semente=17)
    adj = construir_adjacencia(n, arestas)
    with patch("maxcut.time.perf_counter", side_effect=[0.0, 2.0]):
        valor, lado, concluiu = exato_gray(n, adj, limite_tempo=1.0)
    assert not concluiu
    assert len(lado) == n and lado[0] == 0 and set(lado) <= {0, 1}
    assert valor == valor_corte(arestas, lado)
    print("OK  interrupção do exato devolve corte válido")


if __name__ == "__main__":
    teste_grafo_completo()
    teste_bipartido()
    teste_exatos_concordam_e_heuristica_limitada()
    teste_grafos_sem_arestas_e_peso_zero()
    teste_interrupcao_preserva_corte_valido()
    print("Todos os testes passaram.")
