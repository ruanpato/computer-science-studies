[English](README.md) · **Português**

# Busca densa e respostas a partir de trechos

Uma busca que compara significados em vez de palavras, ao lado do BM25 da área de [recuperação de
informação](../../../information-retrieval/README.pt-BR.md), e um modelo de linguagem pequeno que responde a partir do que foi
achado e mostra os trechos que leu. Na JurisTCU, com 150 consultas em português, o BM25 ganha da busca densa (nDCG@10 de 0,543
contra 0,461), e as duas juntas ganham do BM25 (0,595). O modelo de linguagem é o [transformer](../transformer/README.pt-BR.md)
desta área com quatro peças trocadas e pesos publicados.

| | |
|---|---|
| Área | [Estudo por conta própria](../../README.pt-BR.md), processamento de linguagem natural |
| Linguagem e ferramentas | Python 3.12 ou mais novo com NumPy, PyTorch e ONNX Runtime; o índice, o BM25 e as medidas do [índice invertido](../../../information-retrieval/inverted-index/README.pt-BR.md) e dos [modelos de recuperação](../../../information-retrieval/retrieval-models/README.pt-BR.md); os vetores dos [vetores de palavras](../word-embeddings/README.pt-BR.md), a atenção do [transformer](../transformer/README.pt-BR.md) e o k-means de [grupos e misturas](../../machine-learning/clustering-and-mixtures/README.pt-BR.md); scikit-learn nos testes; resultados do transformers e do tokenizers, guardados; ruff; unittest |
| Roda em | `python` |

Está escrito em Python porque os cinco trabalhos que ele junta são pacotes em Python.

## O que pede

Um estudo da busca por vetores e de respostas que se apoiam numa busca.

- dar um vetor a cada trecho de dois jeitos: a média dos vetores de palavras e um modelo treinado para frases;
- achar os mais próximos pelo cosseno, conferindo com uma busca pela definição, e medir o tempo ao lado de um índice aproximado;
- comparar com o BM25 na mesma coleção, com as mesmas consultas e medidas, e juntar os dois;
- responder perguntas com um modelo de linguagem pequeno e devolver os trechos que ele usou;
- fazer perguntas de resposta conhecida com a busca e sem ela, e contar o que dá errado;
- dizer quando o significado ganha das palavras e quando não ganha, com casos da coleção;
- rodar os testes e uma demo sem nenhum dos arquivos grandes.

## Como rodar

### Os arquivos

Há três coleções, e a menor não precisa de nada:

| `--collection` | Trechos | Do que precisa |
|---|---|---|
| `village` | os 16 avisos do mural de Vila Marreca, em [samples](samples/notice-board.csv) | nada: os vetores de palavras dela são aprendidos em poucos segundos |
| `gazette` | os 14 atos da gazeta inventada do Brejo, do [índice invertido](../../../information-retrieval/inverted-index/README.pt-BR.md) | os dois modelos |
| `juristcu` | os 16.045 enunciados da JurisTCU, decisões do Tribunal de Contas da União | os dois modelos, a coleção e, para `compare` e `costs`, os vetores de palavras |

Baixe os modelos e a coleção uma vez, a partir da raiz, com o script que confere o SHA-256 (veja
[datasets](../../../docs/datasets.md)):

```sh
uv run tools/fetch_dataset.py granite-embedding-model granite-embedding-tokenizer                  # 415 MB, os vetores
uv run tools/fetch_dataset.py qwen2-5-instruct-model qwen2-5-instruct-tokenizer                    # 995 MB, as respostas
uv run tools/fetch_dataset.py juristcu-documents juristcu-queries juristcu-judgements              # 95 MB, a coleção
uv run tools/fetch_dataset.py rslp-portuguese portuguese-stopwords                                 # o stemmer e as stopwords
```

