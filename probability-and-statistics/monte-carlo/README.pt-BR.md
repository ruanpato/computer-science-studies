[English](README.md) · **Português**

# Distribuições de probabilidade e simulação de Monte Carlo

A Poisson, a normal e a exponencial sorteadas a partir de números uniformes, o teorema central do limite, um número achado atirando
migalhas num pastel, intervalos de confiança, e os testes z e t. Numa simulação a verdade é conhecida, e toda promessa pode ser
conferida: com que frequência um intervalo de 95% contém a média, com que frequência um teste erra, e onde as receitas usuais falham.

| | |
|---|---|
| Área | [Probabilidade e estatística](../README.pt-BR.md) |
| Linguagem e ferramentas | Python 3.12 ou mais novo com NumPy; os trabalhos do [modelo Beta-Binomial](../../self-study/bayesian-and-stochastic/beta-binomial/README.pt-BR.md) e das [cadeias de Markov](../../self-study/bayesian-and-stochastic/markov-chains/README.pt-BR.md) deste repositório; SciPy nos testes e matplotlib para os gráficos; ruff; unittest |
| Roda em | `python` |

Está escrito em Python com NumPy, porque uma simulação são vinte mil amostras de uma vez, uma linha de um array para cada uma. É um
pacote com linha de comando e não um notebook, para que os testes rodem tudo.

## O que pede

- implementar os sorteios e a função de massa ou de densidade da Poisson, da normal e da exponencial, e comparar histogramas com a
  teoria;
- mostrar o teorema central do limite com as médias de amostras de vários tamanhos;
- estimar uma quantidade por Monte Carlo, e mostrar o erro diminuindo com o número de amostras;
- construir intervalos de confiança para uma média e para uma proporção, e medir a cobertura deles;
- implementar um teste z e um teste t, e medir o erro do tipo I e o poder;
- explicar cada ideia com as suas fórmulas, ao lado dos gráficos.

## Como rodar

### Num contêiner

Da raiz do repositório (veja o [guia de execução](../../docs/running.pt-BR.md) para a primeira configuração):

```sh
./run probability-and-statistics/monte-carlo test                       # ruff e os 72 testes
./run probability-and-statistics/monte-carlo run draw poisson           # sorteios ao lado da fórmula; também normal e exponential
./run probability-and-statistics/monte-carlo run limit exponential      # as médias de amostras cada vez maiores
./run probability-and-statistics/monte-carlo run estimate pastel        # uma área achada atirando migalhas
./run probability-and-statistics/monte-carlo run race                   # quatro maneiras de gastar os mesmos pontos
./run probability-and-statistics/monte-carlo run mean exponential       # a cobertura de três intervalos para uma média
./run probability-and-statistics/monte-carlo run proportion             # e de três para uma proporção
./run probability-and-statistics/monte-carlo run fan                    # trinta intervalos, desenhados
./run probability-and-statistics/monte-carlo run bootstrap exponential  # intervalos que reamostram os dados
./run probability-and-statistics/monte-carlo run sample 112 118 109 121 115 --claim 120   # os seus próprios números
./run probability-and-statistics/monte-carlo run errors                 # com que frequência uma afirmação verdadeira é rejeitada
./run probability-and-statistics/monte-carlo run power                  # e uma falsa
./run probability-and-statistics/monte-carlo run peek                   # testar até funcionar
./run probability-and-statistics/monte-carlo run page                   # uma página interativa, em build/plots/limit.html
./run probability-and-statistics/monte-carlo run plot                   # cinco gráficos SVG em build/plots
./run probability-and-statistics/monte-carlo demo                       # dez cenas, cada uma conferida
./run probability-and-statistics/monte-carlo shell                      # um shell na imagem python
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. `--repeats`, `--sizes` e `--seed` dão o tamanho de uma simulação,
`--level` o nível de um intervalo, e `--alpha` o de um teste. `--no-color` (antes do comando) ou a variável `NO_COLOR` desliga as cores, e
`python -m montecarlo --help` lista os comandos.

### Nativamente

| Sistema | Requisitos | Comandos, a partir desta pasta |
|---|---|---|
| Linux | Python 3.12 ou mais novo e `pip install numpy`; `pip install scipy` para os testes e `matplotlib` para o `plot`; ruff para as checagens de formato e de lint | `python3 -m montecarlo limit`, `python3 -m montecarlo demo`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | os mesmos | os mesmos |
| Windows | os mesmos, no PowerShell, ou `uv` | `uv run --no-project --with numpy python -m montecarlo demo` e `uv run --no-project --with numpy --with scipy --with matplotlib python -m unittest discover -s tests -v` |

Os testes e todos os comandos deste README rodaram no contêiner (Python 3.14.10, NumPy 2.5.5, SciPy 1.18.1, matplotlib 3.11.2, ruff
0.17.6). Nada rodou nativamente: a máquina Windows deste trabalho só tem Python pelo `uv`, sem o NumPy.

### Exemplo

Dez pastéis de uma barraca que promete 120 gramas (`run sample --sigma 5`):

```text
10 values, mean 115.4, standard deviation 4.99333
t interval at 95%: 111.828 to 118.972
z interval at 95%: 112.301 to 118.499, with sigma 5

