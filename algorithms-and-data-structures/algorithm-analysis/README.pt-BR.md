[English](README.md) · **Português**

# Análise de algoritmos

O que a análise de algoritmos prevê para o merge sort, o quick sort, a busca binária e um vetor dinâmico, ao lado do
que foi medido. O programa resolve as recorrências calculando-as, compara as fórmulas com as comparações contadas pela
[bancada de ordenação](../data-structures/sorting-bench/README.pt-BR.md), acha o crescimento que se ajusta a cada
medida e desenha os gráficos. Os testes dele calculam de novo cada número do texto de conceito sobre o assunto.

| | |
|---|---|
| Área | [Algoritmos e estruturas de dados](../README.pt-BR.md) |
| Linguagem e ferramentas | Python 3.12 ou mais novo com a biblioteca padrão; matplotlib, só para os gráficos SVG; ruff; unittest |
| Roda em | `python` |

O Python tem inteiros de qualquer tamanho, então as contagens são exatas, e a biblioteca padrão dele basta para as somas.

## O que pede

Um texto que ensina a notação do crescimento, as recorrências com o teorema mestre e a análise amortizada, e confere
cada uma com medidas.

- $O$, $\Omega$ e $\Theta$ com as definições e casos resolvidos;
- as recorrências do merge sort, do quick sort e da busca binária por substituição, pela árvore de recursão e pelo teorema
  mestre;
- os métodos agregado, contábil e do potencial num vetor dinâmico;
- cada previsão ao lado das medidas da bancada de ordenação, com a curva medida junto da prevista;
- os gráficos desenhados a partir do arquivo CSV da bancada por um comando, e cada fórmula conferida por uma conta.

O texto é [Análise de algoritmos](../notes/algorithm-analysis.pt-BR.md), e esta pasta tem as contas:

| Arquivo | O que faz |
|---|---|
| `recurrences.py` | as comparações dos três algoritmos, pela recorrência e pela fórmula que a resolve |
| `master.py` | o caso do teorema mestre para $T(n) = aT(n/b) + n^k \lg^p n$, a árvore de recursão dela, e a resposta onde o teorema não diz nada |
| `amortized.py` | um vetor dinâmico que conta as escritas, e os três métodos |
| `measurements.py`, `predictions.py` | o arquivo CSV da bancada, e as dezesseis séries que têm uma contagem prevista |
| `growth.py` | o crescimento que melhor se ajusta a uma série |
| `figures.py`, `plots.py` | os números dos gráficos Mermaid do texto, e os gráficos SVG |
| `cli.py`, `reports.py`, `formatting.py`, `demo.py` | o terminal |

## Como rodar

### Em container

Na raiz do repositório (o [guia de execução](../../docs/running.pt-BR.md) explica a preparação da primeira vez):

