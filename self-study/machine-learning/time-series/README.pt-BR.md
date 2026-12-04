[English](README.md) · **Português**

# Séries temporais guardadas num banco de dados

A eletricidade de duas vilas inventadas e dos quatro subsistemas do Brasil, hora a hora, numa hypertable do TimescaleDB.
Consultas com janela em SQL são comparadas com o pandas, com lacunas e mudanças de relógio. As séries são desmontadas em
tendência, ciclos e resto por código escrito do zero, e seis previsões são testadas a partir de uma origem móvel, em que
nenhum modelo vê o futuro. Duas delas só copiam o passado, e algumas das outras perdem para elas.

| | |
|---|---|
| Área | [Estudo por conta própria](../../README.pt-BR.md), [aprendizado de máquina clássico](../README.pt-BR.md) |
| Linguagem e ferramentas | Python 3.12 ou mais novo com NumPy, SciPy e psycopg2; SQL do PostgreSQL 17 com TimescaleDB 2.32; pandas e statsmodels como referências, e o statsmodels para o ARIMA; a [regressão linear](../linear-regression/README.pt-BR.md) deste repositório; matplotlib para os gráficos; ruff; unittest |
| Roda em | `python`, com o serviço `postgres` e um dataset público baixado por `tools/fetch_dataset.py` |

O Python tem as bibliotecas de referência para as duas metades do trabalho, as tabelas e os modelos, e as consultas
ficam em arquivos SQL que o psql também roda.

## O que pede

Um estudo de uma série da tabela até a previsão:

- uma série horária de fonte pública, cujos arquivos são baixados por um script e nunca entram no repositório, e uma
  inventada cujas partes são conhecidas;
- uma hypertable, e uma carga que pode ser repetida sem duplicar e que corrige o que mudou;
- médias móveis, intervalos de tempo, preenchimento de lacunas e um agregado contínuo, cada um igual à mesma conta no
  pandas, com lacunas e com dias de 23 e de 25 horas;
- a decomposição em tendência, sazonalidade e resto, e a suavização exponencial, do zero e comparadas com o statsmodels;
  um ARIMA da biblioteca;
- uma regressão sobre valores passados com os mínimos quadrados deste repositório;
- um backtest com origem móvel, contra a previsão ingênua e a ingênua sazonal, que diz quando um modelo perde;
- intervalos de previsão, e quantas vezes eles contêm o que aconteceu.

## Como rodar

### Num contêiner

Da raiz do repositório (veja o [guia de execução](../../../docs/running.pt-BR.md) para a primeira configuração). A série
pública é baixada uma vez, para `data/`, que o Git ignora:

