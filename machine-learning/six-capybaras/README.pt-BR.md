[English](README.md) · **Português**

# Seis capivaras por todos os modelos

Os exemplos resolvidos dos textos sobre aprendizado [supervisionado](../notes/supervised-learning.pt-BR.md) e
[não supervisionado](../notes/unsupervised-learning.pt-BR.md), calculados pelas implementações deste
repositório. Uma tabela de seis capivaras, pequena o bastante para conferir à mão, passa por regressão,
classificação, árvores, grupos e componentes, e seis cartas sobre cachorros e árvores passam pelos modelos de
tópicos.

| | |
|---|---|
| Área | [Aprendizado de máquina](../README.pt-BR.md) |
| Linguagem e ferramentas | Python 3.12 ou mais novo com NumPy; os trabalhos ligados em "O mapa"; scikit-learn para boosting, a NMF e a LDA variacional, que o repositório não escreve do zero; ruff; unittest |
| Roda em | `python` |

## O que pede

Textos que expliquem os algoritmos e as fórmulas da área de aprendizado de máquina e liguem cada um ao código
que o mostra, e um jeito de saber que o texto e o código concordam.

- um texto sobre aprendizado supervisionado: regressão, classificação, perdas, sobreajuste, regularização e
  métricas;
- um texto sobre aprendizado não supervisionado: grupos, redução de dimensionalidade e modelos de tópicos;
- cada fórmula explicada onde é usada, e cada conceito ligado à sua implementação;
- diagramas do caminho dos dados a um modelo validado;
- cada número, link e comando dos textos conferido por um teste.

## O mapa

Onde cada algoritmo é explicado desde o começo, e onde está o seu código. Os textos deste trabalho os comparam;
a última coluna diz quando cada um é uma boa primeira tentativa.

