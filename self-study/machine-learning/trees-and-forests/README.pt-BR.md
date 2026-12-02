[English](README.md) · **Português**

# k-NN, árvores de decisão e florestas aleatórias

Três classificadores escritos do zero com o NumPy: os k vizinhos mais próximos com escolha da distância, uma árvore de
decisão que corta pela entropia ou pela impureza de Gini, e uma floresta aleatória com o seu erro out-of-bag e duas
importâncias para cada variável. A cabra Jurema e os chapéus que ela come mostram o que cada um consegue ver, e um
dataset público mostra quanto vale cada um ao lado do scikit-learn e de um modelo linear.

| | |
|---|---|
| Área | [Estudo por conta própria](../../README.pt-BR.md), [aprendizado de máquina clássico](../README.pt-BR.md) |
| Linguagem e ferramentas | Python 3.12 ou mais novo com o NumPy; o scikit-learn como referência e para os datasets públicos; o matplotlib para os gráficos; ruff; unittest |
| Roda em | `python` |

O Python deixa este trabalho ao lado dos vizinhos: os dados vêm de
[regressão logística e Naive Bayes](../logistic-and-naive-bayes/README.pt-BR.md), e os folds, o pipeline e a validação
cruzada aninhada vêm da [validação de modelos](../model-validation/README.pt-BR.md).

## O que pede

Um estudo de três famílias de classificadores:

- os k vizinhos mais próximos com escolha da distância e do $k$;
- uma árvore de decisão com a entropia e a impureza de Gini, e com limites de profundidade e de tamanho das folhas;
- uma floresta aleatória com amostras bootstrap e um subconjunto aleatório das variáveis em cada nó;
- a importância das variáveis pela diminuição da impureza e por permutação;
- a acurácia comparada com o scikit-learn, e uma árvore pequena impressa como texto;
- dados públicos com a licença conferida, e a entropia, a impureza de Gini e o bagging explicados com fórmulas.

## Como rodar

### Num contêiner

Da raiz do repositório (veja o [guia de execução](../../../docs/running.pt-BR.md) para a primeira configuração):

```sh
./run self-study/machine-learning/trees-and-forests test                      # ruff e os 71 testes
./run self-study/machine-learning/trees-and-forests run datasets              # dois datasets públicos e cinco inventados
./run self-study/machine-learning/trees-and-forests run splits                # as melhores primeiras perguntas, com os ganhos
./run self-study/machine-learning/trees-and-forests run tree --max-depth 2    # uma árvore pequena como texto
./run self-study/machine-learning/trees-and-forests run tree --format dot --out build/tree.dot    # para o Graphviz
./run self-study/machine-learning/trees-and-forests run neighbours            # k-NN por k, distância e escala
./run self-study/machine-learning/trees-and-forests run map --model 15-nn     # o pasto desenhado com letras
./run self-study/machine-learning/trees-and-forests run forest                # o que se ganha olhando poucas variáveis
./run self-study/machine-learning/trees-and-forests run oob                   # erro out-of-bag ao lado de 5 folds
./run self-study/machine-learning/trees-and-forests run importance            # duas importâncias que discordam
./run self-study/machine-learning/trees-and-forests run compare               # cada modelo contra o do scikit-learn
./run self-study/machine-learning/trees-and-forests run validate              # validação cruzada aninhada, cerca de 20 segundos
./run self-study/machine-learning/trees-and-forests run plot                  # cinco gráficos SVG em build/plots
./run self-study/machine-learning/trees-and-forests demo                      # oito cenas, cada uma conferida
./run self-study/machine-learning/trees-and-forests shell                     # um shell na imagem python
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. A maioria dos comandos aceita `--dataset` e
`--seed`, e a mesma semente dá os mesmos números; `--no-color` (antes do comando) ou a variável `NO_COLOR` desliga as
cores, e `python -m trees <comando> --help` lista as outras opções.

### Nativamente

| Sistema | Requisitos | Comandos, desta pasta |
|---|---|---|
| Linux | Python 3.12 ou mais novo; `pip install numpy scikit-learn matplotlib`; ruff para as checagens de formato e lint | `python3 -m trees tree`, `python3 -m trees demo`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | o mesmo | o mesmo |
| Windows | o mesmo, no PowerShell | `python -m trees tree`, `python -m trees demo`, `python -m unittest discover -s tests -v` |

O trabalho acha sozinho os vizinhos no repositório (`trees/siblings.py`), então precisa do clone inteiro, não só desta
pasta. O teste inteiro rodou no contêiner (Python 3.14.10, NumPy 2.5.5, scikit-learn 1.9.1, matplotlib 3.11.2, ruff
0.17.6). Nada rodou nativamente no Linux, no macOS nem no Windows.

### Exemplo

Jurema, a cabra de Vila Sossego, comeu cinco de dez chapéus. Qual é a melhor primeira pergunta sobre um chapéu, e o que
a árvore faz com ela?

```text
$ ./run self-study/machine-learning/trees-and-forests run splits --top 4
ten-hats: [5 5] samples of ignored, eaten. Entropy 1.0000 bits, Gini 0.5000.