```sh
uv run tools/fetch_dataset.py ons-load-curve-2016 ons-load-curve-2017 ons-load-curve-2018 ons-load-curve-2019   # 6,1 MB
./run self-study/machine-learning/time-series test                                 # ruff, os 66 testes e a demonstração
./run self-study/machine-learning/time-series demo                                 # nove cenas, cada uma conferida
./run self-study/machine-learning/time-series run load                             # as duas vilas
./run self-study/machine-learning/time-series run load --dataset ons               # os quatro subsistemas
./run self-study/machine-learning/time-series run info                             # leituras, lacunas e pedaços
./run self-study/machine-learning/time-series run query gap_filling --limit 4      # uma consulta de sql/ e algumas linhas
./run self-study/machine-learning/time-series run windows --region SE              # cada consulta ao lado do pandas
./run self-study/machine-learning/time-series run decompose --region SE            # dia, semana e ano
./run self-study/machine-learning/time-series run backtest --region SE             # as seis previsões, de 45 origens
./run self-study/machine-learning/time-series run choose --region N NE S SE        # ordens e defasagens, no ano anterior
./run self-study/machine-learning/time-series run forecast --region SE --model arima   # um dia, hora a hora
./run self-study/machine-learning/time-series run plot --region SE                 # quatro gráficos SVG em build/plots
./run self-study/machine-learning/time-series shell                                # um shell na imagem python
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. `--region` é `VS` ou `BP`, as vilas, ou `N`, `NE`,
`S` ou `SE`, e sem ela os comandos usam `VS`. `backtest` tem `--origins`, `--step` e `--horizon`; `forecast` tem
`--back`, em que 0 prevê as horas depois da última leitura, e `--level`; `decompose` tem `--weeks` e `--robust`;
`load --fresh` começa o banco de novo. `--no-color` (antes do comando) ou a variável `NO_COLOR` desliga as cores, e
`python -m timeseries <comando> --help` lista as opções. `choose` é o comando mais longo, cerca de três minutos e meio
para os quatro subsistemas na máquina das medidas abaixo.

Sem os arquivos baixados, tudo funciona com as vilas. `load --dataset ons` diz como baixá-los, os quatro testes que os
leem são pulados, e a demonstração pula a última cena.

Os dados ficam no banco `time_series` do serviço entre uma execução e outra, e a variável `TIME_SERIES_DATABASE` dá a
ele outro nome, que começa com `time_series`. O psql o abre:

```sh
docker compose --profile postgres exec postgres psql -U study time_series
```

### Nativamente

O trabalho precisa de um servidor PostgreSQL com a extensão TimescaleDB, em que o usuário possa criar bancos. O serviço
do `compose.yaml` só responde dentro da rede dos contêineres.

| Sistema | Requisitos | Comandos, desta pasta |
|---|---|---|
| Linux | Python 3.12 ou mais novo; `pip install numpy scipy pandas statsmodels psycopg2-binary matplotlib`; PostgreSQL com TimescaleDB (2.32.1 no contêiner); ruff para as checagens de formato e lint | `export PGHOST=localhost PGUSER=... PGPASSWORD=... PGDATABASE=...`, depois `python3 -m timeseries load`, `python3 -m timeseries demo`, `python3 -m unittest discover -s tests -v` |
| macOS | o mesmo | o mesmo |
| Windows | o mesmo, e `pip install tzdata`, no PowerShell | `$env:PGHOST = "localhost"` e as outras três, depois os mesmos comandos com `python` |

O trabalho acha sozinho os vizinhos no repositório (`timeseries/neighbours.py`), então precisa do clone inteiro. O teste
inteiro rodou no contêiner (Python 3.14.10, NumPy 2.5.5, SciPy 1.18.1, pandas 3.1.2, statsmodels 0.15.0, matplotlib
3.11.2, PostgreSQL 17.12, TimescaleDB 2.32.1). Nada rodou nativamente no Linux, no macOS nem no Windows, então a segunda
coluna é o que as bibliotecas pedem, e não o registro de uma instalação.

### Exemplo

```text
$ ./run self-study/machine-learning/time-series run backtest --region SE
SE: 24 hours ahead from 45 origins, 2019-01-13 01:00 to 2019-12-31 00:00
each history has 1,344 hours; the models learn again every 9 origins

model                              MAE      RMSE   MASE    wins   in 80%    width   in 95%    width
naive                          4,437.5   5,025.2  2.252    5/45    68.1%   13,085    90.6%   20,011
seasonal naive                 2,194.9   2,852.3  1.088       -    84.9%    8,209    94.6%   12,555
Holt-Winters (from scratch)    1,735.3   2,324.5  0.838   27/45    62.2%    3,979    79.6%    6,085
Holt-Winters (statsmodels)     1,766.1   2,338.1  0.851   25/45    60.6%    3,818    76.9%    5,840
ARIMA (statsmodels)            1,034.7   1,798.0  0.491   39/45    81.5%    3,197    88.7%    4,890
regression on lags             1,185.6   1,925.3  0.552   37/45    80.0%    3,522    88.6%    5,387

MAE, RMSE and width in MW. MASE: the error over that of the seasonal naive inside each history.
wins: the origins where the MAE is below that of the seasonal naive. in 80%, in 95%: the hours that fell
inside the interval of that level, which should be 80% and 95% of them, and its mean width.

