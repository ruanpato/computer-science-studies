[English](README.md) · **Português**

# Validação de modelos e o compromisso entre viés e variância

Quão bom é um modelo em dados que ele não viu, e como descobrir sem se enganar? Este trabalho escreve as
ferramentas do zero com o NumPy: a validação cruzada em k folds e a estratificada, a decomposição em viés e
variância por simulação, as curvas de aprendizado e de validação, as buscas e a validação cruzada aninhada.
Depois mostra duas maneiras de conseguir um resultado maravilhoso em caras ou coroas, e fecha com um estudo
de caso completo num dataset público, da divisão a uma única medição em amostras que ninguém tinha olhado.

| | |
|---|---|
| Área | [Estudo por conta própria](../../README.pt-BR.md), [aprendizado de máquina clássico](../README.pt-BR.md) |
| Linguagem e ferramentas | Python 3.12 ou mais novo com o NumPy; o scikit-learn como referência e para o dataset público; o matplotlib para os gráficos; ruff; unittest |
| Roda em | `python` |

O Python deixa este trabalho ao lado dos modelos que ele valida: os mínimos quadrados e a Ridge da
[regressão linear de três maneiras](../linear-regression/README.pt-BR.md), e a regressão logística e o Naive
Bayes gaussiano de [regressão logística e Naive Bayes](../logistic-and-naive-bayes/README.pt-BR.md). Os
intervalos da medição final são os de Wilson do
[modelo Beta-Binomial](../../bayesian-and-stochastic/beta-binomial/README.pt-BR.md).

## O que pede

Um estudo de como medir um modelo, em seis partes:

- implementar a validação cruzada em k folds e a estratificada, e comparar as duas com o scikit-learn; os
  folds têm de ser disjuntos e cobrir os dados;
- mostrar a decomposição em viés e variância por simulação, com modelos de complexidade crescente;
- desenhar curvas de aprendizado e curvas de validação, e dizer como lê-las;
- mostrar o vazamento de dados de um passo de preparação ajustado fora dos folds, e a correção com um
  pipeline;
- rodar um estudo de caso num dataset público com a licença conferida: divisão, linha de base, seleção do
  modelo com validação cruzada aninhada, e uma medição numa parte reservada;
- escrever as conclusões com os limites da evidência; cada resultado vem de uma semente fixa.

## Como rodar

### Num contêiner

Da raiz do repositório (veja o [guia de execução](../../../docs/running.pt-BR.md) para a primeira
configuração):

```sh
./run self-study/machine-learning/model-validation test                     # ruff e os 58 testes
./run self-study/machine-learning/model-validation run folds --ordered      # folds simples e estratificados
./run self-study/machine-learning/model-validation run compare              # cada ferramenta contra a do scikit-learn
./run self-study/machine-learning/model-validation run tradeoff             # viés, variância e ruído por grau
./run self-study/machine-learning/model-validation run learning-curve --degree 9
./run self-study/machine-learning/model-validation run validation-curve --dataset breast-cancer
./run self-study/machine-learning/model-validation run leakage              # resultados maravilhosos em caras ou coroas
./run self-study/machine-learning/model-validation run case-study           # o estudo completo, cerca de 15 segundos
./run self-study/machine-learning/model-validation run intervals            # com que frequência um intervalo contém a verdade
./run self-study/machine-learning/model-validation run budget               # busca em malha contra aleatória
./run self-study/machine-learning/model-validation run plot                 # seis gráficos SVG em build/plots
./run self-study/machine-learning/model-validation demo                     # sete cenas, cada uma conferida
./run self-study/machine-learning/model-validation shell                    # um shell na imagem python
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. Todos os comandos menos `compare` e
`demo` aceitam `--seed`, e a mesma semente dá os mesmos números; `--no-color` (antes do comando) ou a variável
`NO_COLOR` desliga as cores, e `python -m validation <comando> --help` lista as outras opções.

### Nativamente

| Sistema | Requisitos | Comandos, desta pasta |
|---|---|---|
| Linux | Python 3.12 ou mais novo; `pip install numpy scikit-learn matplotlib`; ruff para as checagens de formato e lint | `python3 -m validation case-study`, `python3 -m validation demo`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | o mesmo | o mesmo |
| Windows | o mesmo, no PowerShell | `python -m validation case-study`, `python -m validation demo`, `python -m unittest discover -s tests -v` |

O trabalho acha sozinho os vizinhos no repositório (`validation/neighbours.py`), então precisa do clone
inteiro, não só desta pasta. O teste inteiro rodou no contêiner (Python 3.14.10, NumPy 2.5.5, scikit-learn
1.9.1, matplotlib 3.11.2, ruff 0.17.6). Nada rodou nativamente no Linux, no macOS nem no Windows.

### Exemplo

Madame Zuleika anota 2000 presságios para cada um dos 60 padeiros do concurso de tortas, e uma moeda decide
quem ganha uma fita. Ela fica com os 20 presságios que mais combinam com as fitas e faz a validação cruzada de
um Naive Bayes gaussiano sobre eles:

```text
$ ./run self-study/machine-learning/model-validation run leakage
1. Choosing features outside the folds: 60 bakers, 2000 omens, coin-flip ribbons, 20 contests
                                               accuracy     min     max
