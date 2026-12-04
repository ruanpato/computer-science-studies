[English](README.md) · **Português**

# Vetores de palavras do zero

O word2vec escrito com NumPy: skip-gram e CBOW com amostragem negativa aprendem um vetor para cada palavra de um texto em
português, a partir só das palavras em volta dela. Um prompt responde com as vizinhas de uma palavra e com analogias, cada
medida vem ao lado de uma linha de base, e tudo é comparado com o gensim. Treinados em 19 milhões
de palavras da Wikipédia, os vetores acertam 42,0% de 1.414 analogias, onde a linha de base acerta 4,9%.

| | |
|---|---|
| Área | [Estudo por conta própria](../../README.pt-BR.md), processamento de linguagem natural |
| Linguagem e ferramentas | Python 3.12 ou mais novo com NumPy; matplotlib para os gráficos; o tokenizador dos [modelos de n-gramas](../ngram-models/README.pt-BR.md) e as componentes principais de [grupos e misturas](../../machine-learning/clustering-and-mixtures/README.pt-BR.md); scikit-learn nos testes; medidas do gensim, guardadas; ruff; unittest |
| Roda em | `python` |

Está escrito em Python porque o tokenizador e as componentes principais que ele reaproveita são pacotes em Python.

## O que pede

Um estudo de como palavras viram vetores, com o modelo do word2vec escrito à mão.

- tomar um corpus público, com a licença registrada, e baixá-lo com um script que confere a soma de verificação;
- montar o vocabulário, a subamostragem das palavras frequentes e a tabela de onde saem as palavras negativas;
- escrever o skip-gram com amostragem negativa e descida estocástica do gradiente em NumPy;
- conferir os gradientes com diferenças finitas num vocabulário minúsculo;
- achar as vizinhas de uma palavra pelo cosseno e resolver analogias;
- projetar palavras escolhidas em duas componentes principais e desenhá-las;
- mostrar que palavras plantadas em grupos terminam próximas, e comparar com uma biblioteca de referência no mesmo texto.

## Como rodar

### O texto