By MAE, better than the seasonal naive: Holt-Winters (from scratch), Holt-Winters (statsmodels), ARIMA
(statsmodels), regression on lags; worse than it: naive.
```

## Dados

| Dataset | O que é | Licença |
|---|---|---|
| `synthetic` | inventado: dois anos de Vila Sossego, onde o padeiro acende os fornos às quatro, e de Brejo do Pinguim, menor, com uma discoteca que só abre aos sábados. Uma tendência, um ano, uma semana, um dia e um ruído que se lembra de si mesmo, com seis lacunas, uma de 30 horas porque uma cabra comeu o cabo do medidor; 34.987 leituras | nenhuma, feito a partir de uma semente |
| `ons` | a carga horária dos quatro subsistemas do sistema elétrico brasileiro de 2016 a 2019, em megawatts médios: N (Norte), NE (Nordeste), S (Sul) e SE (Sudeste), 140.244 leituras | CC BY |

A série pública é a Curva de Carga Horária do ONS, o Operador Nacional do Sistema Elétrico, publicada no
[portal de dados abertos](https://dados.ons.org.br/dataset/curva-carga) dele. Os quatro arquivos estão registrados em
`datasets.toml`, e `timeseries/ons.py` confere o SHA-256 deles antes de ler. Os termos estão na
[lista de datasets](../../../docs/datasets.md).

O que é mudado nela aqui: os horários, que seguem o relógio de Brasília, viram instantes em UTC, e as linhas sem valor
não são carregadas. Os arquivos não dizem nada sobre o horário de verão daqueles anos, e isto é o que eles têm:

- quando o relógio adiantou, a meia-noite que não existiu tem uma linha sem valor, ou com zero. As 12 linhas desse tipo
  são descartadas, e ali não falta hora nenhuma;
- quando ele atrasou, a hora das 23:00 aconteceu duas vezes e tem uma linha. O valor dela é tomado como o da primeira
  vez: dele para a linha seguinte a carga cai mais ou menos o que cai em duas horas. A segunda vez é uma lacuna de uma
  hora, quatro em cada região. Essa é uma conclusão tirada dos números dos arquivos.

Dias fora do comum ficam como estão. Em 21/03/2018 o nordeste vai de 10.674 MW às 15:00 para 665 MW às 16:00, e o norte
de 5.075 para 842 MW. Em 25/08/2018 o nordeste tem cerca de um terço da carga do sábado anterior de noite, e metade dela
à tarde.

## Resultados

O MAE em megawatts em 45 origens de 2019, 24 horas à frente, com o MASE entre parênteses. O menor de cada linha está em
negrito:

| Subsistema | Ingênua | Ingênua sazonal | Holt-Winters, do zero | Holt-Winters, statsmodels | ARIMA | Regressão em defasagens |
|---|---:|---:|---:|---:|---:|---:|
| SE | 4.437,5 (2,25) | 2.194,9 (1,09) | 1.735,3 (0,84) | 1.766,1 (0,85) | **1.034,7 (0,49)** | 1.185,6 (0,55) |
| S | 1.751,9 (3,15) | 793,3 (1,13) | 612,4 (0,91) | 612,6 (0,91) | **380,6 (0,60)** | 451,9 (0,67) |
| NE | 815,4 (2,88) | 272,3 (0,89) | 308,6 (1,02) | 310,0 (1,02) | **188,4 (0,60)** | 227,1 (0,73) |
| N | 443,0 (2,61) | 173,1 (0,97) | 157,7 (0,90) | 160,5 (0,91) | 127,9 (0,73) | **127,3 (0,72)** |

- **O Holt-Winters perde para a cópia da semana passada no nordeste**, e em Vila Sossego, onde o erro dele é 1,65 vez o
  da cópia. Ele tem um nível, uma inclinação e uma sazonalidade de 168 horas, e cada uma delas aprende uma vez por
  semana: depois de um feriado, o mesmo dia da semana seguinte é previsto como se fosse outro.
- **Em Vila Sossego o ARIMA também perde**, por pouco (11,7 contra 11,6 MW), e só a regressão vence, também por pouco
  (11,1). A vila repete a sua semana, com um ruído que dura poucas horas: ali é difícil vencer a cópia.
- **Dois pesos vencem treze.** O ARIMA tem dois pesos, e é o mesmo que uma regressão sobre sete defasagens amarradas
  umas às outras ([o texto de conceitos](../../notes/time-series.pt-BR.md#uma-regressão-sobre-o-passado) mostra como). A
  regressão tem doze defasagens e um intercepto, todos livres, e perde para ele em três dos quatro subsistemas.
- **Alguns intervalos prometem mais do que cumprem**, como mostra a segunda tabela. Eles supõem erros de uma curva
  normal, do tamanho que tiveram dentro do histórico, e os feriados não seguem nem uma coisa nem outra. Um teste do
  trabalho numa série que segue o modelo dela encontra os 80% e os 95%, então o problema não está nas fórmulas.

A fração das horas que caiu dentro do intervalo:

| Subsistema | 80%: ingênua sazonal | Holt-Winters, do zero | ARIMA | Regressão | 95%: ingênua sazonal | Holt-Winters, do zero | ARIMA | Regressão |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| SE | 84,9% | 62,2% | 81,5% | 80,0% | 94,6% | 79,6% | 88,7% | 88,6% |
| S | 77,2% | 76,9% | 80,4% | 75,6% | 88,0% | 90,5% | 89,4% | 86,5% |
| NE | 88,2% | 76,5% | 91,3% | 85,3% | 95,2% | 89,0% | 95,4% | 93,0% |
| N | 83,7% | 76,6% | 86,8% | 83,0% | 93,5% | 91,1% | 96,1% | 91,7% |

Quais ordens e quais defasagens usar foi escolhido nas 40 origens antes dessas, de março de 2018 a janeiro de 2019, pelo
menor MASE médio dos quatro subsistemas (`run choose --region N NE S SE`):

| Candidato | MASE médio |
|---|---:|
| **ARIMA (1, 0, 0)(1, 0, 0)** | **0,873** |
| ARIMA (2, 0, 1)(0, 0, 1) | 0,893 |
| ARIMA (1, 0, 1)(1, 0, 1) | 0,894 |
| ARIMA (2, 0, 1)(1, 0, 1) | 0,902 |
| ARIMA (2, 0, 0)(2, 0, 0) | 0,903 |
| **defasagens 1, 2, 24, 25, 26, 168, 169, 170, 192, 193, 336, 337** | **0,808** |
| defasagens 1, 2, 3, 24, 25, 48, 168, 169, 336 | 0,833 |
| defasagens de 1 a 25, 48, 49, 168, 169, 170, 192, 193, 336, 337 | 0,834 |
| defasagens 1, 2, 24, 25, 168, 169 | 0,882 |

O trecho de 2019 foi olhado uma vez antes dessa escolha, com o ARIMA (2, 0, 1)(1, 0, 1) e as nove defasagens da tabela,
que eram os primeiros palpites. A escolha usou só o trecho anterior a ele, mas quem fez a lista de candidatos já tinha
visto 2019. A ordem também mudou de um ano para o outro: em 2018 a regressão estava na frente do ARIMA.

Tudo aqui é determinístico: as sementes das vilas são 158 e 851, e os modelos não sorteiam nada. As tabelas foram feitas
no contêiner com as versões acima, numa máquina com um Intel Core i7-13620H. Os últimos dígitos podem mudar com outra
versão das bibliotecas.

## Conceitos

- **Hypertable.** Uma tabela só para quem consulta, e um pedaço a cada 90 dias para quem guarda. Uma consulta com
  condição no instante lê só os pedaços de que precisa.
- **Uma carga que pode ser repetida.** `INSERT … ON CONFLICT … DO UPDATE` na chave (região, instante): uma linha que já
  está lá fica, e uma com outro valor é corrigida.
- **Molduras de janela.** `RANGE` com um intervalo mede tempo, e `ROWS` conta linhas. Depois de uma lacuna, só a
  primeira são as últimas 24 horas.
- **Dias locais.** `time_bucket` com fuso horário faz dias de 23 e de 25 horas quando o relógio muda.
- **Preencher lacunas com o passado.** Os modelos leem uma série em que uma hora que falta toma o valor de uma semana
  antes, ou a última leitura. A interpolação usa o futuro, e nenhuma previsão parte dela.
- **Agregado contínuo.** A tabela diária já pronta, certa no momento da última atualização.
- **Decomposição.** $y_t = T_t + S_t + R_t$, pela média móvel clássica, pelo STL com retas locais, e pelo STL repetido
  para dois ciclos. O custo cresce com o comprimento da série vezes a largura dos suavizadores.
- **Holt-Winters.** Um nível, uma inclinação e uma sazonalidade que se movem por uma parte do erro. Uma passada pelo
  histórico para cada conjunto de pesos, e o L-BFGS-B procura os pesos.
- **ARIMA e regressão em defasagens.** A mudança em relação à semana anterior se lembra da última hora e do último dia;
  uma reta sobre valores passados diz o mesmo com mais liberdade.
- **Origem móvel.** Aprender com o que veio antes de um momento, prever, comparar com o que veio depois, e ir para o
  próximo.
- **MASE e cobertura.** O erro dividido pelo da ingênua sazonal, e a fração das horas que um intervalo contém.

```mermaid
flowchart LR
    S[synthetic.py, ons.py] --> D[(load_reading)]
    D --> Q[sql/, windows.py]
    D --> A[(daily_load)]
    D --> H[series.sql: sem lacunas, só com o passado]
    H --> P[decomposition.py]
    H --> B[backtest.py]
    M[models.py] --> B
    W[smoothing.py] --> M
    L[linear-regression] --> M
