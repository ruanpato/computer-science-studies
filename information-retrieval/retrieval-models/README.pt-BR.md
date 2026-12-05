[English](README.md) · **Português**

# Modelos de recuperação e métricas de eficácia

Três maneiras de responder a uma consulta sobre o mesmo índice, e como saber qual é melhor: expressões booleanas,
TF-IDF com similaridade do cosseno e BM25, medidos com precisão, revocação, MAP e nDCG na JurisTCU, uma coleção pública
de teste em português com 150 consultas e 2.250 documentos julgados. Um prompt de busca mostra os resultados com as
ocorrências marcadas e explica qualquer pontuação.

| | |
|---|---|
| Área | [Recuperação de informação](../README.pt-BR.md) |
| Linguagem e ferramentas | Python 3.12 ou mais novo, só a biblioteca padrão, sobre o [índice invertido](../inverted-index/README.pt-BR.md) desta área; NumPy e scikit-learn como referências nos testes; ruff; unittest |
| Roda em | `python` |

É escrito em Python porque o índice sobre o qual ele roda é um pacote Python.

## O que é pedido

Modelos de recuperação sobre um índice invertido e medidas de quão bem eles se saem.

- conferir a licença de uma coleção de teste, mantê-la fora do repositório e baixá-la com um script que confere o
  checksum;
- responder a consultas booleanas com AND, OR e NOT a partir das listas de postagens;
- ordenar com pesos TF-IDF e similaridade do cosseno;
- ordenar com BM25, com os seus parâmetros $k_1$ e $b$;
- calcular precisão, revocação, precisão em $k$, MAP e nDCG;
- rodar os três modelos nas consultas e nos julgamentos da coleção e relatar uma tabela;
- explicar cada modelo e cada métrica com a sua fórmula;
- conferir as métricas em ordens calculadas à mão e as pontuações em uma coleção minúscula com valores conhecidos, e
  manter a execução inteira reprodutível.

## Como rodar

### Os dados

Cinco arquivos são baixados uma vez, a partir da raiz do repositório, com o script que confere o SHA-256. Três são os do
índice invertido:

```sh
uv run tools/fetch_dataset.py juristcu-documents juristcu-queries juristcu-judgements rslp-portuguese portuguese-stopwords
```

| Nome | O que é | Bytes | Licença |
|---|---|---:|---|
| `juristcu-queries` | `query.csv` da JurisTCU: 50 consultas do registro de buscas do Tribunal de Contas da União, 50 expressões e 50 perguntas escritas com um modelo de linguagem | 12.573 | CC BY 4.0 |
| `juristcu-judgements` | `qrel.csv`: 15 documentos por consulta com um grau de relevância, de 0 a 3 | 74.290 | CC BY 4.0 |

Eles ficam em `data/`, que o Git ignora, e o programa confere o SHA-256 de novo antes de ler. Em
[datasets](../../docs/datasets.md) estão as fontes e os termos de uso. Os documentos são decisões públicas que citam
pessoas reais, e por isso este repositório mostra só números sobre eles.

Sem os arquivos, `--sample` usa a [gazeta de Brejo](../inverted-index/samples/brejo-gazette.csv), com
[oito consultas inventadas](samples/queries.csv) e [os julgamentos delas](samples/judgements.csv). Os testes e a
demonstração não precisam de mais nada.

### Em um contêiner

A partir da raiz do repositório (veja o [guia de execução](../../docs/running.md) para a primeira vez):