```sh
./run algorithms-and-data-structures/algorithm-analysis test                       # o ruff e os 63 testes
./run algorithms-and-data-structures/algorithm-analysis demo                       # sete cenas, cada uma conferida
./run algorithms-and-data-structures/algorithm-analysis run                        # compara, ajusta e desenha, com o arquivo CSV gravado
./run algorithms-and-data-structures/algorithm-analysis run compare                # as comparações previstas ao lado das medidas
./run algorithms-and-data-structures/algorithm-analysis run fit --metric time      # o crescimento que melhor se ajusta a cada tempo
./run algorithms-and-data-structures/algorithm-analysis run plot                   # cinco gráficos SVG em build/plots
./run algorithms-and-data-structures/algorithm-analysis run figures                # os números dos gráficos do texto
./run algorithms-and-data-structures/algorithm-analysis run master 2 2 1 1         # resolve T(n) = 2 T(n/2) + n lg n
./run algorithms-and-data-structures/algorithm-analysis run array 100 --step 16    # acrescenta a um vetor que cresce 16 lugares por vez
./run algorithms-and-data-structures/algorithm-analysis shell                      # um shell na imagem python
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. `--no-color` (antes do comando) ou a variável
`NO_COLOR` desliga as cores, e `--help` depois de um comando lista as opções dele.

`compare`, `fit`, `plot` e `figures` leem o [measurements.csv](../data-structures/sorting-bench/measurements.csv)
gravado. Para usar uma execução nova da bancada, dê o arquivo dela, com o caminho visto desta pasta:

```sh
./run algorithms-and-data-structures/data-structures run
./run algorithms-and-data-structures/algorithm-analysis run plot --csv ../data-structures/build/sorting-bench/measurements.csv
```

### Nativo

| Sistema | Requisitos | Comandos, nesta pasta |
|---|---|---|
| Linux | Python 3.12 ou mais novo; `pip install matplotlib` para os gráficos; ruff para conferir o formato e o lint | `python3 -m algorithm_analysis compare`, `python3 -m algorithm_analysis demo`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | os mesmos | os mesmos |
| Windows | os mesmos, no PowerShell | `python -m algorithm_analysis compare`, `python -m algorithm_analysis demo`, `python -m unittest discover -s tests -v` |

Tudo foi rodado no container (Python 3.14.10, matplotlib 3.11.2, ruff 0.17.6). No Windows, com Python 3.12, só foram
rodados os comandos que não desenham. Os comandos nativos não foram experimentados no Linux nem no macOS.

### Exemplo

```text
$ ./run algorithms-and-data-structures/algorithm-analysis run compare
sort and input             comparisons                      kind         items     measured    predicted   worst
insertion sorted           n - 1                            exact    1,048,576    1,048,575    1,048,575   0.00%  ok
insertion reversed         n(n - 1)/2                       exact       16,384  134,209,536  134,209,536   0.00%  ok
insertion random           n(n - 1)/4 + n - H_n             average     16,384   66,831,193   67,121,142   3.13%  ok
selection random           n(n - 1)/2                       exact       16,384  134,209,536  134,209,536   0.00%  ok
list-insertion sorted      n(n - 1)/2                       exact       16,384  134,209,536  134,209,536   0.00%  ok
list-insertion reversed    n(n - 1)                         exact       16,384  268,419,072  268,419,072   0.00%  ok
list-insertion random      3n(n - 1)/4                      average     16,384  201,024,352  201,314,304   1.05%  ok
binary-insertion sorted    sum of floor(lg(i + 1))          exact    1,048,576   18,874,390   18,874,390   0.00%  ok
binary-insertion reversed  n ceil(lg n) - 2^ceil(lg n) + 1  exact       16,384      212,993      212,993   0.00%  ok
binary-insertion random    by the recurrence                average     16,384      206,641      206,671   0.41%  ok
merge sorted               (n/2) lg n                       exact    1,048,576   10,485,760   10,485,760   0.00%  ok
merge reversed             (n/2) lg n                       exact    1,048,576   10,485,760   10,485,760   0.00%  ok
merge random               by the recurrence                average  1,048,576   19,645,476   19,645,598   0.74%  ok
quick sorted               n(n - 1)/2                       exact       16,384  134,209,536  134,209,536   0.00%  ok
quick reversed             n(n - 1)/2                       exact       16,384  134,209,536  134,209,536   0.00%  ok
quick random               2(n + 1)H_n - 4n                 average  1,048,576   26,918,405   26,088,935  -8.24%  ok