cut                                      yes        no   entropy    gain      Gini    gain
smell of cheese <= 3.5?                [4 0]     [1 5]    0.3900  0.6100    0.1667  0.3333
smell of cheese <= 2.5?                [3 0]     [2 5]    0.6042  0.3958    0.2857  0.2143
smell of cheese <= 6.5?                [5 2]     [0 3]    0.6042  0.3958    0.2857  0.2143
smell of cheese <= 4.5?                [4 1]     [1 4]    0.7219  0.2781    0.3200  0.1800

Sorted by entropy. The impurity after a cut is the mean of its two sides, weighted by their sizes.

$ ./run self-study/machine-learning/trees-and-forests run tree --dataset ten-hats
[samples of ignored, of eaten] gini of the node
smell of cheese <= 3.5?  [5, 5] 0.500
|-- yes: ignored  [4, 0] 0.000
`-- no: brim (cm) <= 14.5?  [1, 5] 0.278
    |-- yes: eaten  [0, 5] 0.000
    `-- no: ignored  [1, 0] 0.000

depth 2, 3 leaves; accuracy 1.0000 on 10 training samples
```

## Dados

| Dataset | O que é | Licença | Usado para |
|---|---|---|---|
| `breast-cancer` | Breast Cancer Wisconsin (Diagnostic): 569 amostras, 30 medidas de núcleos de células, malignas ou benignas | CC BY 4.0 | as comparações e a validação aninhada |
| `digits` | Optical Recognition of Handwritten Digits: 1797 dígitos como contagens de 8 por 8 | CC BY 4.0 | as comparações, com dez classes |
| `ten-hats` | inventado: dez chapéus pelo cheiro de queijo e pela aba | nenhuma | uma árvore à mão |
| `pasture` | inventado: 300 chapéus pelo lugar onde caíram; a Jurema come até onde vão os 4 m da corda, e 8% dos destinos são invertidos | nenhuma, feito de uma semente | as fronteiras, onde a verdade é conhecida |
| `wardrobe` | inventado: 400 desses chapéus com mais quatro colunas: a cópia de uma, e um preço, um número de série e uma fita que não dizem nada | nenhuma, feito de uma semente | as duas importâncias |
| `sourdough`, `fruit-stall` | inventados, do trabalho dos classificadores | nenhuma, feitos de uma semente | mais comparações |

Os dois datasets públicos vêm do UCI Machine Learning Repository e fazem parte do pacote do scikit-learn, então nada é
baixado. O carregador do trabalho dos classificadores confere o SHA-256 de cada arquivo antes de lê-lo e recusa outro
arquivo. As licenças, os checksums e as citações estão na
[lista de datasets](../../../docs/datasets.md#datasets-that-come-with-a-library).

## Resultados

**Ao lado do scikit-learn**, nas mesmas 427 amostras de treino e 142 de teste do `breast-cancer` (`run compare`):

| Modelo | Nosso | scikit-learn | Mesma resposta | O que foi comparado |
|---|---:|---:|---:|---|
| 5-NN, euclidiana, padronizado | 0,9577 | 0,9577 | 1,000 | as distâncias concordam até o arredondamento |
| árvore, Gini, profundidade 3 | 0,9296 | 0,9085 | 0,979 | 9 nós iguais, 2 empates, 0 diferentes |
| árvore, entropia, profundidade 3 | 0,9085 | 0,9085 | 1,000 | 9 nós iguais, 0 empates, 0 diferentes |
| floresta de 100 árvores | 0,9577 | 0,9437 | 0,986 | erro out-of-bag 0,0422 e 0,0422 |

Um **empate** é um nó em que dois cortes são igualmente bons. O scikit-learn o desfaz por uma ordem aleatória das
variáveis, e este trabalho pela ordem das colunas, então duas árvores corretas podem se separar ali, e a primeira
árvore de Gini se separa. A comparação percorre as duas árvores desde a raiz e para nos empates; até eles nenhum corte
difere, nos dois datasets públicos e em 300 aleatórios. As florestas usam outros números aleatórios, e são comparadas
pela acurácia.

**As três famílias**, por validação cruzada aninhada nas 427 amostras da parte de desenvolvimento do
[estudo de caso da validação de modelos](../model-validation/README.pt-BR.md#o-estudo-de-caso), com os folds dele
(`run validate`):

| Família | Configurações buscadas | Estimativa | Dispersão entre os folds externos |
|---|---:|---:|---:|
| k-NN, padronizado | 12 | 0,9673 | 0,017 |
| árvore | 12 | 0,9251 | 0,020 |
| floresta de 50 árvores | 3 | 0,9555 | 0,010 |
| regressão logística, daquele estudo | 6 | **0,9766** | 0,008 |

O que os números sustentam: uma árvore sozinha está uns quatro pontos atrás das outras, mais que a sua dispersão. A
ordem das outras três é menos certa, já que as diferenças são mais ou menos do tamanho das dispersões. A parte reservada
daquele estudo não é lida aqui, porque foi feita para ser lida uma vez.

**O que cada um vê.** No pasto a verdade é um círculo. `run map` desenha cada modelo, e `boundaries.svg` mostra seis
deles com os chapéus. Um vizinho aprende todos os destinos estranhos e concorda com o círculo em 89,9% da área;
quinze, em 96,2%. Uma árvore sem limites, em 87,1%; uma pequena desenha uma caixa, 92,3%; cem árvores profundas juntas,
95,7%.

## Conceitos

- **k vizinhos mais próximos.** Guarde os dados; uma amostra nova recebe a classe com mais votos entre as $k$ mais
  próximas. Nenhum custo para ajustar, $O(nd)$ para cada previsão. $k$ pequeno: variância. $k$ grande: viés.
- **Impureza.** Com $p_c$ as frações das classes num nó, a entropia é $H = -\sum p_c \log_2 p_c$ e a impureza de Gini é
  $G = 1 - \sum p_c^2$. Um corte vale a impureza do nó menos a impureza média dos filhos, ponderada pelos tamanhos; nunca
  é negativo.
- **Árvore de decisão.** Em cada nó, tente cada limiar de cada variável e fique com o corte que mais vale;
  $`O(d\,n \log n)`$ por nó com as colunas ordenadas e contagens acumuladas. As regiões são caixas, e só a ordem dos
  valores importa.
- **Bagging e floresta aleatória.** A média de $B$ árvores com variância $\sigma^2$ e correlação $\rho$ tem a variância
  $\rho \sigma^2 + \frac{1 - \rho}{B} \sigma^2$. Amostras bootstrap e subconjuntos aleatórios das variáveis baixam o
  $\rho$.
- **Erro out-of-bag.** Cada árvore perde cerca de $e^{-1} \approx 37$% das amostras, que podem julgá-la.
- **Importância.** Pela impureza: a diminuição que cada variável trouxe, de graça e com viés. Por permutação: a acurácia
  perdida quando a coluna dela é embaralhada, em amostras que o modelo não viu.

A explicação completa, com exemplos resolvidos, está em
[vizinhos, árvores e florestas](../../notes/neighbours-trees-and-forests.pt-BR.md).

## Testes

`tests/run-tests.sh` roda três checagens: `ruff format --check`, `ruff check` com as regras de `ruff.toml`, e os 71
testes de `tests/` com o unittest, cada um com o nome do que mostra, em cerca de um minuto:

- `test_knn.py`: distâncias e votos à mão; a desigualdade triangular; as duas pontas do $k$; os empates;
- `test_tree.py`: as impurezas e os cortes à mão, com frações; a busca contra a força bruta em 200 grupos aleatórios; a
  árvore dos dez chapéus; um ou exclusivo; limites que se cumprem; os mesmos grupos em outras unidades; os desenhos como
  texto, DOT e Mermaid;
- `test_forest.py`: a fração fora da amostra, o voto out-of-bag de um chapéu, o erro em 20.000 chapéus novos; a perda
  esperada de uma permutação sobre todas as trocas; a importância de um número de série;
- `test_reference.py`: vizinhos, distâncias e probabilidades iguais aos do `KNeighborsClassifier`; árvores iguais às do
  `DecisionTreeClassifier` nó a nó, até o primeiro empate; florestas a menos de dois pontos do
  `RandomForestClassifier` em média, e as duas importâncias perto das da referência;
- `test_cli.py`: cada comando, as mensagens para pedidos errados, a demo e os gráficos.

```sh
./run self-study/machine-learning/trees-and-forests test
```

## Limitações

- Só classificação. Não há árvores de regressão, boosting, valores ausentes nem variáveis categóricas com mais de dois
  valores, a não ser como números.
- As árvores param por limites e não são podadas depois.
- O k-NN compara cada amostra nova com o conjunto de treino inteiro; não há uma árvore k-d, e 1.797 dígitos são
  confortáveis, mas um milhão não seria.
- A floresta é NumPy sequencial: 100 árvores em 427 amostras levam cerca de um segundo. O scikit-learn é compilado, e
  muito mais rápido em dados maiores.
- Uma floresta tira a média das probabilidades das árvores, como o scikit-learn; a original de Breiman conta um voto por
  árvore.
- A importância por permutação mede a acurácia e uma variável por vez, então variáveis que se repetem escondem umas às
  outras.
- Os arquivos DOT seguem a [linguagem DOT](https://graphviz.org/doc/info/lang.html) e os testes conferem os nós, as
  arestas e as aspas, mas o Graphviz não está na imagem e nenhum arquivo foi desenhado com ele.
- A validação aninhada usa um dataset e um conjunto de folds. Ela não diz nada sobre qual família é melhor em outro
  lugar.

## Além do pedido

- **A árvore aprendida como arquivo do Graphviz e como diagrama Mermaid**, que o GitHub desenha:
  `run tree --format dot --out build/tree.dot`, e depois `dot -Tsvg build/tree.dot -o tree.svg` numa máquina com o
  Graphviz; `run tree --format mermaid`.
- **O erro out-of-bag ao lado da validação cruzada**, árvore a árvore: `run oob`, e `out-of-bag.svg`.
- **Fronteiras de decisão** de seis modelos sobre o pasto, com a fração da área que cada um acerta: `run map` com
  letras, e `boundaries.svg`.
- **O que uma floresta ganha com árvores diferentes**: a acurácia de uma árvore, com que frequência duas árvores
  concordam, e a acurácia da floresta, pelo número de variáveis por nó: `run forest --dataset digits`.
- **Colunas inúteis que parecem importantes**, e duas cópias que dividem a importância: `run importance`.
- **Validação cruzada aninhada** das três famílias ao lado da regressão logística: `run validate`.
- **Uma demo roteirizada** de oito cenas, cada uma conferida: `demo`.

## Para outros trabalhos

Os modelos têm `fit`, `predict` e `predict_proba`, então entram nos pipelines da
[validação de modelos](../model-validation/README.pt-BR.md) e nas funções do scikit-learn que só precisam disso:

```python
import sys