```

A explicação completa, com um exemplo feito à mão para cada ideia, está em
[Séries temporais](../../notes/time-series.pt-BR.md).

## Testes

`tests/run-tests.sh` roda quatro checagens: `ruff format --check`, `ruff check` com as regras de `ruff.toml`, os 66
testes de `tests/` com o unittest, e a demonstração. Cada teste tem o nome do que mostra:

- `test_database.py`: carregar de novo não acrescenta nada e uma correção muda uma linha; uma carga que falha no meio
  não deixa nada; uma semana lê um pedaço ou dois; cada consulta contra o pandas, com lacunas e mudanças de relógio e
  com lacunas ao acaso; o preenchimento que não vê o futuro; o agregado antes e depois de uma atualização;
- `test_decomposition.py`: exemplos à mão; as partes que fizeram uma série encontradas de novo; a decomposição clássica,
  o loess, o STL e o MSTL contra o statsmodels;
- `test_smoothing.py`: um passo à mão; as recorrências, a busca e os intervalos contra o statsmodels; o crescimento do
  erro contra uma simulação;
- `test_backtest.py`: cada modelo à mão; 1000 MW a mais a partir de uma origem que não mudam previsão nenhuma; as
  medidas à mão; a cobertura de um modelo que é o certo;
- `test_ons.py`: o relógio dos arquivos em linhas inventadas; as mensagens para arquivos que faltam ou que mudaram; e,
  quando eles foram baixados, as lacunas, as consultas contra o pandas e a regressão contra as duas previsões ingênuas
  em cada subsistema;
- `test_cli.py`: cada comando de ponta a ponta, e as mensagens para pedidos errados.

```sh
./run self-study/machine-learning/time-series test
```

Duas coisas foram encontradas no statsmodels 0.15.0, e os testes dizem onde estão:

- a previsão de `ExponentialSmoothing` nos passos que são múltiplos do período usa a sazonalidade de antes da última
  mudança dela. Ali o teste compara com `ETSModel`, da mesma biblioteca, que concorda com este trabalho em todos os
  passos;
- a busca de `ExponentialSmoothing` mantém $\alpha + \gamma$ até 1. A busca deste trabalho deixa cada um ir até 0,9999,
  e termina com um erro quadrático igual ou menor. Do próprio palpite inicial, a biblioteca parou em pesos ruins em
  algumas origens, e por isso aqui ela parte do mesmo palpite que o código do zero.

## Limitações

- Tudo é aditivo: os ciclos não crescem com o nível, e os intervalos também não.
- Não há feriados, temperatura nem calendário nos modelos. O Natal é uma surpresa todo ano.
- O Holt-Winters tem uma sazonalidade, a semana. As formas com um dia e uma semana ao mesmo tempo não estão aqui.
- Uma previsão vai 24 horas à frente nas tabelas. O ARIMA prevê até uma semana, porque soma a semana anterior.
- Os intervalos vêm de fórmulas e de uma curva normal, para uma hora por vez. Eles não são corrigidos pelo que o
  backtest encontra, e não dizem nada sobre um dia inteiro estar dentro.
- Os modelos aprendem com oito semanas e não têm ciclo anual. O ciclo anual da decomposição das vilas vem de só dois
  anos, e não consegue distinguir o ano do que aconteceu uma vez.
- 45 origens são 45 dias. As horas deles não são independentes, e nenhum teste diz quais diferenças são mais que acaso.
- O relógio de Brasília está escrito nas consultas que precisam do dia local, e no agregado contínuo. Uma região com
  outro relógio precisaria das suas.
- Os quatro arquivos foram baixados em dezembro de 2026. O ONS pode corrigir dados publicados, e então o checksum deixa
  de bater, e a mensagem diz isso.
- Os testes e a demonstração usam bancos com nomes fixos (`test_time_series…` e `time_series_demo`), que eles criam e
  apagam, então duas execuções ao mesmo tempo num servidor atrapalham uma à outra.

## Além do enunciado

- **STL e MSTL do zero**, com a forma robusta, iguais aos do statsmodels até cerca de $10^{-12}$:
  `run decompose --robust`.
- **Escolher separado de relatar**: `run choose` compara ordens e defasagens no trecho anterior ao do `backtest`.
- **Uma demonstração** com uma cabra, um agregado desatualizado e a conferência de que ninguém olha para o futuro:
  `demo`.
- **Gráficos** das partes, de um dia por quatro modelos, e do erro por horas à frente: `run plot`.

## Para outros trabalhos

As decomposições, os modelos e o backtest leem arrays do NumPy e não precisam do banco:

```python
import sys