Com o Python 3.11 ou mais novo, `python3 tools/fetch_dataset.py` funciona do mesmo jeito. Os modelos são o [Granite Embedding 97M
Multilingual R2](https://huggingface.co/ibm-granite/granite-embedding-97m-multilingual-r2), da IBM, e o
[Qwen2.5-0.5B-Instruct](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct), da Alibaba Cloud, os dois sob a Apache License 2.0. Os
vetores de palavras são os que `./run self-study/nlp/word-embeddings run train` grava.

### Num contêiner

A partir da raiz do repositório (veja o [guia de execução](../../../docs/running.pt-BR.md) para a preparação da primeira vez):

```sh
./run self-study/nlp/dense-retrieval test                                       # o ruff e os 75 testes
./run self-study/nlp/dense-retrieval demo                                       # seis cenas, cada uma conferida, sem nenhum arquivo
./run self-study/nlp/dense-retrieval run                                        # um prompt de perguntas sobre a gazeta
./run self-study/nlp/dense-retrieval run ask "Desde que ano existe o buraco da Rua das Flores?"
./run self-study/nlp/dense-retrieval run ask --collection village --reader sentence "Quanto custa o martelo?"   # sem arquivo
./run self-study/nlp/dense-retrieval run search --by sentences "Quem cuida das aves da praça?"
./run self-study/nlp/dense-retrieval run compare                                # todas as buscas nas 150 consultas
./run self-study/nlp/dense-retrieval run cases                                  # onde as duas buscas mais diferem
./run self-study/nlp/dense-retrieval run approximate                            # a busca em grupos
./run self-study/nlp/dense-retrieval run costs                                  # o tamanho e o tempo de cada busca
./run self-study/nlp/dense-retrieval run questions                              # respostas conhecidas, com e sem trechos
./run self-study/nlp/dense-retrieval run questions --collection juristcu
./run self-study/nlp/dense-retrieval run check                                  # ao lado das bibliotecas publicadas
./run self-study/nlp/dense-retrieval shell                                      # um shell na imagem python
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. O `ask` e o `search` aceitam `--by terms`, `words`, `idf`,
`sentences` ou `both`, e o `ask` aceita `--reader sentence`, que responde com a frase mais próxima em vez do modelo de linguagem,
e `--passages N`, em que 0 pergunta ao modelo sem trecho nenhum. O primeiro comando que precisa dos vetores da JurisTCU os
calcula, o que levou 15 minutos em quatro threads, e os guarda em `build/`. `--no-color` (antes do comando) ou a variável
`NO_COLOR` desliga as cores, e `python -m dense --help` lista os comandos.

### Nativamente

| Sistema | O que precisa | Comandos, a partir desta pasta |
|---|---|---|
| Linux | Python 3.12 ou mais novo e `pip install numpy torch onnxruntime regex`; `pip install scikit-learn` para os testes; o ruff para as conferências de formato e de lint; o repositório inteiro, porque os outros trabalhos estão em outras pastas | `python3 -m dense`, `python3 -m dense demo`, `sh tests/run-tests.sh` |
| macOS | o mesmo | os mesmos |
| Windows | o mesmo, no PowerShell, ou o `uv` | `uv run --no-project --with numpy --with torch --with onnxruntime --with regex python -m dense demo` |

Os testes e todos os comandos deste README rodaram no contêiner (Python 3.14.10, NumPy 2.5.5, PyTorch 2.15.0 para o processador,
ONNX Runtime 1.32.0, ruff 0.17.6). Nada rodou nativamente: a máquina com Windows deste trabalho só tem Python pelo `uv`, sem essas
bibliotecas.

### Exemplo

```text
$ ./run self-study/nlp/dense-retrieval run ask "Desde que ano existe o buraco da Rua das Flores?"
Reading the language model, 494 million numbers.
1987
Passages used, 1.5 s:
  [1] B-04
      O buraco da Rua das Flores passa a ser patrimônio histórico do município. Decreto: O buraco existe desde
      1987 e já tem nome, torcida e bloco de carnaval. Tapá-lo-ão somente depois da festa do seu aniversário.
  [2] B-10
      O contrato do coral municipal inclui aplausos, desde que medidos por fiscal. Contrato: O fiscal do
      contrato mediu 82 decibéis de aplausos e 3 de tosse. O pagamento aos cantores far-se-á em até 30 dias,
      em dó maior.
  [3] B-05
      O guarda-chuva esquecido na prefeitura por mais de 90 dias pertence ao setor de guarda-chuvas. Voto: O
      setor tem 214 guarda-chuvas, 3 galochas e nenhum funcionário. Pede-se aos donos que os busquem em dia de
      sol, quando a fila é menor.
```

A resposta está no primeiro trecho, e os outros dois são só os próximos da lista. Perguntado pelo nome da capivara nomeada, que
nenhum ato dá, o modelo responde *capivara*, no mesmo tom.

## Resultados

Num notebook com um Intel i7 de 13ª geração, em quatro threads, que também fazia outras coisas. Os tempos são só uma ordem de
grandeza.

### Palavras, vetores e os dois

A coleção, o índice, o BM25, as consultas, os julgamentos e as medidas são os dos [modelos de
recuperação](../../../information-retrieval/retrieval-models/README.pt-BR.md), e a linha do BM25 é igual à de lá. O vetor de um
enunciado vem da média dos [vetores de palavras](../word-embeddings/README.pt-BR.md) treinados na Wikipédia, da mesma média com
cada palavra pesada pelo idf, ou do modelo de frases:

```text
$ ./run self-study/nlp/dense-retrieval run compare
16,045 passages, 150 queries

                            P@10   R@10  MRR@10  nDCG@10    MAP  bpref  judged@10
-------------------------  -----  -----  ------  -------  -----  -----  ---------
BM25                       0.445  0.378   0.827    0.543  0.408  0.891      0.446
mean of word vectors       0.123  0.105   0.340    0.157  0.091  0.502      0.126
mean of word vectors, idf  0.144  0.125   0.384    0.185  0.114  0.546      0.145
sentence model             0.364  0.308   0.756    0.461  0.327  0.821      0.365
both, by the places        0.466  0.393   0.851    0.569  0.442  0.905      0.469
both, by the scores        0.493  0.417   0.871    0.595  0.466  0.911      0.495

Differences in nDCG@10, query by query

  sentence model - BM25: -0.083, better in 57, worse in 88, p = 0.0001
  mean of word vectors, idf - BM25: -0.359, better in 9, worse in 136, p = 0.0001
  both, by the places - BM25: +0.026, better in 94, worse in 52, p = 0.0934
  both, by the scores - BM25: +0.052, better in 104, worse in 35, p = 0.0001
  both, by the scores - both, by the places: +0.026, better in 80, worse in 55, p = 0.0022
```

- **A média dos vetores de palavras fica muito atrás.** Um enunciado tem umas quarenta palavras, e a média delas é parecida com a
  de qualquer outro texto do tribunal. Pesar pelo idf ajuda, e não basta.
- **O modelo de frases fica perto do BM25, e abaixo dele:** melhor em 57 consultas e pior em 88. Parte da diferença pode ser
  silêncio: 36% dos dez primeiros trechos dele foram julgados por alguém, contra 45% dos do BM25, e os outros contam como
  irrelevantes. Só nos julgados, o bpref dá 0,821 contra 0,891.
- **Juntos, eles ganham dos dois.** As pontuações postas na mesma escala e somadas, meio a meio, ganham 0,052 sobre o BM25 e
  vencem em 104 das 139 consultas em que os dois diferem. Somar os lugares ganha metade disso, o que ainda pode ser acaso (p =
  0,09). O meio a meio não foi escolhido nestas consultas; o melhor peso de uma metade das consultas, medido na outra metade, dá
  0,594 (o `compare` também mostra a tabela dos pesos e uma por tipo de consulta, que não estão copiadas aqui).
- **As consultas curtas do registro de buscas são as mais difíceis para todos.** Nelas o BM25 tem 0,351, o modelo de frases 0,272
  e os dois juntos 0,421. Nas expressões feitas para a coleção os três têm 0,652, 0,538 e 0,692, e nas perguntas dela, 0,627,
  0,572 e 0,674.

### Quando o significado ganha, e quando não ganha

O `run cases` lista as consultas em que os dois mais diferem. Os documentos citam pessoas reais, e por isso ele só mostra números
sobre eles.

| Consulta | BM25 | vetores | O que acontece |
|---|---:|---:|---|
| *independência das instâncias* | 0,39 | 0,83 | As duas palavras estão por toda parte num tribunal, onde *instância* tem vários sentidos. O modelo toma a expressão como uma ideia só, a de que as responsabilidades administrativa, civil e penal são julgadas em separado. |
| *pesquisa de mercado orçamento fornecedores* | 0,48 | 0,93 | Uma lista de palavras sobre estimar preços. Os enunciados dizem isso de muitos jeitos, e o modelo os reúne. |
| *planilha de custos e formação de preços* | 0,32 | 0,65 | As duas listas tratam das planilhas. Dos cinco primeiros trechos do BM25, três não foram julgados por ninguém, e dos cinco do modelo, um, e por isso parte deste ganho é o silêncio dos julgamentos. |
| *licitações e contratos* | 0,00 | 0,38 | Palavras tão comuns na coleção que o BM25 não consegue escolher entre centenas. |
| *parcelas de maior relevância e valor significativo* | 0,85 | 0,00 | Uma expressão fixa da lei. O BM25 acha os enunciados que a têm, e o modelo acha outros sobre valores e parcelas. Nenhum dos dez dele foi julgado. |
| *despesa sem cobertura contratual* | 0,87 | 0,15 | O mesmo, com outra expressão. |

Ou seja: vetores quando a pessoa não conhece as palavras da coleção, ou pergunta com uma frase inteira, ou só usa palavras comuns;
palavras quando a consulta é um nome, um número ou uma fórmula que quer dizer uma coisa só. Na vila é fácil ver os dois extremos:
*alicate enferrujado* não tem nenhuma palavra em comum com a oficina que conserta furadeira e serrote, e *processo 1987* é um
número que nenhum vetor conhece. Uma coleção que recebe os dois tipos de consulta pede as duas buscas.

### Exata e aproximada

A busca exata é um produto de matrizes, conferido com a definição em laços e com o scikit-learn. A aproximada agrupa os vetores
com o k-means, o que levou 6 segundos, e só olha dentro dos grupos mais próximos da consulta:

```text
$ ./run self-study/nlp/dense-retrieval run approximate
128 groups of 16,045 passages, made in 6 s; 150 queries

search     passages compared  of the 10 closest  ms per query
---------  -----------------  -----------------  ------------
exact                 100.0%             100.0%          0.65
1 group                 0.8%              43.7%          0.02
2 groups                1.7%              58.4%          0.03
4 groups                3.4%              70.1%          0.04
8 groups                7.1%              83.5%          0.06
16 groups              14.1%              93.3%          0.10
32 groups              27.8%              97.3%          0.20
64 groups              53.9%              99.6%          0.39
```

Com 16 grupos de 128, ela acha 93% dos dez mais próximos seis vezes mais depressa. Nesta coleção não vale a pena: a busca exata
leva menos de um milissegundo, e ler a consulta com o modelo leva cinco.

### O que cada busca custa

```text
$ ./run self-study/nlp/dense-retrieval run costs
                           index, MB  reading the query, ms  searching, ms
-------------------------  ---------  ---------------------  -------------
BM25                             0.9                   0.04           0.76
mean of word vectors             6.4                   0.01           0.11
mean of word vectors, idf        6.4                   0.01           0.11
sentence model                  24.6                   4.53           0.74
```

O índice do BM25 são as listas comprimidas dos termos, sem os textos e sem o vocabulário, e cada vetor é guardado em números de 32
bits. A parte cara da busca densa não está na tabela: passar os 16.045 enunciados pelo modelo, uma vez, levou 15 minutos, e o
próprio modelo tem 390 MB.

### Perguntas com a busca e sem ela

As perguntas estão em [samples](samples/): sobre a gazeta, 20 com resposta conhecida e 2 que nenhum ato responde; sobre a
JurisTCU, 13 e 2. Uma resposta está certa quando tem uma das formas aceitas. O modelo lê os três primeiros trechos e toma o token
mais provável a cada passo, e por isso diz sempre o mesmo:

```text
$ ./run self-study/nlp/dense-retrieval run questions
20 questions, and 2 without answer  passage found  right  gave up  s each  refused
----------------------------------  -------------  -----  -------  ------  -------
no passages                                     0      2        8     0.8   0 of 2
BM25                                           20     18        0     1.7   1 of 2
sentence model                                 20     18        0     1.8   1 of 2
BM25 and vectors                               20     18        0     1.7   1 of 2

$ ./run self-study/nlp/dense-retrieval run questions --collection juristcu
13 questions, and 2 without answer  passage found  right  gave up  s each  refused
----------------------------------  -------------  -----  -------  ------  -------
no passages                                     0      0        5     0.5   0 of 2
BM25                                            9      7        3     0.8   0 of 2
sentence model                                 12     10        2     1.0   1 of 2
BM25 and vectors                               13      9        2     0.9   1 of 2
```

- **Sem trechos, o modelo inventa ou desiste.** Das duas respostas certas dele sobre a gazeta, uma repete o gabinete que a
  pergunta quase diz, e a outra é um papagaio de sorte. Sobre o tribunal ele não sabe nenhuma das 13.
- **Com eles, lê bem, quase sempre.** A gazeta tem só 14 atos, e por isso toda busca acha o certo entre os três, e 18 das 20
  respostas estão certas. As duas erradas não são culpa da busca: do trecho que tem a resposta, ele não entende que os pombos
  pagam *uma pena*, nem que o fiscal das aves usa chapéu.
- **No tribunal, a busca decide.** O BM25 acha o trecho em 9 de 13 perguntas, o modelo de frases em 12 e os dois juntos nas 13. As
  perguntas foram escritas de propósito com outras palavras que as das decisões, e aí os vetores ajudam mais.
- **Achar mais não é acertar mais.** Com as duas buscas toda pergunta tem o seu trecho, e 9 respostas estão certas, uma a menos
  que só com o modelo de frases: o trecho certo vem com outros vizinhos, e numa pergunta o modelo então copia uma frase dele em
  vez do número de dias.
- **Recusa mal.** Das duas perguntas sem resposta de cada coleção ele recusa uma ou nenhuma, embora as instruções peçam isso.
  Perguntado quantos patos podem participar de um pregão eletrônico, ele diz cinco.

O modelo é pequeno. Um maior leria melhor, e a busca na frente dele seria a mesma.

### Ao lado das bibliotecas publicadas

Os tokenizadores e o modelo de linguagem são escritos aqui, e o [reference/run_transformers.py](reference/run_transformers.py)
rodou as bibliotecas de referência uma vez nos mesmos arquivos. Os resultados delas estão guardados em
[reference/transformers.json](reference/transformers.json):

```text
$ ./run self-study/nlp/dense-retrieval run check
equal      sentence tokens, tokenizers 0.23.3: 2,004 texts, 53,349 tokens
equal      language tokens, tokenizers 0.23.3: 2,004 texts, 54,387 tokens
equal      language model, transformers 5.26.0: 305 tokens read, scores up to 0.0001 apart, '82'
equal      language model, transformers 5.26.0: 244 tokens read, scores up to 0.0000 apart, 'A comissão de licitação'
equal      language model, transformers 5.26.0: 54 tokens read, scores up to 0.0000 apart, 'Lisboa'
```

O `check` passa por 2.000 textos com acentos, emoji e símbolos e por quatro frases. Quando as bibliotecas rodaram, os 16.045
enunciados também estavam lá, e os tokens dos dois modelos foram iguais nos 18.045 textos. O modelo de linguagem escreve as mesmas
respostas do transformers 5.26.0.

## Conceitos

- **Vetores de trechos.** A média dos vetores de palavras, ou um transformer treinado para que uma pergunta fique perto do trecho
  que a responde: $\ell = -\ln\big(\exp(q \cdot p^{+}/\tau) / \sum_i \exp(q \cdot p_i/\tau)\big)$.
- **Busca exata e aproximada.** O cosseno com todos os trechos, ou só com os dos grupos mais próximos, e a revocação que isso
  custa.
- **Juntar duas ordens.** Pelos lugares, $\sum 1/(60 + \text{lugar})$, ou pelas pontuações, na mesma escala e com pesos.
- **Respostas a partir de trechos.** Os trechos vão antes da pergunta no texto do modelo, e voltam com a resposta.
- **O que contar.** O trecho foi achado; a resposta está certa; o modelo desistiu; o modelo recusou o que não tem resposta.
- **Um modelo de hoje.** Posições rotativas, RMSNorm, SwiGLU e cabeças que dividem chaves e valores, sobre a atenção do
  transformer pequeno.

A explicação completa, com cada fórmula resolvida em números pequenos, está em [Busca densa e respostas a partir de
trechos](../../notes/dense-retrieval.pt-BR.md).

## Testes

O `tests/run-tests.sh` roda três conferências: `ruff format --check`, `ruff check` com as regras do `ruff.toml`, e os 75 testes de
`tests/` com o unittest, cada um com o nome do que mostra. Os que precisam de um modelo ou da coleção são pulados quando os
arquivos não estão em `data/`; os outros usam textos inventados, vetores de palavras aprendidos na hora e um modelo de linguagem
minúsculo com pesos sorteados:

- `test_search.py`: a busca exata contra laços e o scikit-learn, os grupos, a revocação e os dois jeitos de juntar;
- `test_vectors.py`: as médias dos vetores de palavras à mão, os vetores guardados num arquivo e calculados de novo quando os
  textos mudam, e o modelo de frases, que põe uma pergunta ao lado da sua resposta;
- `test_tokens.py`: os dois tokenizadores contra os resultados guardados da biblioteca, com acentos, emoji e tokens especiais;
- `test_qwen.py`: a rotação, a norma e as cabeças que dividem chaves, o cache contra o texto inteiro, e os pesos publicados contra
  as pontuações guardadas;
- `test_answers.py`: a conversa que o modelo recebe, a frase mais próxima, o que conta como resposta certa e, de ponta a ponta,
  uma pergunta cujo trecho é conhecido e está entre os usados;
- `test_experiment.py`: o BM25 daqui contra o do trabalho dele, e o peso escolhido numa metade das consultas e medido na outra;
- `test_note.py`: cada número dos exemplos resolvidos do texto de conceitos;
- `test_cli.py`: a interface de ponta a ponta, o prompt, as mensagens e a demo.

```sh
./run self-study/nlp/dense-retrieval test
```

## Limitações

- **Uma resposta pode estar errada e parecer certa.** O modelo tem meio bilhão de parâmetros, lê três trechos e nem sempre diz que
  não sabe. Os trechos mostrados são os que ele recebeu, e não uma garantia. Isto não é conselho jurídico: a JurisTCU é uma
  coleção de pesquisa, e as decisões mudam.
- O modelo de frases não foi treinado para este tribunal nem nesta coleção. Só um modelo foi tentado, e outros podem ir melhor.
- Os julgamentos da JurisTCU cobrem 15 documentos por consulta, escolhidos entre os resultados das buscas dos autores dela, e por
  isso uma busca nova é medida com muitos desconhecidos. Há enunciados quase iguais, um julgado e o outro não.
- As perguntas são poucas, 33 com resposta e 4 sem, e quem as escreveu conhecia os trechos. Os números mostram o que acontece, e
  não com que frequência aconteceria com outra pessoa. Uma pergunta sobre o tribunal ganhou mais trechos aceitos depois de uma
  primeira execução, em que o modelo acertou a partir de um enunciado que não estava na lista.
- Uma resposta está certa quando contém uma forma aceita, e por isso passa uma resposta longa com o número certo numa frase
  errada.
- Os vetores de palavras são os da Wikipédia, e as palavras de um tribunal que a Wikipédia não tem ficam sem vetor.
- Só a busca aproximada em grupos foi escrita. Não há quantização nem grafo, e a coleção é pequena demais para precisar deles.
- Os vetores dos trechos ficam inteiros na memória, e um trecho novo pede que o arquivo seja calculado de novo.

## Além do enunciado

- **O decodificador de um modelo publicado sobre a atenção desta área**, igual ao da biblioteca: [qwen.py](dense/qwen.py),
  `run check`.
- **Dois jeitos de juntar as buscas**, com o peso escolhido numa metade e medido na outra: `run compare`.
- **Uma tabela de custos**: o tamanho, o tempo da consulta e o tempo da busca: `run costs`.
- **Perguntas sem resposta na coleção**, para ver se o modelo recusa: `run questions`.
- **Uma resposta sem modelo de linguagem**, a frase mais próxima da pergunta: `--reader sentence`.
- **Uma demo com roteiro** de seis cenas, cada uma conferida, sem nenhum arquivo: `demo`.

## Referências

- KARPUKHIN, V. et al. Dense Passage Retrieval for Open-Domain Question Answering. EMNLP, 6769–6781, 2020.
- CORMACK, G. V.; CLARKE, C. L. A.; BUETTCHER, S. Reciprocal rank fusion outperforms Condorcet and individual rank learning
  methods. SIGIR, 758–759, 2009.
- JÉGOU, H.; DOUZE, M.; SCHMID, C. Product Quantization for Nearest Neighbor Search. IEEE Transactions on Pattern Analysis and
  Machine Intelligence, 33(1), 117–128, 2011.
- LEWIS, P. et al. Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks. arXiv, 2020.
- SU, J. et al. RoFormer: Enhanced transformer with Rotary Position Embedding. Neurocomputing, 568, 127063, 2024.
- QWEN TEAM. Qwen2.5 Technical Report. arXiv, 2024.
- FERNANDES, L. C. et al. JurisTCU, nas [referências de recuperação de
  informação](../../../docs/references/information-retrieval.md).
- transformers 5.26.0 e tokenizers 0.23.3.

Onde e quando cada item foi conferido está nas [referências de estudo por conta própria](../../../docs/references/self-study.md).
