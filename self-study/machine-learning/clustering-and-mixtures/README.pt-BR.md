[English](README.md) · **Português**

# k-means, PCA e misturas de gaussianas

Aprender sem rótulos, do zero com o NumPy: o k-means com o começo cuidadoso e os critérios para o número de grupos, as
componentes principais por dois caminhos, e misturas de gaussianas aprendidas por maximização da expectativa. Abelhas de
cinco colmeias, meias que o vento levou de três varais e uma neblina onde não há nada para achar mostram o que cada
método vê, e 1.797 dígitos manuscritos mostram o que eles acham quando ninguém diz qual dígito é qual.

| | |
|---|---|
| Área | [Estudo por conta própria](../../README.pt-BR.md), [aprendizado de máquina clássico](../README.pt-BR.md) |
| Linguagem e ferramentas | Python 3.12 ou mais novo com o NumPy; o scikit-learn como referência e para o dataset público; o matplotlib para os gráficos e as animações; ruff; unittest |
| Roda em | `python` |

O Python deixa este trabalho ao lado das peças com que é feito: as fatorações de Cholesky e QR e o método da potência da
[álgebra linear](../../../mathematics-for-computing/linear-algebra/README.pt-BR.md) deste repositório, as distâncias de
[k-NN, árvores e florestas](../trees-and-forests/README.pt-BR.md), os dígitos de
[regressão logística e Naive Bayes](../logistic-and-naive-bayes/README.pt-BR.md), e o forward-backward dos
[modelos ocultos de Markov](../../bayesian-and-stochastic/hidden-markov-models/README.pt-BR.md).

## O que pede

Um estudo de três métodos que aprendem sem rótulos:

- o k-means com o começo k-means++, e o cotovelo e a silhueta para escolher o número de grupos;
- a análise de componentes principais pela matriz de covariância e pela decomposição em valores singulares, com a
  variância explicada;
- a maximização da expectativa para misturas de gaussianas, seguindo a log-verossimilhança, que nunca pode cair;
- os três comparados com o scikit-learn nos mesmos dados;
- desenhos dos grupos, das componentes principais e dos contornos de uma mistura;
- as atualizações do EM deduzidas com fórmulas, e a relação delas com os estudos bayesianos deste repositório.

## Como rodar

### Num contêiner

Da raiz do repositório (veja o [guia de execução](../../../docs/running.pt-BR.md) para a primeira configuração):

```sh
./run self-study/machine-learning/clustering-and-mixtures test                      # ruff e os 66 testes
./run self-study/machine-learning/clustering-and-mixtures run datasets              # um dataset público e três inventados
./run self-study/machine-learning/clustering-and-mixtures run kmeans                # grupos desenhados com letras
./run self-study/machine-learning/clustering-and-mixtures run starts                # k-means++ ao lado de começos ao acaso
./run self-study/machine-learning/clustering-and-mixtures run choose --dataset fog  # cotovelo, silhueta e BIC
./run self-study/machine-learning/clustering-and-mixtures run pca                   # componentes por dois caminhos, e um dígito
./run self-study/machine-learning/clustering-and-mixtures run em                    # uma mistura, ao lado da verdadeira
./run self-study/machine-learning/clustering-and-mixtures run watch --model kmeans  # as iterações como um filme de letras
./run self-study/machine-learning/clustering-and-mixtures run hmm                   # a mistura como modelo oculto de Markov
./run self-study/machine-learning/clustering-and-mixtures run digits                # os dígitos sem os rótulos
./run self-study/machine-learning/clustering-and-mixtures run compare               # cada algoritmo contra o do scikit-learn
./run self-study/machine-learning/clustering-and-mixtures run plot                  # quatro gráficos e duas animações em build/plots
./run self-study/machine-learning/clustering-and-mixtures demo                      # oito cenas, cada uma conferida
./run self-study/machine-learning/clustering-and-mixtures shell                     # um shell na imagem python
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. A maioria dos comandos aceita `--dataset`, `--k` e
`--seed`, e a mesma semente dá os mesmos números; `--no-color` (antes do comando) ou a variável `NO_COLOR` desliga as
cores, e então o `watch` imprime alguns desenhos um abaixo do outro. `python -m clusters <comando> --help` lista as
outras opções.

### Nativamente

| Sistema | Requisitos | Comandos, desta pasta |
|---|---|---|
| Linux | Python 3.12 ou mais novo; `pip install numpy scikit-learn matplotlib`; ruff para as checagens de formato e lint | `python3 -m clusters em`, `python3 -m clusters demo`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | o mesmo | o mesmo |
| Windows | o mesmo, no PowerShell | `python -m clusters em`, `python -m clusters demo`, `python -m unittest discover -s tests -v` |

O trabalho acha sozinho os vizinhos no repositório (`clusters/siblings.py`), então precisa do clone inteiro, não só desta
pasta. O teste inteiro rodou no contêiner (Python 3.14.10, NumPy 2.5.5, scikit-learn 1.9.1, matplotlib 3.11.2, ruff
0.17.6). Nada rodou nativamente no Linux, no macOS nem no Windows.

### Exemplo

Quatrocentas meias perdidas foram achadas em Vila Sossego. De qual varal caiu cada uma, e como o vento sopra ali?
(Algumas linhas da saída foram cortadas.)

```text
$ ./run self-study/machine-learning/clustering-and-mixtures run em
socks: a mixture of 3 Gaussians with full covariances, the best of 5 starts
iteration      ln p(X)        gain
        0   -1658.0838       start
        1   -1634.7598   23.323974
        2   -1603.8479   30.911946
       10   -1517.5625   11.979362
       20   -1511.5466    0.000082
       25   -1511.5466    0.000002