O texto é a primeira parte dos artigos da [Wikipédia em português](https://pt.wikipedia.org/) no dump do banco de dados de 20
de abril de 2022, guardado pelo [Internet Archive](https://archive.org/details/ptwiki-20220420) sob a licença CC BY-SA 3.0: um
arquivo de 166 MB com as páginas mais antigas, que são as de países, cidades, ciências e artes. Ele não está no repositório:
baixe uma vez, a partir da raiz, com o script que confere o SHA-256 (veja [datasets](../../../docs/datasets.md)):

```sh
uv run tools/fetch_dataset.py ptwiki-articles-1
```

Com o Python 3.11 ou mais novo, `python3 tools/fetch_dataset.py` funciona do mesmo jeito. O primeiro treino tira a marcação
(predefinições, tabelas, referências, listas e as seções finais) e guarda as primeiras 20 milhões de palavras em `build/`, como
frases em minúsculas, sem números nem pontuação.

Dois outros textos podem tomar o lugar dele com `--corpus`. O `village` é inventado pelo [village.py](wordvec/village.py) e não
precisa de arquivo: é a fofoca da Vila Marreca, com quatro grupos de palavras e oito animais com os seus filhotes plantados nela.
A demo e os testes o usam. O `bosque` é o treebank dos modelos de n-gramas, com 107 mil palavras: ele mostra o que um texto
pequeno dá.

### Num contêiner

A partir da raiz do repositório (veja o [guia de execução](../../../docs/running.pt-BR.md) para a preparação da primeira vez):

```sh
./run self-study/nlp/word-embeddings test                               # o ruff e os 57 testes
./run self-study/nlp/word-embeddings demo                               # sete cenas, cada uma conferida, sem o dataset
./run self-study/nlp/word-embeddings run train                          # skip-gram na Wikipédia, cerca de 10 minutos
./run self-study/nlp/word-embeddings run                                # um prompt de vizinhas e analogias
./run self-study/nlp/word-embeddings run neighbours física              # as palavras mais próximas
./run self-study/nlp/word-embeddings run analogy frança paris itália    # a frança está para paris como a itália para...
./run self-study/nlp/word-embeddings run evaluate                       # analogias e grupos, ao lado de linhas de base
./run self-study/nlp/word-embeddings run plot                           # o mapa e as curvas, em build/plots/
./run self-study/nlp/word-embeddings run train --model cbow             # o outro modelo
./run self-study/nlp/word-embeddings run gensim                         # os dois modelos ao lado do gensim
./run self-study/nlp/word-embeddings run gradients                      # diferenças finitas
./run self-study/nlp/word-embeddings shell                              # um shell na imagem python
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. Todo comando aceita `--corpus village` (nada a baixar, e os
vetores são aprendidos na hora), `--model cbow` e `--vectors ARQUIVO`, para qualquer arquivo no formato abaixo. O `train` aceita
os ajustes: `--words`, `--min-count`, `--size`, `--window`, `--negatives`, `--epochs`, `--subsample`, `--rate` e `--seed`.
`--no-color` (antes do comando) ou a variável `NO_COLOR` desliga as cores, e `python -m wordvec --help` lista os comandos.

### Nativamente

| Sistema | Requisitos | Comandos, a partir desta pasta |
|---|---|---|
| Linux | Python 3.12 ou mais novo e `pip install numpy`; `pip install matplotlib` para os gráficos; `pip install scikit-learn` para os testes; ruff para as checagens de formato e de lint; o repositório inteiro, porque o tokenizador e o PCA estão em outras pastas | `python3 -m wordvec`, `python3 -m wordvec demo`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | os mesmos | os mesmos |
| Windows | os mesmos, no PowerShell, ou o `uv` | `uv run --no-project --with numpy python -m wordvec demo` e `uv run --no-project --with numpy --with matplotlib --with scikit-learn python -m unittest discover -s tests -v` |

Os testes e todos os comandos deste README rodaram no contêiner (Python 3.14.10, NumPy 2.5.5, ruff 0.17.6). Nada rodou
nativamente: a máquina Windows deste trabalho só tem Python pelo `uv`, sem o NumPy.

### Exemplo

O prompt e os comandos imprimem as respostas como saem, certas ou erradas. Destas três, a segunda está errada:

```text
$ ./run self-study/nlp/word-embeddings run analogy japão tóquio china --top 4
japão is to tóquio as china is to:
  1  pequim   0.768  ███████████████
  2  seul     0.743  ███████████████
  3  xangai   0.734  ███████████████
  4  osaka    0.710  ██████████████

$ ./run self-study/nlp/word-embeddings run analogy frança paris itália --top 4
frança is to paris as itália is to:
  1  munique    0.754  ███████████████
  2  milão      0.747  ███████████████
  3  viena      0.729  ███████████████
  4  florença   0.718  ██████████████

$ ./run self-study/nlp/word-embeddings run analogy rio rios montanha --top 4
rio is to rios as montanha is to:
  1  montanhas    0.704  ██████████████
  2  montanhosa   0.665  █████████████
  3  colinas      0.654  █████████████
  4  morros       0.649  █████████████
```

## Resultados

### Na Wikipédia

19.039.476 palavras de texto depois de tirar as raras, um vocabulário de 34.358 palavras, vetores de 100 números, janela de 5, 5
palavras negativas, limiar $10^{-4}$, três passadas e taxa de aprendizado a partir de 0,025: 135,7 milhões de exemplos em 607
segundos num núcleo de uma máquina que também rodava outras coisas. As perguntas estão em [analogies.txt](samples/analogies.txt) e
os grupos em [word-groups.txt](samples/word-groups.txt), os dois escritos para este trabalho antes de medir qualquer coisa com
eles neste texto. *Solved* quer dizer que a resposta é a primeira de 34.355 candidatas, e a *baseline* (linha de base) responde
com a palavra mais próxima da terceira, qualquer que seja a relação:

```text
$ ./run self-study/nlp/word-embeddings run evaluate
wikipedia-skipgram.txt: 34,358 words

relation                                    questions   solved  in the top 5  baseline
country and capital                        462 of 462    47.4%         66.9%      0.0%
Brazilian state and capital                  90 of 90    38.9%         61.1%      0.0%
singular and plural                        380 of 380    38.2%         56.1%      5.0%
infinitive and third person of the past    240 of 240    41.7%         56.7%      0.0%
adjective and its opposite                 110 of 110    40.0%         58.2%     45.5%
verb and noun of the action                132 of 132    38.6%         53.0%      0.0%
all                                    1,414 of 1,414    42.0%         59.9%      4.9%

56 words of 7 groups (months, colours, animals, instruments, sciences, countries, parts of the body)
  mean cosine in a group      0.70
  mean cosine across groups   0.24
  nearest word in the same group: 98.2%, by chance 12.7%
```

Os opostos são o aviso da tabela. A linha de base resolve mais deles do que os vetores. Em cinco dos onze pares (*superior* e
*inferior*, *rápido* e *lento*, *maior* e *menor*...) o oposto já é a palavra mais próxima, e somar a diferença de outro par às
vezes atrapalha; nos outros seis, a analogia resolve 3 perguntas de 60. Nas outras cinco relações, quase tudo o que é resolvido
vem da relação.

O tamanho do texto importa mais do que tudo. O skip-gram em menos texto:

| Texto | Palavras | Vocabulário | Analogias resolvidas | Linha de base |
|---|---:|---:|---:|---:|
| `--corpus bosque` (10 passadas, palavras vistas 5 vezes, limiar $10^{-3}$) | 107.243 | 3.416 | 1,3% de 314 | 0,0% |
| `--words 5000000` | 4.548.408 | 14.006 | 15,5% de 1.254 | 1,6% |
| o padrão, `--words 20000000` | 19.039.476 | 34.358 | 42,0% de 1.414 | 4,9% |

Com o Bosque, as palavras mais próximas de *cidade* são *zona*, *sexta-feira* e *volta*; com a Wikipédia, são nomes de cidades.

O `run plot` grava o mapa dos grupos ao lado das setas de cada país para a sua capital, e as curvas do treino. No mapa, as duas
primeiras componentes guardam 36% da variância: meses, países, ciências e instrumentos ficam separados, enquanto cores, animais e
partes do corpo se misturam. As setas dos países são quase paralelas. A perda tem três quedas, uma por passada: são os artigos sobre
municípios, que repetem as mesmas poucas frases e são fáceis de prever.

### Ao lado do gensim

O gensim treinou nas mesmas frases com os mesmos ajustes. Ele não está na imagem e não tem pacote para o Python 3.14 dela, então
[reference/run_gensim.py](reference/run_gensim.py) rodou fora dos testes, na imagem do Python 3.13, e as medidas dele estão
guardadas em [reference/gensim.json](reference/gensim.json). As primeiras linhas do script têm o comando que o repete, que precisa
da rede.

```text
$ ./run self-study/nlp/word-embeddings run gensim
gensim 4.4.0 and this work on the corpus 'wikipedia'

vectors                  seconds  analogies   top 5  baseline  same group  neighbours
gensim, skipgram              40      38.2%   60.0%      5.0%       98.2%
this work, skipgram          607      42.0%   59.9%      4.9%       98.2%   7.5 of 10
gensim, cbow                  14      28.4%   47.9%      3.5%       96.4%
this work, cbow              240      34.2%   54.0%      6.2%       98.2%   5.2 of 10

same group: the words whose nearest word, among those of the groups, is of their group
neighbours: how many of the ten nearest words are also those of gensim, on average
```

Cada linha é uma execução. O gensim em quatro threads não se repete igual: outra execução com os mesmos ajustes resolveu 38,5% com
o skip-gram e 26,2% com o CBOW. No skip-gram os dois ficam próximos: a mesma fração de respostas entre as cinco primeiras, os
mesmos cossenos médios nos grupos (0,70 e 0,24) e três quartos das vizinhas de oito palavras em comum. Este trabalho resolve
quatro pontos a mais na primeira resposta; uma execução dele não diz por quê. O gensim é 15 vezes mais rápido, em quatro threads
de código compilado. No texto inventado os dois resolvem 56 de 56 analogias, e os testes conferem isso. O gensim também lê o
arquivo de vetores deste trabalho, e este trabalho lê o do gensim, com todos os números iguais.

O CBOW não é o mesmo algoritmo nos dois. A derivada da média das vizinhas divide o gradiente entre elas, e este trabalho faz isso,
como as diferenças finitas conferem. O gensim, como o programa original, dá o gradiente inteiro a cada vizinha. Com o gradiente
correto, a taxa 0,025 é baixa demais e resolve 10,3% das analogias. A taxa 0,2 foi a melhor de oito em 5 milhões de palavras, pelas
mesmas analogias que aparecem aqui, enquanto a taxa do gensim é a padrão dele. As duas últimas linhas, portanto, não dizem que um é
melhor do que o outro.

## Conceitos

- **A tarefa.** Para cada par (centro, vizinha) do texto, sorteie $k$ outras palavras e treine $k + 1$ regressões logísticas para
  distinguir a vizinha verdadeira delas: $\ell = -\ln \sigma(u_o \cdot h) - \sum_{i=1}^{k} \ln \sigma(-u_{n_i} \cdot h)$.
- **Dois modelos.** No skip-gram, $h$ é o vetor do centro; no CBOW, é a média dos vetores das vizinhas, e o centro é previsto.
- **Gradientes.** Com o erro $e_i = \sigma(u_i \cdot h) - t_i$, eles são $e_i h$ para cada $u_i$ e $\sum_i e_i u_i$ para $h$. Só
  $k + 2$ vetores mudam por par, qualquer que seja o vocabulário.
- **Palavras frequentes.** Cada ocorrência fica com probabilidade $\sqrt{t/f}$, e as palavras negativas vêm das contagens elevadas
  a $3/4$, sorteadas em tempo constante numa tabela do alias.
- **O que se aprende.** Com dimensões suficientes, $u_o \cdot v_c$ tende à informação mútua das duas palavras menos $\ln k$: os
  vetores são uma tabela comprimida de quem encontra quem.
- **Perguntas.** Vizinhas pelo cosseno, e analogias pela palavra mais próxima de $b - a + c$, ao lado da mais próxima só de $c$.

A explicação completa, com a dedução e um passo feito à mão, está em [Vetores de palavras](../../notes/word-embeddings.pt-BR.md).

## O arquivo de vetores, para outros trabalhos

O `train` grava `build/<corpus>-<modelo>.txt` no formato de texto do word2vec, que o gensim também lê e grava:

- a primeira linha tem o número de palavras e o número de dimensões, separados por um espaço;
- cada uma das outras tem uma palavra e os seus números, tudo separado por um espaço. Uma palavra nunca tem espaço;
- o arquivo é em UTF-8 com fim de linha LF, e as palavras vão da mais para a menos frequente;
- os números são de ponto flutuante de 32 bits com nove algarismos significativos, que os trazem de volta exatos.

```text
3 2
de 0.25 -1.5
pato 0.100000001 2
lagoa -0.75 0.5
```

Só os vetores de entrada são gravados, como saem do treino e sem dividir pelo comprimento. Ao lado do arquivo, um JSON de mesmo
nome guarda os ajustes, a curva da perda e as analogias resolvidas ao longo do treino; quem lê os vetores pode ignorá-lo. Para
partir dos vetores em outro trabalho (o [transformer](../transformer/README.pt-BR.md) aprende os seus):

```python
import sys
from pathlib import Path

sys.path.insert(0, "/work/self-study/nlp/word-embeddings")
from wordvec.vectors import Vectors

vectors = Vectors.load(
    Path("/work/self-study/nlp/word-embeddings/build/village-skipgram.txt")
)
vectors["patinho"]  # 30 números
vectors.matrix  # todos os vetores, um por linha: uma camada inicial de embeddings
vectors.index["patinho"]  # a linha de uma palavra
vectors.neighbours("patinho", 5), vectors.analogy("gato", "gatinho", "pato")
```

`run train --corpus village` grava esse arquivo em poucos segundos. `Vectors.save` grava o formato para qualquer matriz com uma
linha por palavra, e `Vectors.load` diz qual linha está errada quando um arquivo não está nele.

## Testes

O `tests/run-tests.sh` roda três checagens: `ruff format --check`, `ruff check` com as regras do `ruff.toml`, e os
57 testes de `tests/` com o unittest, cada um com o nome do que mostra:

- `test_model.py`: cada elemento dos dois gradientes contra diferenças finitas, para os dois modelos e cinco sementes, com
  palavras repetidas no lote; a perda contra o `log_loss` do scikit-learn; e os produtos dos vetores tendendo à informação mútua
  deslocada numa tabela conhecida de pares;
- `test_training.py`: os exemplos de uma passada contra laços lentos; no texto inventado, palavras de um grupo mais próximas do
  que palavras de grupos diferentes e 56 de 56 analogias plantadas, enquanto a linha de base não resolve nenhuma; a mesma semente
  dando os mesmos vetores;
- `test_vocabulary.py`: as contagens, a subamostragem e a tabela de palavras negativas contra a distribuição dela;
- `test_vectors.py`: as vizinhas do scikit-learn, as analogias uma a uma e em lotes, o arquivo de vetores e os erros dele, e as
  medidas em vetores feitos à mão;
- `test_wikitext.py`: um artigo inventado com todo tipo de marcação, um dump pequeno e as primeiras 200 mil palavras do de
  verdade, que só rodam quando ele foi baixado;
- `test_note.py`: cada número dos exemplos resolvidos do texto de conceitos;
- `test_cli.py`: a interface de ponta a ponta, o prompt com linhas vindas de um pipe, os gráficos, as mensagens, a demo e a
  comparação com a execução guardada do gensim no texto inventado.

```sh
./run self-study/nlp/word-embeddings test
```

## Limitações

- **Os vetores aprendem os preconceitos do texto.** A Wikipédia tem as suas lacunas e os seus pontos de vista, e o que os artigos
  dizem mais vezes sobre um grupo de pessoas acaba na geometria, como a literatura mediu em outros corpora. Este trabalho não mede
  isso nem corrige, e os seus arquivos de palavras não têm grupos de pessoas. Vetores assim não devem ordenar nem classificar
  pessoas.
- As analogias são 1.414 perguntas feitas de 91 pares de palavras, e uma palavra que o texto usa de um jeito estranho estraga
  dezenas delas. Os pares foram escolhidos à mão e são palavras comuns. A fração de uma execução não diz nada sobre outras
  relações.
- Foi medida uma execução de cada ajuste. Quanto as frações mudam com a semente, não.
- A taxa do CBOW foi escolhida com as mesmas analogias que o medem.
- O vocabulário é fixo: uma palavra vista menos de 25 vezes não tem vetor, e nada é construído a partir das letras dela.
- Uma palavra tem um vetor para todos os seus sentidos. *Manga* é da camisa e da mangueira, e aqui as vizinhas dela são todas
  frutas: *melancia*, *maracujá*, *goiaba*.
- O tokenizador é uma expressão regular. Nomes de duas palavras são duas palavras, e por isso *São Paulo* e *Rio de Janeiro* não
  estão nas analogias; os números saem, e as datas deixam buracos.
- Os exemplos de um lote de 512 usam os mesmos vetores e têm os gradientes somados, enquanto o programa original atualiza a cada
  par. Com a taxa 0,6, o CBOW divergiu. Uma palavra negativa pode ser a própria palavra a prever, como na fórmula; o programa
  original a pula.
- O treino usa um núcleo, e é bem mais lento do que os laços compilados do gensim.
- Outro computador pode dar vetores um pouco diferentes com a mesma semente, porque as somas do NumPy dependem do processador.

## Além do enunciado

- **O CBOW ao lado do skip-gram**, com os seus gradientes conferidos: `run train --model cbow`, `run evaluate --model cbow`.
- **O gensim no mesmo texto com os mesmos ajustes**: `run gensim`.
- **As analogias e a perda ao longo do treino**, medidas dez vezes: `run plot`.
- **Uma linha de base para as analogias**, que ignora a relação, e a fração de palavras cuja vizinha mais próxima é do seu grupo,
  ao lado do acaso: `run evaluate`.
- **Um texto inventado com respostas plantadas**, para os testes e para experimentar sem baixar nada: `--corpus village`.
- **Um leitor de marcação wiki**, sem biblioteca: [wikitext.py](wordvec/wikitext.py).
- **Uma demo roteirizada** de sete cenas, cada uma conferida: `demo`.

## Referências

- MIKOLOV, T.; CHEN, K.; CORRADO, G.; DEAN, J. Efficient Estimation of Word Representations in Vector Space. arXiv, 2013.
- MIKOLOV, T.; SUTSKEVER, I.; CHEN, K.; CORRADO, G.; DEAN, J. Distributed Representations of Words and Phrases and their
  Compositionality. arXiv, 2013.
- GOLDBERG, Y.; LEVY, O. word2vec Explained: deriving Mikolov et al.'s negative-sampling word-embedding method. arXiv, 2014.
- LEVY, O.; GOLDBERG, Y.; DAGAN, I. Improving Distributional Similarity with Lessons Learned from Word Embeddings.
  Transactions of the Association for Computational Linguistics, 3, 211–225, 2015.
- LINZEN, T. Issues in evaluating semantic spaces using word analogies. Proceedings of the 1st Workshop on Evaluating
  Vector-Space Representations for NLP, 13–18, 2016.
- IRSOY, O.; BENTON, A.; STRATOS, K. Corrected CBOW Performs as well as Skip-gram. Proceedings of the Second Workshop on Insights
  from Negative Results in NLP, 1–8, 2021.
- CALISKAN, A.; BRYSON, J. J.; NARAYANAN, A. Semantics derived automatically from language corpora contain human-like biases.
  Science, 356(6334), 183–186, 2017.
- WALKER, A. J. An Efficient Method for Generating Discrete Random Variables with General Distributions. ACM Transactions on
  Mathematical Software, 3(3), 253–256, 1977.
- gensim 4.4.0, `gensim.models.Word2Vec`.

Onde e quando cada item foi conferido está nas [referências de estudo por conta própria](../../../docs/references/self-study.md).