```sh
./run information-retrieval/retrieval-models test                # ruff e todos os testes
./run information-retrieval/retrieval-models demo                # sete cenas, sem entrada
./run information-retrieval/retrieval-models run index           # uma vez: os dois índices, em data/
./run information-retrieval/retrieval-models run search          # o prompt de busca
./run information-retrieval/retrieval-models run search "fiscalizacao de contratos" --show 3
./run information-retrieval/retrieval-models run search --model boolean 'licitação AND NOT (obra OR "registro de preços")'
./run information-retrieval/retrieval-models run compare         # os três modelos nas 150 consultas
./run information-retrieval/retrieval-models run curves          # precisão e revocação, com um gráfico
./run information-retrieval/retrieval-models run sweep           # BM25 com outros k1 e b, com um gráfico
./run information-retrieval/retrieval-models run analysis        # BM25 sem alguns passos da análise
./run information-retrieval/retrieval-models shell               # um shell na mesma imagem
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos. `--sample` usa a gazeta, `--field both`, o índice com os
excertos, `--relevant 2` ou `3`, um grau maior para o que conta como relevante, e `--no-color` antes do nome do comando
(ou a variável `NO_COLOR`) desliga as cores. `python -m retrieval --help` lista tudo.

### Nativamente

O trabalho importa o `ptindex`, e por isso a pasta do [índice invertido](../inverted-index/README.pt-BR.md) tem que estar
em `PYTHONPATH`; o `work.toml` faz isso no contêiner.

| Sistema | Requisitos | Comandos, a partir desta pasta |
|---|---|---|
| Linux | Python 3.12 ou mais novo; `pip install numpy scikit-learn` para as comparações dos testes; ruff para as verificações de formato e lint | `export PYTHONPATH=../inverted-index`, depois `python3 -m retrieval index`, `python3 -m retrieval search`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | os mesmos | os mesmos |
| Windows | os mesmos, no PowerShell, ou `uv` | `$env:PYTHONPATH = "..\inverted-index"`, depois `uv run --no-project python -m retrieval search` e o mesmo com `-m unittest discover -s tests -v` |

Todos os comandos deste README rodaram no contêiner (Python 3.14.10, NumPy 2.5.5 e scikit-learn 1.9.1, ruff 0.17.6). No
Windows, os testes também rodaram nativamente com `uv` e Python 3.12, sem o NumPy e o scikit-learn, e por isso as duas
comparações com eles foram puladas. Linux e macOS não foram testados nativamente.

### Exemplo

O prompt na gazeta (`run search --sample`):

```text
14 documents. :help lists the commands.
> fiscal contrato
6 documents, bm25, 0 ms
  1. B-10  3.682
     [Contrato]: O [fiscal] do [contrato] mediu 82 decibéis de aplausos e 3 de tosse. O pagamento aos cantores far-se-á em até 30 dias, em dó maior
  2. B-12  2.563
     Relatório: O [contrato] de manutenção do elevador venceu em 2004, e o elevador, em 2005. A comissão sobe de escada e [fiscaliza] os degraus
> :why 1
  fiscal           in      5 documents, idf  1.00,   2 times here:   1.386
  contrat          in      3 documents, idf  1.46,   3 times here:   2.296
  sum                                                          3.682
> :model boolean
model: boolean
> capivara AND NOT (lago OU avenida)
1 document, in the order of the collection, 0 ms
  1. B-09
     Voto: A [capivara] nomeada não tomou posse: tomou banho. O contrato foi anulado, mas a comissão elogiou a sua calma diante da imprensa