sys.path.insert(0, "/work/self-study/machine-learning/time-series")
from timeseries.backtest import Plan, backtest
from timeseries.decomposition import mstl
from timeseries.models import LagRegression, SeasonalNaive

parts = mstl(values, (24, 168))  # values: um por hora, sem lacunas
parts.trend, parts.seasonal, parts.remainder
results = backtest(values, [SeasonalNaive(), LagRegression()], Plan(origins=20))
results[1].mase, results[1].coverage(0.95)
```

A regressão em defasagens usa `normal_equation` da [regressão linear](../linear-regression/README.pt-BR.md). As tabelas,
as chaves e as triggers do PostgreSQL estão na [área de bancos de dados](../../../databases/README.pt-BR.md), e o
[armazenamento chave-valor](../../../databases/lsm-store/README.pt-BR.md) mostra outro jeito de receber muitas escritas que
chegam em ordem de tempo.

## Referências

- HYNDMAN, R. J.; ATHANASOPOULOS, G. Forecasting: Principles and Practice. 3. ed. OTexts, 2021.
- HYNDMAN, R. J.; KOEHLER, A. B.; ORD, J. K.; SNYDER, R. D. Forecasting with Exponential Smoothing: The State Space
  Approach. Springer, 2008.
- BOX, G. E. P.; JENKINS, G. M.; REINSEL, G. C. Time Series Analysis. Wiley, 2008.
- CLEVELAND, W. S. Robust locally weighted regression and smoothing scatterplots. Journal of the American Statistical
  Association, 74(368), 829–836, 1979.
- HYNDMAN, R. J.; KOEHLER, A. B. Another look at measures of forecast accuracy. International Journal of Forecasting,
  22(4), 679–688, 2006.
- TASHMAN, L. J. Out-of-sample tests of forecasting accuracy: an analysis and review. International Journal of
  Forecasting, 16(4), 437–450, 2000.
- SEABOLD, S.; PERKTOLD, J. Statsmodels: econometric and statistical modeling with Python. Proceedings of the 9th Python
  in Science Conference, 92–96, 2010.
- Os manuais do TimescaleDB, do PostgreSQL 17, do pandas 3.1 e do statsmodels 0.15.

Onde e quando cada item foi conferido está nas
[referências de estudo por conta própria](../../../docs/references/self-study.md).