claim: the mean is 120; alternative: it is not 120
test  statistic    p-value  at 0.05
t       -2.9132   0.017222   reject
z       -2.9093  0.0036224   reject
```

As médias de $n$ esperas exponenciais, em erros padrão a partir da média verdadeira (`run limit`). A última linha é a normal:

```text
     1 |                        @@@@@@@@%##*++=----:::::::..............|
     2 |                    .+%@@@@@@@@@%%%#*++===--:::::...............|
     5 |              . ..:-=+#%%@@@@@@@@%%##**===----::::..............|
    30 |       .........::--=+**#%%@@@@@@@%%###++==--::::...............|
   200 |   ............:::-===+*##%%@@@@@@@%%##*++==-::::...............|
normal |...............:::--==+**#%%@@@@@@@@%%#**+==--:::...............|
      -4                                0                               4
```

## Conceitos

- **Inversão.** O menor $x$ com $P(X \le x) > U$ tem a distribuição de $X$: uma fórmula para a exponencial, e uma busca numa tabela para a
  Poisson. Box e Muller transformam duas uniformes em duas normais.
- **Teorema central do limite.** A média de $n$ sorteios tem desvio padrão $\sigma/\sqrt n$, e a distribuição dela tende à normal, num
  ritmo que depende de quão torta é a fonte. Sem variância não há teorema.
- **Monte Carlo.** $\frac1n \sum g(X_i)$ estima $`\mathrm{E}\,g(X)`$ com erro padrão $\sigma_g/\sqrt n$, em qualquer número de dimensões.
- **Intervalo de confiança.** Uma receita que contém a verdade em 95% das amostras. A t substitui o 1,96 quando $\sigma$ vem da amostra.
- **Proporção.** Wald, $\hat p \pm z\sqrt{\hat p(1 - \hat p)/n}$, falha quando poucos sucessos são esperados. Wilson inverte o teste, e
  Clopper-Pearson as caudas exatas.
- **Bootstrap.** A amostra faz o papel da população, e é amostrada de novo com repetição.
- **Testes.** O p-valor, o erro do tipo I, que é escolhido, e o poder, que depende da verdade e de $n$.

A explicação completa, com os gráficos ao lado das fórmulas, está em dois textos:
[Distribuições, o teorema central do limite e Monte Carlo](../notes/monte-carlo-simulation.pt-BR.md) e
[Intervalos de confiança e testes](../notes/intervals-and-tests.pt-BR.md).

## Resultados

Onde as receitas usuais falham, cada número de 20.000 amostras, com erros padrão de 0,15 a 0,33 ponto percentual, e ao lado do valor
exato onde existe um:

| O que foi prometido | O que foi medido | Exato |
|---|---:|---:|
| 95%: $`\bar x \pm 1{,}96\, s/\sqrt n`$, cinco valores normais | 87,92% | 87,84% |
| 95%: o intervalo t, cinco valores normais | 95,19% | 95,00% |
| 95%: o intervalo t, cinco valores exponenciais | 87,93% | |
| 95%: o intervalo de Wald, 20 tentativas, $p = 0{,}02$ | 33,25% | 33,18% |
| 95%: o intervalo de Wald, 1.000 tentativas, $p = 0{,}002$ | 86,04% | 86,39% |
| 95%: o intervalo de Wilson, 20 tentativas, $p = 0{,}02$ | 94,01% | 94,01% |
| 5% das afirmações verdadeiras rejeitadas: o teste t, dez valores normais | 4,96% | 5,00% |
| 5%: o teste z com o $s$ da amostra, cinco valores normais | 12,08% | 12,16% |
| 5%: o teste z, feito de novo a cada dez valores, dez vezes | 19,75% | 19,34% |

O [modelo Beta-Binomial](../../self-study/bayesian-and-stochastic/beta-binomial/README.pt-BR.md) põe Wald, Wilson e Clopper-Pearson ao
lado de intervalos de credibilidade bayesianos, para amostras pequenas e todo $p$.

## Testes

`tests/run-tests.sh` roda três checagens: `ruff format --check`, `ruff check` com as regras de `ruff.toml`, e os 72 testes de `tests/`
com unittest, cada um com o nome do que mostra:

- `test_distributions.py`: a massa, a densidade, a função de distribuição e os momentos de onze distribuições contra o SciPy; a média, a
  variância e a maior diferença de 40.000 sorteios de cada uma; a Poisson sorteada de duas maneiras; o menor e o maior número uniforme;
- `test_limit.py`: o espalhamento, a assimetria e a distância até a normal das médias, contra os exatos e a gama do SciPy; a Cauchy; a
  área do pastel contra uma integral; o erro das estimativas em 400 execuções, e a sua inclinação de $-1/2$;
- `test_intervals.py`: cada intervalo contra o SciPy ou contra o trabalho do modelo Beta-Binomial; a cobertura de 40.000 amostras contra a
  exata, para nove pares de $n$ e $p$; o bootstrap contra as 27 cópias de três valores e contra o `scipy.stats.bootstrap`;
- `test_testing.py`: estatísticas e p-valores contra o SciPy, o teste que concorda com o seu intervalo, o erro do tipo I e o poder contra as
  fórmulas, o poder do t contra a t não central, e as olhadas contra uma normal em duas dimensões;
- `test_note.py`: os números e os gráficos dos dois textos de conceitos, e as tabelas deste README, nos dois idiomas;
- `test_cli.py`: a interface de ponta a ponta, os relatórios contra `tests/expected/`, as mensagens para valores errados, as cores, a
  demonstração, a página e os gráficos.

Um número simulado é aceito a até 4,5 dos seus erros padrão, que vêm da distribuição exata e do número de amostras. Um programa certo passa
com praticamente qualquer semente, e as sementes são fixas.

```sh
./run probability-and-statistics/monte-carlo test
```

## Limitações

- Uma amostra de cada vez: não há teste de duas médias, de uma variância ou de mais de dois grupos.
- Os sorteios começam dos números uniformes do NumPy, e nada aqui testa esse gerador.
- A Poisson usa uma tabela, e por isso a média dela vai até 1.000.000. Um método de rejeição não precisaria de tabela.
- Um número uniforme é um múltiplo de $2^{-53}$, e por isso nenhum sorteio exponencial com taxa 1 passa de 36,7, e nenhum normal passa de
  8,6 desvios padrão. Probabilidades abaixo de $10^{-16}$ não podem ser simuladas.
- O quantil da t vem de uma bisseção no trabalho do modelo Beta-Binomial, que é lenta perto do SciPy. Ele é calculado uma vez para cada
  tamanho.
- O bootstrap aparece só para a média, com dois intervalos. O intervalo BCa não está aqui.
- Para dados exponenciais não há cobertura exata ao lado da simulada, a não ser num teste, em que o intervalo do qui-quadrado a dá.
- A página interativa mostra médias sorteadas quando ela foi escrita. Ela não sorteia outras. Foi vista num navegador só no tema claro, na
  largura de um computador e na de um celular.
- Os testes recalculam sorteios a partir de sementes e os comparam com relatórios guardados. O NumPy não promete os mesmos sorteios em toda
  versão futura; se eles mudarem, `tests/expected/` e alguns números dos textos têm de ser gerados de novo.

## Além do que foi pedido

- **Uma página interativa** da distribuição da média da amostra, com um controle para $n$ e cinco fontes, num arquivo HTML sem
  bibliotecas: `run page`.
- **Intervalos de bootstrap** ao lado dos analíticos: `run bootstrap`.
- **Os valores exatos ao lado dos simulados**: a distância até a normal, a cobertura, o poder do teste t por uma integral, e o erro de um
  teste que é repetido.
- **Uma fonte sem variância**, em que o teorema não vale: `run limit cauchy`.
- **Quatro maneiras de gastar os mesmos pontos**, com a variância de cada uma: `run race`.
- **Espiar** os dados até o teste rejeitar: `run peek`.
- **Os seus próprios números**, com o intervalo e os testes deles: `run sample`.
- **O pastel desenhado com as suas migalhas**, e trinta intervalos com os que erram: `run estimate pastel` e `run fan`.
- **Uma demonstração roteirizada** em dez cenas, cada uma conferida: `demo`.

## Referências

- BARBETTA, P. A.; REIS, M. M.; BORNIA, A. C. Estatística para cursos de engenharia e informática. 2. ed. Atlas, 2008.
- BUSSAB, W. O.; MORETTIN, P. A. Estatística básica. 5. ed. Saraiva, 2002.
- FELLER, W. An introduction to probability theory and its applications. 3. ed. Wiley, 1968. v. 1.
- MAGALHÃES, M. N.; LIMA, A. C. P. Noções de probabilidade e estatística. 7. ed. Edusp, 2011.
- STUDENT. The probable error of a mean. Biometrika, 6(1), 1, 1908.
- METROPOLIS, N.; ULAM, S. The Monte Carlo method. Journal of the American Statistical Association, 44(247), 335-341, 1949.
- BOX, G. E. P.; MULLER, M. E. A note on the generation of random normal deviates. The Annals of Mathematical Statistics, 29(2),
  610-611, 1958.
- ARMITAGE, P.; MCPHERSON, C. K.; ROWE, B. C. Repeated significance tests on accumulating data. Journal of the Royal Statistical
  Society, Series A, 132(2), 235, 1969.

Onde e quando cada entrada foi conferida está nas
[referências de probabilidade e estatística](../../docs/references/probability-and-statistics.md). Os artigos sobre os intervalos para uma
proporção e sobre o bootstrap estão nas [referências do estudo por conta própria](../../docs/references/self-study.md).
