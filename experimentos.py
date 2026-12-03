"""Mede os algoritmos e exporta os resultados em CSV."""
import argparse
import csv
import random
import statistics
import time
from maxcut import (
    construir_adjacencia, exato_gray, gerar_instancia, guloso_busca_local, valor_corte,
)

TAMANHOS_EXATO = [10, 14, 18, 20, 22, 24, 26, 28, 29]
TAMANHOS_HEURISTICA = [50, 100, 200, 500, 1000]
DENSIDADE = 0.5
SEMENTE_INSTANCIA = 42


def gerar_graficos(arquivo_csv, pasta):
    """Recria os gráficos a partir de um CSV, sem repetir as medições."""
    from pathlib import Path
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    with open(arquivo_csv, newline="", encoding="utf-8") as arquivo:
        dados = list(csv.DictReader(arquivo))
    pasta = Path(pasta)
    pasta.mkdir(parents=True, exist_ok=True)
    completos = [r for r in dados if r["exato_concluiu"] == "sim"]
    interrompidos = [r for r in dados if r["exato_concluiu"] == "NAO (limite)"]
    com_razao = [r for r in completos if r["razao_media"]]

    plt.rcParams.update({"font.size": 11, "axes.spines.top": False,
                         "axes.spines.right": False})
    fig, ax = plt.subplots(figsize=(8, 3.8), layout="constrained")
    ax.plot([int(r["n"]) for r in dados],
            [float(r["tempo_heur_medio_s"]) for r in dados], "o-",
            color="#007F79", label="Guloso + busca local (média)")
    ax.plot([int(r["n"]) for r in completos],
            [float(r["tempo_exato_s"]) for r in completos], "s-",
            color="#244E86", label="Gray (concluído)")
    if interrompidos:
        ax.scatter([int(r["n"]) for r in interrompidos],
                   [float(r["tempo_exato_s"]) for r in interrompidos], marker="^",
                   color="#B54823", label="Gray (interrompido)", zorder=3)
    ax.set(xscale="log", yscale="log", xlabel="Número de vértices (n)",
           ylabel="Tempo (s)", title="Tempo de execução por tamanho")
    ax.grid(alpha=.25)
    ax.legend(loc="lower right", frameon=False)
    fig.savefig(pasta / "tempo.pdf")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(8, 3.8), layout="constrained")
    ax.axhline(100, color="#6C767F", linestyle="--", linewidth=1, label="Ótimo")
    for chave, cor, marca, legenda in [
        ("razao_media", "#007F79", "o", "Média"),
        ("razao_min", "#B54823", "s", "Mínimo"),
    ]:
        ax.plot([int(r["n"]) for r in com_razao],
                [100 * float(r[chave]) for r in com_razao],
                marker=marca, color=cor, label=legenda)
    ax.set(xlabel="Número de vértices (n)", ylabel="Corte heurístico / ótimo (%)",
           title="Qualidade nas instâncias com ótimo certificado")
    ax.set_xticks([int(r["n"]) for r in com_razao])
    ax.set_ylim(top=102)
    ax.grid(alpha=.25)
    ax.legend(frameon=False, ncol=3, loc="lower right")
    fig.savefig(pasta / "qualidade.pdf")
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limite", type=float, default=60.0, help="tempo limite do exato (s)")
    ap.add_argument("--execucoes", type=int, default=10, help="execuções independentes da heurística")
    ap.add_argument("--saida", default="resultados.csv")
    ap.add_argument("--tamanhos-exato", type=int, nargs="+", default=TAMANHOS_EXATO)
    ap.add_argument("--graficos", metavar="PASTA", help="gera gráficos a partir do CSV")
    ap.add_argument("--somente-graficos", action="store_true",
                    help="lê o arquivo de --saida sem repetir o experimento")
    a = ap.parse_args()
    if a.somente_graficos:
        if not a.graficos:
            ap.error("--somente-graficos requer --graficos PASTA")
        gerar_graficos(a.saida, a.graficos)
        return
    if a.execucoes < 1 or not 0 < a.limite < float("inf"):
        ap.error("informe número positivo de execuções e limite positivo e finito")
    if min(a.tamanhos_exato) < 1:
        ap.error("os tamanhos devem ser positivos")

    linhas = []
    cab = ["n", "m", "W", "tempo_exato_s", "otimo", "exato_concluiu",
           "tempo_heur_medio_s", "heur_valor_medio", "heur_valor_min", "heur_valor_max",
           "razao_media", "razao_min", "heur_div_W"]
    print(f"{'n':>5} {'m':>7} {'t_exato(s)':>11} {'ótimo':>7} {'t_heur(ms)':>11} "
          f"{'heur média':>11} {'razão':>7}")
    for n in sorted(set(a.tamanhos_exato + TAMANHOS_HEURISTICA)):
        arestas = gerar_instancia(n, DENSIDADE, 10, SEMENTE_INSTANCIA + n)
        adj = construir_adjacencia(n, arestas)
        W = sum(w for _, _, w in arestas)

        # Mede o exato nos tamanhos selecionados.
        t_ex, otimo, concluiu = None, None, False
        if n in a.tamanhos_exato:
            t0 = time.perf_counter()
            val, lado, concluiu = exato_gray(n, adj, a.limite)
            t_ex = time.perf_counter() - t0
            assert valor_corte(arestas, lado) == val
            if concluiu:
                otimo = val

        # Usa uma semente por repetição da heurística.
        tempos, valores = [], []
        for k in range(a.execucoes):
            t0 = time.perf_counter()
            v, l = guloso_busca_local(n, adj, random.Random(k))
            tempos.append(time.perf_counter() - t0)
            assert valor_corte(arestas, l) == v
            assert 2 * v >= W
            assert otimo is None or v <= otimo
            valores.append(v)
        vm = statistics.mean(valores)
        razoes = [v / otimo for v in valores] if otimo else None
        linhas.append([n, len(arestas), W,
                       f"{t_ex:.6f}" if t_ex is not None else "",
                       otimo if otimo is not None else "",
                       ("sim" if concluiu else "NAO (limite)") if t_ex is not None else "n/a",
                       f"{statistics.mean(tempos):.9f}", f"{vm:.2f}", min(valores), max(valores),
                       f"{statistics.mean(razoes):.4f}" if razoes else "",
                       f"{min(razoes):.4f}" if razoes else "",
                       f"{vm / W:.4f}" if W else ""])
        r = linhas[-1]
        otimo_exibido = str(otimo) if otimo is not None else "-"
        print(f"{n:>5} {len(arestas):>7} {r[3] or '-':>11} {otimo_exibido:>7} "
              f"{statistics.mean(tempos)*1000:>11.3f} {vm:>11.1f} {r[10] or '-':>7}")

    with open(a.saida, "w", newline="", encoding="utf-8") as f:
        csv.writer(f, lineterminator="\n").writerows([cab] + linhas)
    print(f"\nResultados salvos em {a.saida}")
    if a.graficos:
        gerar_graficos(a.saida, a.graficos)


if __name__ == "__main__":
    main()