Measured and predicted are at the largest size, and "worst" is the largest difference at any size.
The quick sort on random items is from -1.61 to +1.38 standard deviations of its average.
```

Uma previsão exata (`exact`) é para aquela entrada mesma, e uma comparação de diferença em qualquer tamanho é um
`FAILED` e o código de saída 1. Uma média (`average`) é para todas as ordens dos itens, e a bancada tem uma delas para
cada tamanho: ela passa a até quatro desvios padrão da média, ou a até 5% onde não há uma fórmula para o desvio.

### Os gráficos

O `run plot` os escreve em `build/plots/`, com as medidas como marcas e as previsões como linhas:

| Gráfico | O que mostra |
|---|---|
| `sorts` | as comparações por item do merge sort, com os três casos dele, e do quick sort, com dois desvios padrão em volta da média |
| `quick-sort` | o pior caso do quick sort e a média dele, em eixos log-log |
| `binary-search` | as comparações de uma busca, entre o melhor e o pior caso |
| `time-fit` | o tempo de três ordenações dividido pelo crescimento que melhor se ajusta a ele, que é plano onde o ajuste é bom |
| `dynamic-array` | o custo e o potencial de 66 acréscimos, e as escritas por acréscimo quando o vetor dobra e quando cresce 64 lugares por vez |

## Conceitos

- **Crescimento.** $f(n) = O(g(n))$ diz que $f$ fica abaixo de um múltiplo de $g$ a partir de algum tamanho, $\Omega$
  que fica acima de um, e $\Theta$ que faz as duas coisas.
- **Recorrências.** O custo de um programa que chama a si mesmo, escrito com ele mesmo. O merge sort leva
  $M(n) = M(\lfloor n/2 \rfloor) + M(\lceil n/2 \rceil) + n - 1$ comparações no pior caso, que é $n \lg n - n + 1$
  para uma potência de dois. O `recurrences.py` calcula cada recorrência como ela está escrita, e também a solução
  dela.
- **O teorema mestre.** Para $T(n) = aT(n/b) + f(n)$, ele compara $f(n)$ com as $n^{\log_b a}$ folhas da árvore de
  recursão. Não diz nada quando as duas diferem por menos do que uma potência de $n$, e o `master.py` então soma a
  árvore.
- **Análise amortizada.** O custo de uma sequência inteira, dividido pelas operações dela. Um vetor dinâmico que dobra
  escreve menos de 3 itens por acréscimo, embora um acréscimo possa copiar o vetor todo. O potencial
  $2 \cdot \text{tamanho} - \text{capacidade}$ sobe 2 em cada acréscimo barato, e cai o que um caro custa.
- **Ajustar um crescimento.** Para cada candidata $g$, $\ln c = \frac{1}{m}\sum \ln \frac{y_i}{g(n_i)}$ dá o $c g(n)$
  mais próximo em logaritmos, e a melhor candidata é a de menor distância até os pontos.

A explicação completa está em [Análise de algoritmos](../notes/algorithm-analysis.pt-BR.md).

## Testes

O `tests/run-tests.sh` roda o ruff e depois os 63 testes com o unittest. Eles comparam contagens e números gravados, e
nunca medem um tempo.

- `test_recurrences.py` ordena todas as ordens de até 7 itens e busca todos os lugares entre até 200, e acha o mínimo,
  o máximo e a média das recorrências; depois compara cada recorrência com a fórmula dela.
- `test_master.py` calcula doze recorrências até $2^{80}$ ou $3^{80}$ e confere que elas se assentam no crescimento
  que o `master` dá.
- `test_amortized.py` compara o vetor com uma lista do Python, e os três métodos com as escritas que o vetor fez,
  também com itens tirados em ordens aleatórias.
- `test_bench.py` confere as dezesseis previsões e o crescimento das 36 séries da bancada, e que o ajuste acha cada
  candidata em pontos com 5% de ruído.
- `test_note.py` calcula cada fórmula, tabela, árvore e gráfico do texto de conceito, e confere que as duas línguas
  têm as mesmas fórmulas.
- `test_cli.py` roda cada comando, o demo e as mensagens para o que não pode ser calculado.

```sh
./run algorithms-and-data-structures/algorithm-analysis test
```

Quando um teste do texto falha, o texto ou as medidas mudaram. O `run figures` imprime os números que os gráficos
devem ter.

## Limitações

- As medidas são as da bancada: uma entrada aleatória para cada tamanho, de uma semente. As ordenações quadráticas
  param em 16.384 itens, e os tamanhos são potências de dois.
- O heap sort, a ordenação por seleção da lista e as entradas com muitos repetidos não têm aqui uma contagem prevista,
  só um crescimento ajustado.
- O ajuste tem nove candidatas e uma constante. Um custo com um termo menor, como $1{,}386 n \lg n - 2{,}846 n$, se
  ajusta a $n \lg n$ com uma constante que muda com os tamanhos. O tempo das duas ordenações da lista em itens
  aleatórios se ajusta a $n^2 \lg n$, que não é o que elas fazem.
- O `master` aceita só $f(n) = n^k \lg^p n$, e decide que $k$ é igual a $\log_b a$ quando eles diferem por menos de
  $10^{-9}$.
- O vetor dinâmico conta escritas, e não o tempo de uma alocação nem a memória que fica vazia.

## Além do enunciado

- O ajuste das medidas aos crescimentos candidatos: `run fit`, e `run fit --metric time` para os tempos.
- O desvio padrão do quick sort, que diz o quanto uma entrada pode se afastar da média: a faixa do gráfico `sorts`.
- Um programa que resolve uma recorrência e mostra a árvore dela, também onde o teorema mestre não se aplica:
  `run master 2 2 1 1`.
- Um vetor que devolve lugares, e a regra que o faz copiar tudo a cada passo: a cena 6 do `demo`.

## Referências

- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. Elsevier, 2012. Veja as [referências de algoritmos e estruturas de dados](../../docs/references/algorithms-and-data-structures.md).
- DASGUPTA, S.; PAPADIMITRIOU, C.; VAZIRANI, U. Algoritmos. 1. ed. McGraw-Hill Brasil, 2009. Veja as [referências de algoritmos e estruturas de dados](../../docs/references/algorithms-and-data-structures.md).
- GREENE, D. H.; KNUTH, D. E. Mathematics for the analysis of algorithms. 3. ed. Birkhäuser, 2007. Veja as [referências de algoritmos e estruturas de dados](../../docs/references/algorithms-and-data-structures.md).
- Os artigos sobre a notação, o teorema mestre, o quick sort e a análise amortizada estão no
  [texto de conceito](../notes/algorithm-analysis.pt-BR.md#referências).