sys.path.insert(0, "/work/self-study/machine-learning/trees-and-forests")
from trees import DecisionTree, KNearestNeighbours, RandomForest, permutation_importance

# X_train, y_train, X_test, y_test: arrays, com quaisquer rótulos
forest = RandomForest(n_trees=200, seed=1).fit(X_train, y_train)
forest.oob_error_
permutation_importance(forest, X_test, y_test).mean
```

A [competição Titanic](../../../machine-learning/titanic-competition/README.pt-BR.md) usa as árvores e a floresta do
scikit-learn em passageiros, e lê as importâncias delas.

## Referências

- HASTIE, T.; TIBSHIRANI, R.; FRIEDMAN, J. The Elements of Statistical Learning. 2. ed. Springer, 2009.
- COVER, T.; HART, P. Nearest neighbor pattern classification. IEEE Transactions on Information Theory, 13(1), 21–27,
  1967.
- QUINLAN, J. R. Induction of decision trees. Machine Learning, 1(1), 81–106, 1986.
- HYAFIL, L.; RIVEST, R. L. Constructing optimal binary decision trees is NP-complete. Information Processing
  Letters, 5(1), 15–17, 1976.
- BREIMAN, L. Bagging predictors. Machine Learning, 24(2), 123–140, 1996.
- BREIMAN, L. Random forests. Machine Learning, 45(1), 5–32, 2001.
- STROBL, C.; BOULESTEIX, A.-L.; ZEILEIS, A.; HOTHORN, T. Bias in random forest variable importance measures:
  illustrations, sources and a solution. BMC Bioinformatics, 8, 25, 2007.
- scikit-learn 1.9.1, os modelos de referência e os datasets públicos.

Onde e quando cada entrada foi conferida está nas
[referências de estudo por conta própria](../../../docs/references/self-study.md).