smallest gain of the 25 iterations: 2.3e-06

|                 b      b    bb bbbbbbb b  bb b  c       c      |
|                      b bb bbbbBbbb b bbb   b        ccc        |
|                   bb bbbb bbbbbb b   bbbbb      ccccc c        |
|        b     b b b bbbbb  bb   b b               cc  c c       |
|            bb  bb         b  b                    cccCcc   c   |
|                 b                   a               cc cc      |
|              b  b       a aa    aa a          a   cc c cccc    |
|                a     a aaa  aaaa   aaaaa a a a    c cc  c c    |
|                    a  aa  aaaaaaa aa   aaaaa   a   c      c c  |
|               aaaa aaaaaAaaaaaaaa  aaa             c c cc cc   |

learned
component   weight            mean    deviations  correlation
A            0.490    (4.06, 2.99)    2.14, 0.71         0.69
B            0.326    (5.20, 6.19)    1.84, 0.68         0.74
C            0.185   (10.00, 4.99)    0.68, 1.52        -0.48
true
component   weight            mean    deviations  correlation
A            0.500    (4.00, 3.00)    2.13, 0.75         0.72
B            0.300    (5.00, 6.20)    1.74, 0.64         0.68
C            0.200   (10.00, 5.00)    0.71, 1.55        -0.50
```

## Dados

| Dataset | O que é | Licença | Usado para |
|---|---|---|---|
| `digits` | Optical Recognition of Handwritten Digits: 1797 dígitos como contagens de 8 por 8 | CC BY 4.0 | as componentes principais, e dez grupos sem rótulos |
| `bees` | inventado: 300 abelhas em volta de cinco colmeias, grupos redondos da mesma largura | nenhuma, feito de uma semente | o k-means, os começos dele e o número de grupos |
| `socks` | inventado: 400 meias de três varais, grupos compridos de tamanhos e direções diferentes, sorteados de uma mistura conhecida | nenhuma, feito de uma semente | as misturas, onde o k-means falha |
| `fog` | inventado: 300 pontos uniformes | nenhuma, feito de uma semente | o que os critérios dizem quando não há grupos |

O dataset público vem do UCI Machine Learning Repository e faz parte do pacote do scikit-learn, então nada é baixado. O
carregador do trabalho dos classificadores confere o SHA-256 do arquivo antes de lê-lo e recusa outro arquivo. A licença,
o checksum e a citação estão na
[lista de datasets](../../../docs/datasets.md#datasets-that-come-with-a-library). Os grupos verdadeiros são conhecidos em
todos os datasets; nenhum modelo os lê, e eles só servem para julgar.

## Resultados

- **Ao lado do scikit-learn** (`run compare`), do mesmo ponto de partida: os grupos do k-means são os mesmos, amostra por
  amostra, e a inércia concorda até $10^{-15}$; dez componentes dos dígitos concordam até $10^{-13}$ pela SVD e até
  $10^{-8}$ pelo método da potência, a menos do sinal; depois de 15 iterações do EM, a verossimilhança, os pesos, as
  médias e as covariâncias concordam até $10^{-14}$ para covariâncias cheias, diagonais e esféricas.
- **O começo importa** (`run starts`). Nas abelhas, uma descida que parte do k-means++ chega ao melhor agrupamento em
  94,5% das vezes, e uma que parte de abelhas ao acaso, em 81,5%.
- **Grupos compridos precisam de covariâncias.** Nas meias, o índice de Rand ajustado é 0,955 para a mistura e 0,423 para
  o k-means, que corta as nuvens ao meio.
- **O número de grupos** (`run choose`). Nas abelhas a silhueta e o BIC dizem 5 e o cotovelo 4; nas meias o cotovelo e o
  BIC dizem 3 e a silhueta 2. Na neblina os três dizem 4, e a verdade é nenhum: os critérios escolhem entre
  agrupamentos, e nenhum deles pergunta se há grupos.
- **Os dígitos sem rótulos** (`run digits`). Dez grupos do k-means têm índice de Rand 0,663 nos 64 pixels e 0,672 em 20
  componentes principais; uma mistura nessas 20 componentes chega a 0,748, e em 83,7% das amostras o dígito é o mais
  comum do grupo. O 1 fica dividido em três grupos, e o 3 e o 9 dividem um.

## Conceitos

- **k-means.** Repita: cada amostra no centro mais próximo, cada centro na média das suas amostras. Nenhum dos passos
  aumenta a inércia $\sum \lVert x_i - \mu_{z_i} \rVert^2$, então ele para, num mínimo local. $O(nkd)$ por iteração.
- **k-means++.** Sorteie cada centro inicial com probabilidade proporcional ao quadrado da distância aos já sorteados.
- **Silhueta.** $s = (b - a)/\max(a, b)$, com $a$ a distância média ao próprio grupo e $b$ ao outro mais próximo.
- **Componentes principais.** Os autovetores da matriz de covariância, por autovalor decrescente, ou os vetores
  singulares à direita dos dados centrados, com $\lambda_j = \sigma_j^2 / (n - 1)$. A SVD não eleva os números ao
  quadrado, então guarda os pequenos.
- **EM para uma mistura.** E: $r_{ik} \propto \pi_k \mathcal N(x_i \mid \mu_k, \Sigma_k)$, a posteriori da componente pela
  regra de Bayes. M: pesos, médias e covariâncias com cada amostra contada pelo seu $r_{ik}$. A log-verossimilhança nunca
  cai.
- **BIC.** $-2 \ln p(X) + q \ln n$ para $q$ parâmetros livres; o menor ganha.
- **Dois parentes.** Com esferas iguais de variância que tende a zero, o EM é o k-means. Com uma componente que depende da
  anterior, a mistura é um modelo oculto de Markov, e com linhas iguais na matriz de transição ele volta a ser a mistura.

A explicação completa, com a dedução do EM e exemplos resolvidos, está em
[grupos, componentes e misturas](../../notes/clusters-components-and-mixtures.pt-BR.md).

## Testes

`tests/run-tests.sh` roda três checagens: `ruff format --check`, `ruff check` com as regras de `ruff.toml`, e os 66
testes de `tests/` com o unittest, cada um com o nome do que mostra, em cerca de um minuto:

- `test_kmeans.py`: uma descida à mão; 200 aleatórias em que a inércia nunca sobe; todos os agrupamentos de seis
  caracóis; as chances do k-means++; uma silhueta, um cotovelo e um índice de Rand à mão; a neblina;
- `test_pca.py`: a SVD em matrizes à mão, aleatórias, sem posto completo, e onde elevar ao quadrado perde a resposta; as
  componentes à mão e pelos dois caminhos; o que se descarta é o que se perde;
- `test_mixture.py`: densidades e uma iteração à mão; o passo M contra 200 vizinhos; 60 começos cuja verossimilhança nunca
  cai; os varais verdadeiros encontrados; um colapso; o k-means como limite, e o modelo oculto de Markov;
- `test_reference.py`: k-means, PCA, EM em várias iterações, as silhuetas e o índice de Rand iguais aos do scikit-learn;
- `test_cli.py`: cada comando, o filme com e sem terminal, as mensagens para pedidos errados, a demo, os gráficos e as
  animações.

```sh
./run self-study/machine-learning/clustering-and-mixtures test
```

## Limitações

- O k-means usa só o quadrado da distância euclidiana. Não há versões por medianas, por partes dos dados nem com a
  desigualdade triangular para poupar distâncias.
- O EM e o k-means terminam num ótimo local. Os recomeços deixam um ruim menos provável, e não o excluem: nos dígitos, uma
  de 100 descidas que partem do k-means++ chegou à menor inércia que alguma delas achou.
- A verossimilhança de uma mistura com covariâncias livres não tem máximo. A crista que impede um colapso é uma escolha
  (um milionésimo da variância média), e perto do fim ela pode fazer a verossimilhança cair por mais ou menos isso.
- Os três critérios para o número de grupos nunca respondem "nenhum".
- O método da potência só separa duas componentes tão depressa quanto as variâncias delas diferem. Com variâncias iguais
  os eixos são arbitrários, e o método pode não convergir; a SVD não tem esse problema.
- A SVD de Jacobi visita todos os pares de colunas em Python: cerca de um segundo para 64 variáveis, e o tempo cresce com
  o cubo do número delas.
- Uma mistura de covariâncias cheias precisa de muitas amostras por componente. Em 40 componentes dos dígitos ela é pior
  que em 20.
- Os desenhos de letras mostram uma letra por célula, então escondem amostras onde muitas caem juntas.

## Além do pedido

- **As iterações como filme**: no terminal, cada desenho sobre o anterior, com `run watch` e `run watch --model kmeans`;
  e como `kmeans.gif` e `em.gif`, com `run plot`.
- **O número de componentes pelo BIC**, para três formas de covariância, ao lado do cotovelo e da silhueta: `run choose`,
  e `number-of-groups.svg`.
- **Uma decomposição em valores singulares do zero**, por rotações de Jacobi, que a álgebra linear do repositório não tem:
  `clusters/svd.py`.
- **As mesmas posterioris pelo forward-backward** dos modelos ocultos de Markov: `run hmm`.
- **A neblina**, para ver o que os critérios dizem sobre nada: `run choose --dataset fog`.
- **Um dígito desenhado com 2, 10 e 30 números**, em letras: `run pca`.
- **Uma demo roteirizada** de oito cenas, cada uma conferida: `demo`.

## Para outros trabalhos

```python
import sys

