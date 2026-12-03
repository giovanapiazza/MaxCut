# MaxCut (Corte Máximo)

Trabalho da disciplina de Problemas e Algoritmos da UNIPAMPA, campus Bagé, por
Giovana Costa Piazza e Rodrigo Chaves.

O problema do Corte Máximo consiste em dividir os vértices de um grafo em dois
grupos de modo a maximizar a soma dos pesos das arestas entre os grupos. O
projeto compara duas estratégias em Python:

- **Exata com código de Gray.** Enumera as partições alterando a posição de um
  vértice por vez e atualiza o peso do corte a partir das arestas desse vértice.
- **Heurística gulosa com busca local.** Constrói um corte inicial e o melhora
  movendo um vértice por vez quando a mudança aumenta o peso do corte.

| Arquivo | Conteúdo |
|---|---|
| `maxcut.py` | Implementações, enumeração básica usada como referência e demonstração |
| `testes.py` | Validação em grafos completos, bipartidos e aleatórios |
| `experimentos.py` | Geração de instâncias, medição, CSV e gráficos opcionais |
| `resultados/` | CSV, gráficos e registros de execução e testes |
| `relatorio/` | Relatório técnico em PDF e fonte LaTeX |

O código considera grafo simples, não direcionado, com n ≥ 1 e pesos inteiros
não negativos. As instâncias experimentais usam pesos entre 1 e 10.

## Executar

Use Python 3.8 ou superior. Rode na raiz do repositório.

```bash
python maxcut.py
python testes.py
python experimentos.py --limite 60 --execucoes 10 --saida resultados_dupla.csv
```

O triângulo da demonstração tem arestas de pesos 5, 4 e 2. O corte ótimo vale
9 e separa o vértice 1 dos vértices 0 e 2.

A rodada padrão tenta o exato em 10, 14, 18, 20, 22, 24, 26, 28 e 29 vértices.
Para ajustar à máquina da dupla, passe a lista com `--tamanhos-exato`. O exato
verifica o limite a cada 4096 transições. No CSV, `NAO (limite)` indica
interrupção e `n/a` indica que o exato não foi executado. As colunas de ótimo
e de razão ficam vazias quando a execução exata é interrompida. Quando o ótimo
é zero, a razão fica vazia por ser indefinida. Nas instâncias com W = 0,
a coluna `heur_div_W` também fica vazia.

Cada valor de n usa um grafo com semente 42 + n, probabilidade 0,5 por par
e pesos uniformes em [1,10]. Os algoritmos recebem a mesma adjacência para
cada n. A heurística roda com sementes de 0 a 9 na configuração padrão.

## Gerar os gráficos

Apenas esta etapa requer Matplotlib (3.6 ou superior).

```bash
python -m pip install matplotlib
python experimentos.py --somente-graficos --saida resultados_dupla.csv --graficos figuras
```

O comando acima usa o CSV da sua execução. Para recriar os gráficos
versionados, passe `--saida resultados/resultados.csv`.

## Resultados da rodada registrada

A rodada foi executada em **3 de dezembro de 2026**, em Linux x86-64,
com Python 3.12.16 e uma CPU AMD EPYC 9V45 reportada pelo ambiente. Foi usado
um grafo por tamanho, uma execução do exato quando previsto e dez repetições da
heurística em cada grafo. Os tempos de parede incluem as chamadas dos algoritmos.
A geração do grafo, a construção da adjacência e a verificação dos cortes
ficam fora da medição. Os tempos podem variar conforme a máquina.

| Indicador | Resultado |
|---|---|
| Tamanhos de grafo avaliados | 14 |
| Tamanhos com ótimo certificado | 8 |
| Maior tamanho certificado | 28 vértices em 50,57 s |
| Primeiro caso interrompido | 29 vértices, com limite de 60 s |
| Faixa dos cortes heurísticos médios em relação ao ótimo | 95,51% a 98,10% |
| Tempo heurístico médio com 1000 vértices | 90,85 ms |

A heurística teve menor tempo em todos os casos com ótimo certificado. Seu
custo depende dos vértices, das arestas e das trocas realizadas. A enumeração
exata considera duas vezes mais partições a cada vértice acrescentado. O
limite observado vale para estas instâncias e este ambiente.

Consulte o [relatório técnico](relatorio/Relatorio_Corte_Maximo.pdf), o
[CSV completo](resultados/resultados.csv), o [gráfico de
tempo](resultados/tempo.pdf), o [gráfico de qualidade](resultados/qualidade.pdf)
e a [saída dos testes](resultados/testes.txt).