```

Os resultados depois do segundo não aparecem aqui.

## Os modelos

Com $N$ documentos, $`\mathrm{df}_t`$ deles com o termo $`t`$, $`\mathrm{tf}_{t,d}`$ ocorrências dele no documento $d$ e $|d|$
tokens indexados em $d$:

- **Booleano**: um documento satisfaz a expressão ou não. NOT liga mais forte que AND, e AND, mais forte que OR; duas
  palavras lado a lado têm um AND entre elas. Os operadores são escritos em maiúsculas, em inglês ou em português (E, OU,
  NÃO). Cada um é uma passada por duas listas ordenadas.
- **TF-IDF e cosseno**: o peso de um termo é $w = (1 + \ln \mathrm{tf}_{t,d}) \cdot \ln(N / \mathrm{df}_t)$, no documento
  e na consulta, e a pontuação é

```math
\mathrm{score}(q, d) = \frac{\sum_t w_{t,q} \, w_{t,d}}{\lVert w_q \rVert \, \lVert w_d \rVert}
```

- **BM25**, com $k_1 = 1{,}2$ e $b = 0{,}75$, a não ser que a varredura diga outra coisa:

```math
\mathrm{score}(q, d) = \sum_{t \in q} \ln\left(1 + \frac{N - \mathrm{df}_t + 0.5}{\mathrm{df}_t + 0.5}\right)
\cdot \frac{\mathrm{tf}_{t,d} \, (k_1 + 1)}{\mathrm{tf}_{t,d} + k_1 \left(1 - b + b \, |d| / \overline{|d|}\right)}
```

Pontuações iguais mantêm a ordem da coleção, e assim uma consulta sempre dá a mesma lista.

## As métricas

Com $R$ documentos relevantes, $\mathrm{rel}_i$ igual a 1 quando o documento no lugar $i$ é relevante, $P@i$ a precisão
dos primeiros $i$ lugares e $g_i$ o grau de relevância no lugar $i$:

| Métrica | Fórmula | O que diz |
|---|---|---|
| Precisão | relevantes devolvidos / devolvidos | quanto da resposta é bom |
| Revocação | relevantes devolvidos / $R$ | quanto do que é bom foi encontrado |
| P@k | $\frac{1}{k} \sum_{i \le k} \mathrm{rel}_i$ | quanto da primeira página é bom |
| MRR@10 | média de 1 / o lugar do primeiro relevante | a que distância está o primeiro documento bom |
| AP, e MAP como a média dela | $\frac{1}{R} \sum_i \mathrm{rel}_i \cdot P@i$ | a que altura estão todos os relevantes |
| nDCG@k | $\mathrm{DCG} / \mathrm{DCG\ ideal}$, com $\mathrm{DCG} = \sum_{i \le k} g_i / \log_2(i + 1)$ | o mesmo, com graus de relevância |
| bpref | veja o [texto de conceitos](../notes/ranking-and-measuring.pt-BR.md) | só a ordem dos documentos julgados |
| judged@10 | documentos julgados entre os dez primeiros / 10 | quanto os outros números sabem |

Um documento conta como relevante com grau 1 ou maior, que é a definição do artigo da coleção. Um documento que ninguém
julgou conta como irrelevante, menos no bpref.

## Resultados

Todos os números são médias entre as consultas, calculadas no contêiner por `run compare`, `run sweep`, `run curves` e
`run analysis`. São os mesmos em toda execução.

### Os três modelos

Nos enunciados dos 16.045 documentos, 150 consultas:

| Modelo | P@10 | R@10 | MRR@10 | nDCG@10 | MAP | bpref | judged@10 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Booleano, todas as palavras | 0,179 | 0,148 | 0,508 | 0,258 | 0,150 | 0,301 | 0,477 |
| TF-IDF, cosseno | 0,362 | 0,308 | 0,734 | 0,449 | 0,332 | 0,885 | 0,363 |
| BM25 | **0,445** | **0,378** | **0,827** | **0,543** | **0,408** | **0,891** | 0,446 |

nDCG@10 por tipo de consulta:

| Modelo | Registro de buscas, 3,5 palavras em média | Expressões, 6,5 palavras | Perguntas, 16,5 palavras |
|---|---:|---:|---:|
| Booleano, todas as palavras | 0,262 | 0,437 | 0,074 |
| TF-IDF, cosseno | 0,285 | 0,546 | 0,515 |
| BM25 | 0,351 | 0,652 | 0,627 |

- O BM25 é melhor que o TF-IDF em 112 consultas e pior em 22, com diferença média de 0,095 no nDCG@10 e $p = 0{,}0001$, o
  menor valor que as 10.000 rodadas do teste de aleatorização podem dar.
- O modelo booleano não tem ordem, e os documentos dele são lidos na ordem da coleção. Exigindo todas as palavras, ele
  devolve 31 documentos por consulta em média, quase metade deles relevantes, e não tem nada para 39 das 50 perguntas. Nas
  expressões curtas, cujas palavras vêm de um documento, o primeiro documento dele é quase sempre bom.
- Os três também podem ser comparados como conjuntos. Até 1.000 documentos, o BM25 encontra 92% dos relevantes com
  precisão de 0,015; o modelo booleano encontra 30% deles com precisão de 0,483.

### Comparação com o artigo da coleção

O artigo relata o BM25 com $k_1 = 1{,}2$ e $b = 0{,}75$ nos dois campos. Com os mesmos campos, os mesmos parâmetros e a
mesma definição de relevância (`run compare --field both`):

| Consultas | P@10 aqui | P@10 no artigo | R@10 aqui | R@10 no artigo | MRR@10 aqui | MRR@10 no artigo | nDCG@10 aqui | nDCG@10 no artigo |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Registro de buscas | 23,2 | 23,8 | 19,1 | 19,7 | 47,8 | 53,9 | 26,2 | 27,5 |
| Expressões | 37,6 | 37,8 | 31,5 | 31,8 | 82,7 | 86,7 | 50,0 | 51,1 |
| Perguntas | 40,2 | 38,8 | 35,6 | 34,5 | 88,5 | 91,8 | 53,6 | 53,3 |

As colunas são porcentagens. Os números são próximos e não são iguais. O artigo não diz como corta, reduz ou filtra as
palavras, nem como calcula o ganho do nDCG, e por isso não dá para ligar as diferenças a uma causa.

O índice só com os enunciados é muito melhor que o índice com os excertos: nDCG@10 de 0,543 contra 0,433 no BM25, e de
0,449 contra 0,282 no TF-IDF. O enunciado é um resumo escrito para ser encontrado. Com o excerto, um documento fica 16
vezes mais longo, e a maior parte dele trata do resto do caso.

### Os parâmetros do BM25

nDCG@10 nos enunciados (`run sweep`, que também grava `build/bm25-sweep.svg`):

| | $k_1 = 0$ | 0,3 | 0,6 | 0,9 | 1,2 | 1,6 | 2 | 3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| $b = 1$ | 0,523 | 0,548 | 0,538 | 0,517 | 0,503 | 0,482 | 0,464 | 0,431 |
| $b = 0{,}75$ | 0,523 | 0,563 | 0,554 | 0,550 | 0,543 | 0,530 | 0,519 | 0,504 |
| $b = 0{,}5$ | 0,523 | **0,569** | 0,566 | 0,563 | 0,559 | 0,553 | 0,547 | 0,536 |
| $b = 0{,}25$ | 0,523 | 0,566 | 0,564 | 0,560 | 0,555 | 0,548 | 0,543 | 0,531 |
| $b = 0$ | 0,523 | 0,542 | 0,538 | 0,530 | 0,521 | 0,508 | 0,503 | 0,483 |

Um enunciado é curto e diz cada coisa uma vez. Por isso, repetições significam pouco, e um $k_1$ baixo ganha. O melhor par
foi escolhido nas consultas que o medem. Escolher em uma metade das consultas e medir na outra dá 0,558, ainda acima dos
0,543 dos valores usuais. Nos dois campos, o melhor par é $k_1 = 1{,}6$, $b = 0{,}5$, com 0,437, e o mesmo procedimento dá
0,419, abaixo dos 0,433 dos valores usuais: ali, a varredura não ajuda.

### As curvas

`run curves` grava `build/precision-recall.svg`. Precisão interpolada em alguns níveis de revocação:

| Revocação | Booleano | TF-IDF | BM25 |
|---:|---:|---:|---:|
| 0,0 | 0,536 | 0,772 | 0,861 |
| 0,2 | 0,258 | 0,555 | 0,654 |
| 0,4 | 0,155 | 0,390 | 0,506 |
| 0,6 | 0,074 | 0,269 | 0,344 |
| 0,8 | 0,031 | 0,148 | 0,177 |
| 1,0 | 0,009 | 0,030 | 0,037 |

### Os passos da análise

BM25 nos enunciados, com índices que pulam um passo (`run analysis`):

| Análise | Termos | Postagens | P@10 | nDCG@10 | MAP |
|---|---:|---:|---:|---:|---:|
| stopwords, RSLP, acentos restaurados | 6.694 | 410.692 | 0,445 | 0,543 | 0,408 |
| sem restaurar os acentos | 6.694 | 410.692 | 0,441 | 0,538 | 0,403 |
| sem o stemmer | 15.949 | 423.325 | 0,407 | 0,519 | 0,377 |
| sem a lista de stopwords | 6.739 | 583.341 | 0,441 | 0,545 | 0,413 |
| só minúsculas, sem acentos | 16.070 | 604.111 | 0,410 | 0,528 | 0,385 |

O stemmer é o passo que mais ajuda. A lista de stopwords poupa 30% das postagens e não faz diferença nos resultados: o
BM25 já dá quase nada a uma palavra que está em toda parte. Só 3 das 150 consultas recebem algum acento de volta, e por
isso restaurá-los muda pouco na média.

## Conceitos

- **Modelo booleano**: expressões respondidas com passadas por listas ordenadas; um conjunto, sem ordem.
- **Modelo de espaço vetorial**: documentos e consultas como vetores de pesos TF-IDF, comparados pelo ângulo.
- **BM25**: a mesma evidência com um limite para as repetições ($k_1$) e um desconto pelo comprimento ($b$).
- **Coleção de teste**: documentos, consultas e julgamentos de relevância, com os quais os modelos são comparados.
- **Julgamentos incompletos**: a maioria dos documentos nunca foi julgada, e os números dependem de quais foram.

A explicação completa está em
[Modelos de recuperação e como medi-los](../notes/ranking-and-measuring.pt-BR.md), com exemplos resolvidos que um teste
confere.

## Testes

`run test` roda o ruff e os testes de `tests/` com unittest:

- `test_boolean.py`: como as expressões são lidas, os seus erros, e 2.000 expressões aleatórias comparadas com os
  conjuntos do Python;
- `test_models.py`: as pontuações do TF-IDF e do BM25 calculadas à mão em quatro documentos e, em 40 coleções aleatórias,
  comparadas com as mesmas fórmulas sobre a matriz inteira no NumPy;
- `test_metrics.py`: uma ordem calculada à mão para todas as métricas, limites, o teste de aleatorização em um caso que
  dá para contar, e o nDCG e a precisão média comparados com o scikit-learn em 300 ordens aleatórias;
- `test_experiment.py`: médias, grupos, a varredura e a escolha em outra metade e, quando os dados foram baixados, a tabela
  dos três modelos acima, com três casas;
- `test_search.py`: o prompt, os trechos, os comandos, os gráficos e a demonstração inteira;
- `test_note.py`: os exemplos resolvidos do texto de conceitos, nas duas línguas, e os números dele sobre a JurisTCU quando
  o índice foi construído.

Sem os arquivos baixados, os dois testes que os leem são pulados e o resto passa.

```sh
./run information-retrieval/retrieval-models test
```

Uma falha mostra a saída da verificação que falhou; `build/unit.txt` guarda a última execução dos testes.

## Limitações

- Cada consulta tem 15 documentos julgados de 16.045. Nos dez primeiros resultados do BM25, 4,5 foram julgados em média. Os
  valores absolutos são baixos por isso, e só dizem como um modelo se compara com outros nesta coleção.
- Os documentos julgados foram escolhidos com a ajuda de um BM25 e de um reordenador neural. A coleção favorece sistemas
  que concordam com eles, e o BM25 é um deles.
- Os graus de relevância foram dados por um modelo de linguagem e revisados por uma pessoa, e 100 das 150 consultas também
  foram escritas com um modelo de linguagem. Os resultados das 50 consultas reais são os que mais se parecem com o uso das
  pessoas.
- O modelo booleano é medido com uma expressão fixa, um AND de todas as palavras. Uma pessoa escreveria uma melhor.
- Uma consulta é um saco de palavras: o BM25 e o TF-IDF ignoram a ordem e a distância das palavras, e frases só existem no
  modelo booleano.
- Palavras de mesmo significado e radicais diferentes não se encontram. A [busca
  densa](../../self-study/nlp/dense-retrieval/README.pt-BR.md) soma vetores ao BM25 deste trabalho, nas mesmas consultas.
- Os modelos leem as palavras e mais nada. O trabalho sobre [cadeias de
  Markov](../../self-study/bayesian-and-stochastic/markov-chains/README.pt-BR.md) soma um sinal dos links, o PageRank, ao
  BM25 deste.
- A varredura de $k_1$ e $b$ é em documentos de muitas palavras. A [busca em manchetes de
  notícias](../headline-search/README.pt-BR.md) roda os mesmos modelos em documentos de uma linha, onde quase nenhuma
  palavra se repete.
- O teste de aleatorização toma as 150 consultas como uma amostra de todas as consultas, o que as sintéticas não são.
- Os gráficos são desenhados para no máximo três sistemas.

## Além do que foi pedido

- Um prompt de busca com três modelos, ocorrências marcadas e as partes de cada pontuação: `run search`, depois `:help`.
- A varredura do BM25 com um gráfico, e os parâmetros escolhidos em uma metade das consultas e medidos na outra:
  `run sweep`.
- Curvas de precisão e revocação dos três modelos, com um gráfico: `run curves`.
- O efeito de cada passo da análise do texto nos resultados: `run analysis`.
- MRR, bpref e a fração de documentos julgados, para uma coleção com poucos julgamentos: `run compare`.
- Um teste de aleatorização das diferenças: `run compare`.
- Os números do BM25 ao lado dos do artigo da coleção.

## Referências

- MANNING, Christopher D.; RAGHAVAN, Prabhakar; SCHÜTZE, Hinrich. Introduction to Information Retrieval. New York:
  Cambridge University Press, 2008.
- BAEZA-YATES, Ricardo; RIBEIRO-NETO, Berthier. Modern Information Retrieval: the concepts and technology behind search.
  2. ed. New York: Addison Wesley, 2011.
- SPARCK JONES, K.; WALKER, S.; ROBERTSON, S. E. A probabilistic model of information retrieval: development and
  comparative experiments. Partes 1 e 2. Information Processing & Management, 36(6), 779–808 e 809–840, 2000.
- JÄRVELIN, Kalervo; KEKÄLÄINEN, Jaana. Cumulated gain-based evaluation of IR techniques. ACM Transactions on Information
  Systems, 20(4), 422–446, 2002.
- BUCKLEY, Chris; VOORHEES, Ellen M. Retrieval evaluation with incomplete information. In: SIGIR '04, 25–32. ACM, 2004.
- SMUCKER, Mark D.; ALLAN, James; CARTERETTE, Ben. A comparison of statistical significance tests for information
  retrieval evaluation. In: CIKM '07, 623–632. ACM, 2007.
- FERNANDES, Leandro Carísio et al. JurisTCU: a Brazilian Portuguese information retrieval dataset with query relevance
  judgments. Language Resources and Evaluation, 60(1), 2026.

O ISBN, os DOIs e o que foi conferido estão nas
[referências da área](../../docs/references/information-retrieval.md).