sys.path.insert(0, "/work/self-study/machine-learning/clustering-and-mixtures")
from clusters import PCA, GaussianMixture, KMeans

Z = PCA(10).fit(X).transform(X)  # X: um array com uma amostra por linha
KMeans(5, seed=1).fit(Z).labels_
mixture = GaussianMixture(5, "diagonal", seed=1).fit(Z)
mixture.predict_proba(Z), mixture.bic_
```

A `PCA` tem `fit` e `transform`, então pode ser um passo do `Pipeline` da
[validação de modelos](../model-validation/README.pt-BR.md), que a ajusta dentro de cada fold. As posterioris dos
[modelos ocultos de Markov](../../bayesian-and-stochastic/hidden-markov-models/README.pt-BR.md) aceitam quaisquer
densidades, e `clusters/markov.py` mostra como entregar a elas as de uma gaussiana. Os
[vetores de palavras](../../nlp/word-embeddings/README.pt-BR.md) desenham os seus mapas com a `PCA`.

## Referências

- BISHOP, C. M. Pattern Recognition and Machine Learning. Springer, 2006.
- HASTIE, T.; TIBSHIRANI, R.; FRIEDMAN, J. The Elements of Statistical Learning. 2. ed. Springer, 2009.
- LLOYD, S. Least squares quantization in PCM. IEEE Transactions on Information Theory, 28(2), 129–137, 1982.
- BAHMANI, B. et al. Scalable k-means++. Proceedings of the VLDB Endowment, 5(7), 622–633, 2012.
- ROUSSEEUW, P. J. Silhouettes: a graphical aid to the interpretation and validation of cluster analysis. Journal of
  Computational and Applied Mathematics, 20, 53–65, 1987.
- HUBERT, L.; ARABIE, P. Comparing partitions. Journal of Classification, 2(1), 193–218, 1985.
- HOTELLING, H. Analysis of a complex of statistical variables into principal components. Journal of Educational
  Psychology, 24(6), 417–441, 1933.
- ECKART, C.; YOUNG, G. The approximation of one matrix by another of lower rank. Psychometrika, 1(3), 211–218, 1936.
- HESTENES, M. R. Inversion of matrices by biorthogonalization and related results. Journal of the Society for
  Industrial and Applied Mathematics, 6(1), 51–90, 1958.
- DEMPSTER, A. P.; LAIRD, N. M.; RUBIN, D. B. Maximum likelihood from incomplete data via the EM algorithm. Journal of
  the Royal Statistical Society, Series B, 39(1), 1–22, 1977.
- SCHWARZ, G. Estimating the dimension of a model. The Annals of Statistics, 6(2), 461–464, 1978.
- scikit-learn 1.9.1, os modelos de referência e o dataset público.

Onde e quando cada entrada foi conferida está nas
[referências de estudo por conta própria](../../../docs/references/self-study.md).