20 omens chosen on all bakers, then 5 folds       0.908   0.867   0.983  ###########################
20 omens chosen inside each fold (pipeline)       0.496   0.350   0.650  ###############
the same model on 1000 new bakers                 0.498   0.440   0.522  ###############

2. Reporting the winner's own score: 50 models that read one omen each, 20 contests
                                               accuracy     min     max
cross-validation score of the best of 50          0.653   0.617   0.700  ####################
nested cross-validation of the same search        0.476   0.317   0.633  ##############
```

Os presságios foram escolhidos com as fitas do fold que ia ser reservado, então o resultado é 91% em algo que
ninguém consegue prever. Com a escolha dentro do pipeline, volta a ser cara ou coroa. A terceira parte do
comando, que não aparece aqui, faz o mesmo com um passo que não lê os rótulos, o padronizador, onde a
diferença é de 0,0024.

O outro personagem é o Maestro Percival, o galo da Vila Sossego, cujo canto tem um volume verdadeiro para cada
hora entre 4:00 e 8:00 e é medido com um aparelho que erra por 3 dB. Como a verdade é conhecida, dá para pôr
cada estimativa ao lado dela.

## Dados

| Dataset | O que é | Licença | Usado em |
|---|---|---|---|
| `breast-cancer` | Breast Cancer Wisconsin (Diagnostic): 569 amostras, 30 medidas de núcleos de células, malignas ou benignas | CC BY 4.0 | o estudo de caso, duas curvas e uma parte do `leakage` |
| `rooster` | inventado: o volume de um canto pela hora, $f(x) = 72 + 10 \sin(3{,}5x) + 4x$ mais um ruído de 3 dB | nenhuma, feito de uma semente | a decomposição, as curvas, o orçamento de busca |
| presságios | inventados: números normais padrão e rótulos equilibrados que não dependem deles | nenhuma, feitos de uma semente | os vazamentos |
| `sourdough` | inventado, do trabalho dos classificadores: pães por horas de fermentação e temperatura da cozinha, murchos ou crescidos | nenhuma, feito de uma semente | os intervalos, e um estudo de caso rápido |

O dataset público vem do UCI Machine Learning Repository e faz parte do pacote scikit-learn, como
`breast_cancer.csv`, então nada é baixado. O carregador do trabalho dos classificadores confere o SHA-256 do
arquivo antes de lê-lo e recusa outro arquivo. A licença, o checksum e a citação estão na
[lista de datasets](../../../docs/datasets.md#datasets-that-come-with-a-library).

## O estudo de caso

O `run case-study` pergunta quão bem um modelo simples separa amostras malignas de benignas. A ordem dos
passos é o que importa, e o `validation/case_study.py` está escrito nessa ordem.

1. **Divisão.** Um quarto de cada classe fica reservado: 142 amostras, 53 delas malignas. As outras 427 são a
   parte de desenvolvimento, e tudo daqui até o passo 5 lê só elas, inclusive as curvas deste trabalho.
2. **Linhas de base.** A classe majoritária acerta 62,8% das vezes. Uma regressão logística sobre uma medida,
   a mais correlacionada com a classe nos folds de treino, chega a 91,3% nos cinco folds.
3. **Candidatos.** 21 configurações em cinco famílias: as duas linhas de base, o Naive Bayes gaussiano com as
   $k$ melhores medidas, a regressão logística em seis valores de $C$, e os dois passos juntos. O padronizador
   e a escolha das medidas ficam dentro do pipeline. A métrica é a acurácia, fixada antes da busca, e um
   empate vai para a configuração mais simples.
4. **Seleção e o seu preço.** A busca escolhe as 20 melhores medidas e $C = 1$, com 0,9812 nos folds. A
   validação cruzada aninhada, em que cada fold externo fica fora de uma busca própria, dá ao procedimento
   inteiro **0,9765**, com uma dispersão de 0,012 entre os folds.
5. **Uma medição.** O modelo escolhido, ajustado nas 427 amostras, é medido uma vez nas 142:

| Modelo | Acurácia | Intervalo de 95% | Malignas encontradas | Intervalo de 95% |
|---|---:|---|---:|---|
| classe majoritária | 0,6268 | 0,545 a 0,702 | 0/53 | 0,000 a 0,068 |
| uma medida | 0,8944 | 0,833 a 0,935 | 46/53 | 0,752 a 0,935 |
| 20 medidas, logística, $C = 1$ | **0,9859** | 0,950 a 0,996 | 51/53 | 0,872 a 0,990 |

### Conclusões, e até onde elas vão

- **O que a evidência sustenta.** Um modelo linear sobre estas medidas acerta em cerca de 95% a 99,6% de
  amostras como estas, claramente mais do que uma medida sozinha, cujo intervalo termina em 93,5%. A
  estimativa aninhada, 0,9765, feita antes de a parte reservada ser lida, está dentro desse intervalo.
- **O que ela não sustenta.** Ela não diz que esta configuração é a melhor. Os cinco folds externos escolheram
  quatro configurações diferentes, os nove melhores candidatos estão a menos de 1,7 ponto uns dos outros, e a
  dispersão de um resultado entre os folds é de cerca de um ponto. "Regressão logística com uma penalidade
  moderada" é o achado; "20 medidas" é em grande parte acaso.
- **A busca não custou nada visível aqui.** Os resultados internos (0,9748) não ficam acima dos externos
  (0,9765): com poucos candidatos bons e 427 amostras, o otimismo da escolha é menor que o ruído. Os
  presságios mostram o caso em que não é.
- **O resultado que mais importa é o menos certo.** Deixar passar uma amostra maligna é o erro caro, e 2 de 53
  passaram: o intervalo da fração encontrada, 0,872 a 0,990, é duas vezes e meia mais largo que o outro. O
  modelo foi escolhido pela acurácia, que conta os dois erros igual, com o limiar em 0,5.
- **Mais dados do mesmo tipo acrescentariam pouco.** A curva de aprendizado da regressão logística vai de
  0,939 com 30 amostras a 0,977 com 340, e a distância até o resultado de treino cai de 6 pontos para menos
  de 1.
- **Um dataset, uma divisão.** Os intervalos contam o acaso de ter sorteado estas 142 amostras, e nada mais:
  nem outra divisão, nem amostras colhidas em outro lugar, com outros instrumentos ou outra proporção de casos
  malignos. A parte reservada não foi lida antes, mas o dataset é bem conhecido, e o trabalho dos
  classificadores já tinha medido modelos parecidos nele com outra divisão; a escolha dos candidatos não foi
  feita às cegas. Nada disto é evidência para uso em pacientes.

## Conceitos

- **Validação cruzada em k folds.** Corte as $n$ amostras em $k$ folds disjuntos; ajuste em $k - 1$ e meça no
  que sobrou, $k$ vezes; tire a média. *Estratificada*: os rótulos, ordenados por classe, são distribuídos aos
  folds como cartas, de modo que as contagens de cada classe diferem em no máximo um entre os folds.
- **Viés e variância.** Num $x$ fixo, sobre conjuntos de treino que diferem no ruído,
  $\mathbb E\,(y - \hat f)^2 = (\mathbb E \hat f - f)^2 + \operatorname{Var}\hat f + \sigma^2$. Para um modelo
  linear em $y$, $\hat f = Hy$, as duas partes são exatas: o viés é $(H - I)f$, e a variância, na média dos
  $n$ pontos, é $\sigma^2 \lVert H \rVert_F^2 / n$, que para os mínimos quadrados com $p$ coeficientes é
  $\sigma^2 p / n$.
- **Curva de aprendizado.** Os dois resultados contra o tamanho da parte de treino. Duas curvas que se
  encontram num valor ruim: viés, e mais dados não ajudam. Uma distância que se fecha quando chegam dados:
  variância, e eles ajudam.
- **Curva de validação.** Os dois resultados contra uma configuração. O de treino sempre prefere o modelo mais
  complexo; o de validação volta atrás.
- **Vazamento.** Um passo que aprende com o fold de validação. Ajuste cada passo dentro dos folds: o
  `Pipeline` é o que entra na validação cruzada, não a saída dele.
- **Validação cruzada aninhada.** O melhor resultado de uma busca é favorecido pela escolha. Um laço externo
  deixa um fold fora de cada busca e mede o procedimento "buscar, depois reajustar". Custa $K(km + 1)$ ajustes
  para $m$ configurações, $k$ folds internos e $K$ externos; este trabalho ajusta todas as configurações em
  cada parte externa, $K(km + m)$, para responder por cada família com uma só rodada.
- **Intervalo bootstrap.** Sorteie os $n$ resultados fora do fold com reposição muitas vezes, e corte 2,5% das
  médias de cada lado.

A explicação completa, com exemplos feitos à mão, está em
[Validação de modelos e o compromisso entre viés e variância](../../notes/model-validation.pt-BR.md).

## Testes

O `tests/run-tests.sh` roda três checagens: `ruff format --check`, `ruff check` com as regras do `ruff.toml`,
e os 58 testes de `tests/` com o unittest, cada um com o nome do que mostra, em cerca de 40 segundos:

- `test_folds.py`: folds à mão; em 200 tamanhos e rótulos aleatórios, folds disjuntos que cobrem os dados;
  folds estratificados que diferem em no máximo uma amostra de cada classe; o que é recusado;
- `test_crossval.py`: uma validação cruzada à mão; um modelo que anota em que foi ajustado, para provar que
  nenhum ajuste vê o seu fold de validação e que nenhuma busca interna vê o fold externo; uma estimativa
  aninhada à mão, em que o resultado interno é perfeito e o externo é zero; curvas; o pipeline e a escolha de
  variáveis;
- `test_tradeoff.py`: a variância $\sigma^2 p / n$ e a projeção $H^2 = H$; nenhum viés quando a verdade é um
  polinômio do grau ajustado; 2000 conjuntos de treino simulados contra os valores exatos; o risco verdadeiro
  contra um milhão de cantos novos;
- `test_leakage.py`: mais de 85% em caras ou coroas com o vazamento e 50% sem ele; o otimismo do melhor de 50
  modelos; os intervalos à mão e a cobertura deles; as duas buscas;
- `test_reference.py`: folds iguais aos do `KFold` e do `StratifiedKFold` índice a índice; os resultados de
  cada fold, as duas curvas e uma busca aninhada iguais aos de `cross_val_score`, `learning_curve`,
  `validation_curve` e `GridSearchCV` até $10^{-6}$; o `SelectBest` igual ao `SelectKBest`;
- `test_cli.py`: o estudo de caso (virar todos os rótulos da parte reservada não muda nenhuma escolha, só a
  última medição), cada comando, as mensagens para pedidos errados, a demo e os gráficos.

```sh
./run self-study/machine-learning/model-validation test
```

## Limitações

- A decomposição é do erro quadrático, em horas fixas, só sobre o ruído. A acurácia de um classificador não
  tem uma soma de três partes assim, e não é decomposta aqui.
- O viés e a variância exatos valem para modelos lineares em $y$; para qualquer outro modelo só a simulação
  responde.
- Os folds supõem que as amostras são independentes. Não há folds por grupo (várias amostras de uma pessoa)
  nem por tempo, e em dados assim estes folds vazam.
- O `SelectBest` olha uma variável por vez, com as classes codificadas em 0 e 1 ou um alvo numérico.
- Os intervalos do `run intervals` prometem 95%, e em 300 fornadas de 120 pães o bootstrap contém a verdade em
  93,0% e o dos folds em 92,3%. A própria simulação erra por cerca de 2,5 pontos, então estes números não
  provam que os intervalos são curtos demais, e outros tamanhos ou modelos dariam outros números. Nenhum dos
  dois intervalos conta o que outro conjunto de treino teria mudado.
- A comparação das buscas usa um problema com duas configurações. Ela mostra que nenhuma ganha ali, e nada
  mais.
- O estudo de caso compara só modelos lineares e o Naive Bayes gaussiano, pela acurácia, a partir de uma
  divisão.
- Os folds embaralhados diferem dos do scikit-learn para a mesma semente, porque os geradores são outros; as
  contagens de cada classe são as mesmas.

## Além do pedido

- **Intervalos bootstrap para o resultado, e a cobertura deles** medida em dados inventados, onde dá para
  calcular a acurácia verdadeira: `run intervals`, e `intervals.svg`.
- **Busca em malha contra busca aleatória com o mesmo orçamento**, julgadas pelo risco verdadeiro da escolha.
  Em 40 datasets o risco médio cai de 11,9 para 11,2 dB² com a malha e de 11,8 para 11,3 com os sorteios,
  quando o orçamento vai de 4 a 25 configurações; só o ruído é 9: `run budget`.
- **A decomposição exata** ao lado da simulada, pela matriz suavizadora de cada modelo, e o mesmo compromisso
  ao longo da penalidade da Ridge: `run tradeoff --alpha 0.1`, e `tradeoff.svg`.
- **O otimismo do vencedor** medido à parte do vazamento de um passo: a segunda parte do `run leakage`.
- **Curvas no terminal**, com um pequeno gráfico de letras, e seis gráficos em arquivos SVG que saem iguais,
  byte a byte, todas as vezes: `run plot`.
- **Uma demo roteirizada** de sete cenas, cada uma conferida: `demo`.

## Para outros trabalhos

Os divisores têm o `split` e o `get_n_splits` do scikit-learn, e as funções aceitam qualquer modelo com `fit`
e `predict`, deste repositório ou do scikit-learn. Um modelo é dado como uma função que devolve um novo, ainda
não ajustado:

```python
import sys