| Algoritmo | Dedução | Implementação | Use quando |
|---|---|---|---|
| mínimos quadrados, Ridge, Lasso | [Regressão linear de três jeitos](../../self-study/notes/linear-regression.pt-BR.md) | [linear-regression](../../self-study/machine-learning/linear-regression/README.pt-BR.md) | há um número a prever, e o efeito de cada variável a ler |
| regressão logística, Naive Bayes, métricas, calibração | [Regressão logística e Naive Bayes](../../self-study/notes/logistic-regression-and-naive-bayes.pt-BR.md) | [logistic-and-naive-bayes](../../self-study/machine-learning/logistic-and-naive-bayes/README.pt-BR.md) | há uma classe a prever, com uma probabilidade |
| vizinhos mais próximos, árvores, florestas aleatórias | [Vizinhos, árvores e florestas](../../self-study/notes/neighbours-trees-and-forests.pt-BR.md) | [trees-and-forests](../../self-study/machine-learning/trees-and-forests/README.pt-BR.md) | há poucas dimensões, ou uma tabela de colunas variadas |
| máquina de vetores de suporte, kernels | [Máquinas de vetores de suporte e kernels](../../self-study/notes/support-vector-machines.pt-BR.md) | [support-vector-machines](../../self-study/machine-learning/support-vector-machines/README.pt-BR.md) | há fronteiras que se curvam, e até alguns milhares de amostras |
| boosting | [Aprendizado supervisionado](../notes/supervised-learning.pt-BR.md#florestas-e-boosting-muitas-árvores), em resumo | scikit-learn, na [competição do Titanic](../titanic-competition/README.pt-BR.md) | há uma tabela, e tempo para ajustar |
| validação cruzada, viés e variância | [Validação de modelos](../../self-study/notes/model-validation.pt-BR.md) | [model-validation](../../self-study/machine-learning/model-validation/README.pt-BR.md) | sempre |
| k-means, misturas de gaussianas, componentes principais | [Grupos, componentes e misturas](../../self-study/notes/clusters-components-and-mixtures.pt-BR.md) | [clustering-and-mixtures](../../self-study/machine-learning/clustering-and-mixtures/README.pt-BR.md) | não há respostas: grupos, ou menos dimensões |
| análise semântica latente, NMF, LDA | [Aprendizado não supervisionado](../notes/unsupervised-learning.pt-BR.md#tópicos) | a SVD de [clustering-and-mixtures](../../self-study/machine-learning/clustering-and-mixtures/README.pt-BR.md), o amostrador de Gibbs de [covid-news-topics](../covid-news-topics/README.pt-BR.md), e scikit-learn | há uma coleção de textos |
| variáveis, linhas de base, vazamentos, busca aninhada | [Aprendizado supervisionado numa tabela](../notes/supervised-learning-on-a-table.pt-BR.md) | [titanic-competition](../titanic-competition/README.pt-BR.md) | os dados são reais |
| tokens, lemas, vocabulário | [Pré-processamento de texto](../notes/text-preprocessing.pt-BR.md) | [covid-news-preprocessing](../covid-news-preprocessing/README.pt-BR.md) | antes de qualquer modelo de texto |

## Como rodar

### Em container

Da raiz do repositório (o [guia de execução](../../docs/running.pt-BR.md) cobre a preparação da primeira vez):

```sh
./run machine-learning/six-capybaras test           # ruff e os 52 testes
./run machine-learning/six-capybaras run            # todos os exemplos
./run machine-learning/six-capybaras run degrees    # um deles, ou vários nomes
./run machine-learning/six-capybaras demo           # todos os exemplos, e oito verificações
./run machine-learning/six-capybaras shell          # um shell na imagem python
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. Os exemplos são `herd`, `losses`, `line`,
`degrees`, `shrinkage`, `probabilities`, `thresholds`, `cuts`, `classifiers`, `boosting`, `groups`,
`components`, `topics` e `sampler`. A saída não tem cores.

### Nativo

O trabalho importa os pacotes de outros seis trabalhos pelo lugar deles no repositório, então precisa do clone
inteiro, e de nada no `PYTHONPATH`.

| Sistema | Requisitos | Comandos, nesta pasta |
|---|---|---|
| Linux | Python 3.12 ou mais novo; `pip install numpy scikit-learn`; ruff para conferir o formato e o lint | `python3 -m capybaras demo`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | os mesmos | os mesmos |
| Windows | os mesmos, no PowerShell | `python -m capybaras demo`, `python -m unittest discover -s tests -v` |

Tudo foi rodado só no container (Python 3.14.10, NumPy 2.5.5, scikit-learn 1.9.1, ruff 0.17.6); os comandos
nativos não foram testados no Linux, no macOS nem no Windows.

### Exemplo

```text
$ ./run machine-learning/six-capybaras run degrees classifiers
== degrees: Polynomials: the training error falls, the error held out does not
   degree  MSE, training  MSE, held out  slices at 0 h  at 7 h
   0               3.583          5.160            4.5     4.5
   1               0.667          1.567            1.0     8.0
   2               0.595          4.040            2.0     9.0
   3               0.225          5.911            6.7     4.3
   4               0.130         68.600           12.7    10.3
   5               0.000              -          -13.0    36.0

== classifiers: Right on the six, and right when held out
   classifier           right, training  right, held out
   majority                       0.667            0.667
   logistic regression            0.667            0.500
   Naive Bayes                    0.667            0.500
   1 neighbour                    1.000            0.500
   3 neighbours                   0.667            0.500
   tree                           1.000            0.500
```

O bando é inventado: horas de sol, fatias de melancia comidas depois, e quem dormiu no carrinho de mão da Lagoa
do Cochilo. Os números foram escolhidos para a reta ser exatamente $y = x + 1$.

## Conceitos

- **Um só esqueleto.** Todo modelo supervisionado minimiza uma perda média mais uma penalidade,
  $`\frac1n\sum_i \ell(y_i, f_\theta(x_i)) + \lambda\,\Omega(\theta)`$. As perdas vêm de verossimilhanças, e as
  penalidades de prioris.
- **O erro de treino não é um resultado.** O polinômio de grau 5 não erra nada nas seis capivaras, e prevê $-13$
  fatias sem sol.
- **As medidas respondem a perguntas.** A acurácia precisa da classe majoritária ao lado, o limiar segue dos
  custos, e a precisão depende de quão raros são os positivos.
- **Uma tabela como o produto de duas.** k-means, misturas, componentes, NMF e LDA descrevem $X$ por $ZW$, e
  diferem no que $Z$ e $W$ podem ser.

A explicação completa está em [Aprendizado supervisionado](../notes/supervised-learning.pt-BR.md) e
[Aprendizado não supervisionado](../notes/unsupervised-learning.pt-BR.md).

## Testes

`tests/run-tests.sh` faz três verificações: `ruff format --check`, `ruff check` com as regras do `ruff.toml`, e
os 52 testes de `tests/` com unittest:

- `test_examples.py`: os exemplos contra contas feitas no teste, em frações onde há algumas: as fórmulas do
  Ridge e do Lasso, que o scikit-learn confirma, os ganhos da árvore, a regra de Bayes para Dalva, os pares da
  ROC, os custos de um limiar, uma rodada de boosting, o k-means, a equação das duas variâncias, as atualizações
  da NMF, e o passo de Gibbs contra a própria posterior;
- `test_notes.py`: cada número das tabelas e da maioria dos exemplos resolvidos dos dois textos, nas duas
  línguas; cada link e a sua âncora, com a língua a que leva; cada função que um texto diz estar num arquivo;
  cada comando; e que as duas línguas têm os mesmos títulos, tabelas e fórmulas;
- `test_cli.py`: os exemplos pelo nome, um nome desconhecido, e a demonstração.

```sh
./run machine-learning/six-capybaras test
```

## Limitações

- Seis amostras mostram como um modelo calcula, e não se ele é bom. Os outros trabalhos têm as comparações de
  verdade.
- Nada é implementado aqui. O boosting, a NMF e a LDA variacional são os do scikit-learn, e a máquina de vetores
  de suporte não tem exemplo.
- Os testes dos textos conferem números, links e nomes; se a explicação está certa, quem diz é um leitor.
- Os links para páginas da web não são seguidos, porque os containers não têm rede.
- Os últimos algarismos dos ajustes iterativos podem mudar com outra versão de uma biblioteca. Os textos mostram
  duas ou três casas.

## Além do enunciado

- **O mapa** dos algoritmos, com a dedução, o código e quando usar cada um: acima, e com os detalhes nos dois
  textos.
- **Os textos como um teste**: `test_notes.py`.
- **Cada exemplo como um comando**: `run NOME`.

## Referências

- HASTIE, T.; TIBSHIRANI, R.; FRIEDMAN, J. The Elements of Statistical Learning. 2. ed. Springer, 2009.
- BISHOP, C. M. Pattern Recognition and Machine Learning. Springer, 2006.
- GRIFFITHS, T. L.; STEYVERS, M. Finding scientific topics. Proceedings of the National Academy of Sciences,
  101(suppl. 1), 5228–5235, 2004.
- LEE, D. D.; SEUNG, H. S. Learning the parts of objects by non-negative matrix factorization. Nature, 401,
  788–791, 1999.
- scikit-learn 1.9.1, para boosting, NMF e LDA.

Onde e quando cada referência foi conferida está nas
[referências de aprendizado de máquina](../../docs/references/machine-learning.md), com as outras que os dois
textos citam.