sys.path.insert(0, "/work/self-study/machine-learning/model-validation")
from validation import (
    ACCURACY,
    Candidate,
    Pipeline,
    Standardise,
    StratifiedKFold,
    nested,
)

# make_model(k): um modelo novo com a configuração k; X, y: a parte de desenvolvimento
options = [
    Candidate(f"k={k}", lambda k=k: Pipeline(Standardise(), make_model(k)), "knn")
    for k in (1, 5, 15)
]
table = nested(options, X, y, StratifiedKFold(5, 1), StratifiedKFold(5, 2), ACCURACY)
table.estimate().outer.mean()
```

O estudo de [k-NN, árvores de decisão e florestas aleatórias](https://github.com/ruanpato/computer-science-studies/issues/111)
pode ser validado assim. A [competição do Titanic](../../../machine-learning/titanic-competition/README.pt-BR.md)
aplica a mesma prática com as ferramentas do scikit-learn: folds estratificados, cada passo no pipeline, uma
estimativa aninhada para um modelo ajustado, e o resultado de uma parte reservada pelo Kaggle que saiu mais
baixo que o da validação cruzada.

## Referências

- HASTIE, T.; TIBSHIRANI, R.; FRIEDMAN, J. The Elements of Statistical Learning. 2. ed. Springer, 2009.
- STONE, M. Cross-validatory choice and assessment of statistical predictions. Journal of the Royal
  Statistical Society, Series B, 36(2), 111–133, 1974.
- GEMAN, S.; BIENENSTOCK, E.; DOURSAT, R. Neural networks and the bias/variance dilemma. Neural Computation,
  4(1), 1–58, 1992.
- AMBROISE, C.; MCLACHLAN, G. J. Selection bias in gene extraction on the basis of microarray gene-expression
  data. Proceedings of the National Academy of Sciences, 99(10), 6562–6566, 2002.
- VARMA, S.; SIMON, R. Bias in error estimation when using cross-validation for model selection. BMC
  Bioinformatics, 7, 91, 2006.
- KAUFMAN, S.; ROSSET, S.; PERLICH, C.; STITELMAN, O. Leakage in data mining. ACM Transactions on Knowledge
  Discovery from Data, 6(4), 1–21, 2012.
- EFRON, B. Bootstrap methods: another look at the jackknife. The Annals of Statistics, 7(1), 1–26, 1979.
- BATES, S.; HASTIE, T.; TIBSHIRANI, R. Cross-validation: what does it estimate and how well does it do it?
  Journal of the American Statistical Association, 119(546), 1434–1445, 2024.
- WILSON, E. B. Probable inference, the law of succession, and statistical inference. Journal of the American
  Statistical Association, 22(158), 209–212, 1927.
- scikit-learn 1.9.1, as ferramentas de referência e o dataset público.

Onde e quando cada entrada foi conferida está nas [referências de estudo por conta própria](../../../docs/references/self-study.md).
