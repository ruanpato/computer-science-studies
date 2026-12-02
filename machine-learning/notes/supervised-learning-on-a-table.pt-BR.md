[English](supervised-learning-on-a-table.md) · **Português**

# Aprendizado supervisionado numa tabela

Uma tabela de exemplos com o resultado conhecido, e outra sem ele: aprender com a primeira, prever a
segunda. A maior parte do trabalho não está no modelo, mas em volta dele: transformar colunas brutas em
atributos, preencher o que está vazio e medir o resultado com honestidade, em dados que nem o modelo nem nada
antes dele viu. Este texto segue esses passos numa lista de passageiros, com os dezesseis passageiros
escritos à mão do Gravy Boat como exemplo do começo ao fim.

**Antes de ler:** o que é um classificador e como a regressão logística prevê uma probabilidade (veja
[regressão logística e Naive Bayes](../../self-study/notes/logistic-regression-and-naive-bayes.pt-BR.md)), e
o que é uma mediana.
**Neste repositório:** a [competição Titanic do Kaggle](../titanic-competition/README.pt-BR.md), de cujo
código vem cada exemplo abaixo.

## A tarefa e as suas linhas de base

Cada linha é um passageiro $x$ com colunas como classe, nome, sexo, idade e tarifa, e um resultado
$`y \in \{0, 1\}`$. Um classificador $f$ prevê $\hat y = f(x)$; a sua **acurácia** em $n$ passageiros é a fração
que ele acerta:

$$
\text{acurácia} = \frac{1}{n} \sum_{i=1}^{n} [\hat y_i = y_i]
$$

Um número sozinho diz pouco. Duas **linhas de base** o enquadram: a **classe majoritária**, que prevê para
todos o resultado mais comum, e uma **regra de uma coluna**, que prevê para cada valor de uma coluna o
resultado mais comum entre as linhas de treino com esse valor.

### Exemplo resolvido

Dos dezesseis passageiros de [gravy-boat.csv](../titanic-competition/samples/gravy-boat.csv), nove
sobreviveram. A classe majoritária prevê "sobreviveu" para todos e acerta $9/16 = 56{,}25$% das vezes. Por
sexo, as oito mulheres sobreviveram e um dos oito homens também (Master Puddingham), então a regra por sexo
prevê "sobreviveu" para as mulheres e "não" para os homens, e acerta $15/16 = 93{,}75$% nessas linhas. Um
modelo só vale a sua complexidade pelo que acrescenta a elas.

### No código

`GroupMajority`, em [models.py](../titanic-competition/titanic/models.py), é a regra de uma coluna; o modelo
`majority` é o `DummyClassifier(strategy="most_frequent")` do scikit-learn.

## Atributos, e o que se aprende dos dados

Colunas brutas raramente são o que um modelo deve ler. Um nome é único do seu passageiro, mas o pronome de
tratamento nele ("Mr", "Miss", "Master") diz o sexo e, mais ou menos, a idade; duas contagens de parentes
somam um tamanho de família; um número de cabine dá um convés. Alguns campos estão vazios e precisam ser
preenchidos. Cada passo desses é uma função da linha, só que alguns dependem dos dados: a idade dada a um
passageiro que não tem uma é uma mediana **aprendida** de outros passageiros.

### Como funciona

`FeatureBuilder`, em [features.py](../titanic-competition/titanic/features.py), é um transformador do
scikit-learn:

1. `fit` lê as linhas de treino e aprende a idade mediana de cada título, a tarifa mediana de cada classe e o
   porto mais comum.
2. `transform` deriva, para qualquer linha, o título (entre a vírgula depois do sobrenome e o ponto seguinte,
   agrupado em Mr, Mrs, Miss, Master e Rare), o tamanho da família $`1 + \text{irmãos e cônjuges} +
   \text{pais e filhos}`$ e o seu tipo (sozinho, 2 a 4, 5 ou mais), o convés (a letra da primeira cabine),
   $\log(1 + \text{tarifa})$ e marcas para idade vazia e cabine conhecida, e preenche os campos vazios com o
   que o `fit` aprendeu, e só com isso.
3. `make_encoder` escala cada número para $z = (x - \mu)/\sigma$, com $\mu$ e $\sigma$ aprendidos no `fit`,
   e transforma cada categoria em colunas one-hot: a classe "1" vira $(1, 0, 0)$ sobre as classes 1, 2, 3; uma
   categoria que o `fit` não viu vira só zeros.

### Exemplo resolvido

Ajustado nos dezesseis passageiros, o `FeatureBuilder` aprende as idades medianas Master 4 (de 0,83, 4 e 8),
Miss 21,5 (de 24 e 19; a idade de Miss Fizzwick está vazia), Mr 26, Mrs 38 e Rare 55, a tarifa mediana da
terceira classe, 12,37 (entre 9,5 e 15,24), e o porto mais comum, S. Miss Fizzwick então recebe idade 21,5
com `age_missing` 1; o capitão Gubbins, que não pagou nada que esteja registrado, recebe
$\log(1 + 12{,}37) \approx 2{,}59$; os Puddleford, três irmãos e dois pais a bordo, são uma família de seis,
do tipo grande; e a cabine "C23 C25" dos Pennyfeather é o convés C. `python -m titanic features` mostra a
tabela inteira.

## Vazamento

Uma medida é honesta quando os passageiros em que ela é feita não tiveram parte em ajustar nada.
**Vazamento** é quando tiveram: uma mediana, uma média para a escala ou uma lista de categorias calculada
sobre todas as linhas, antes de dividir os dados, leva informação das linhas de validação para o treino. O
remédio é pôr cada passo que aprende num único `Pipeline` e entregar à validação cruzada o pipeline, não a
sua saída; ela então ajusta tudo de novo em cada parte de treino.

### Exemplo resolvido

Divida os dezesseis passageiros em quatro folds estratificados (semente 67, abaixo). Quando o fold dos
passageiros 3, 7, 8 e 14 fica de fora, as linhas de treino têm uma só Miss com idade, Ms Tumbleweed, 19, e o
pipeline preenche a idade de Miss Fizzwick com 19. Um preenchimento ajustado nas dezesseis linhas usaria
21,5, a mediana de Tumbleweed e de Mlle Quibble, que está ela mesma no fold de fora. Em dezesseis linhas a
diferença é pequena; com muitos passos que aprendem, ou com o resultado usado para construir um atributo, é
isso que faz um score bom demais para ser verdade.

## Validação cruzada k-fold estratificada

Uma única divisão em treino e validação dá um número que depende de quais passageiros caíram onde. A
**validação cruzada k-fold** usa cada passageiro na validação exatamente uma vez.

### Como funciona

1. Embaralhar as linhas com uma semente fixa e cortá-las em $k$ folds de tamanho quase igual.
   **Estratificada**: cortar cada classe separadamente, para que cada fold mantenha a fração de
   sobreviventes da lista inteira.
2. Para cada fold $j$, ajustar o pipeline nos outros $k - 1$ folds e medir a sua acurácia $a_j$ no fold $j$.
3. Relatar a média $\bar a = \frac{1}{k}\sum_j a_j$ e a dispersão dos $a_j$.
4. **Repetida**: fazer tudo $r$ vezes com outros embaralhamentos e tirar a média das $kr$ acurácias, para que
   um corte de sorte pese menos.

```mermaid
flowchart LR
    D[16 passageiros, 9 sobreviveram] --> F1[fold 1: 1, 5, 9, 12]
    D --> F2[fold 2: 2, 11, 15, 16]
    D --> F3[fold 3: 4, 6, 10, 13]
    D --> F4[fold 4: 3, 7, 8, 14]
    F1 & F2 & F3 --> M4[ajuste] --> S4[score no fold 4]
```

### Exemplo resolvido

Com $k = 4$ e semente 67, o `StratifiedKFold` do scikit-learn corta os dezesseis passageiros nos quatro
folds do diagrama, com 2, 2, 2 e 3 sobreviventes: os nove sobreviventes e os outros sete se espalham, cada
grupo, tão igualmente quanto quatro folds permitem. A regra por sexo, ajustada em três folds de cada vez,
acerta 1; 0,75; 1 e 1: no fold 2 ela erra Master Puddingham, um menino que sobreviveu. A média é 0,9375.

### Custo

$kr$ ajustes do pipeline inteiro. Nos 891 passageiros da competição, 5 folds repetidos 5 vezes levam de uma
fração de segundo (regressão logística) a uns sete segundos (uma floresta de 300 árvores).

### O que a dispersão diz

Os $a_j$ não são independentes: quaisquer duas partes de treino dividem a maioria dos seus passageiros. O
desvio padrão deles mostra quanto um corte pode mexer no score, mas $s/\sqrt{kr}$ não é o erro de $\bar a$,
e dois modelos cujas médias diferem menos que uma dispersão não são separados por esses folds. Na
competição, os quatro melhores modelos ficam a 0,6 ponto uns dos outros, com uma dispersão de uns 3 pontos.

## Os modelos comparados

Todos os modelos leem os mesmos atributos codificados:

- **regressão logística**: $P(y = 1 \mid x) = \sigma(w^\top x + b)$, com penalidade L2 sobre $w$; linear nos
  atributos, então uma família de seis só é tratada por `family_size` e `family`.
- **k vizinhos mais próximos**: a maioria entre os $k$ passageiros de treino mais próximos, pela distância
  euclidiana nos atributos escalados; a escala decide o que é "próximo".
- **máquina de vetores de suporte** com kernel RBF: uma fronteira de margem máxima no espaço do kernel
  $K(x, x') = \exp(-\gamma \lVert x - x' \rVert^2)$.
- **árvore de decisão**: perguntas sobre um atributo de cada vez, escolhidas para deixar os grupos mais puros,
  com profundidade até 5.
- **floresta aleatória**: muitas árvores, cada uma crescida numa amostra bootstrap dos passageiros e
  escolhendo entre um subconjunto aleatório de atributos em cada divisão; a floresta vota.
- **gradient boosting**: árvores somadas uma a uma, cada uma ajustada ao gradiente da perda da soma das
  árvores até ali, multiplicada por uma taxa de aprendizado.

## Escolher ajustes sem se enganar

Um modelo tem ajustes (a profundidade das árvores, a penalidade $C$). Uma **busca aleatória** experimenta $B$
ajustes sorteados de distribuições dadas, o **orçamento**, e fica com o que tem o melhor score na validação
cruzada. Esse melhor score é otimista: entre $B$ estimativas com ruído, a maior tende a ser uma das que
tiveram sorte. A **validação cruzada aninhada** mede o procedimento inteiro: em cada fold externo, a busca
roda só na parte de treino externa (com os seus próprios folds internos), e o ajuste que ela escolhe é medido
uma vez no fold de validação externo.

```mermaid
flowchart TB
    O[fold externo j de fora] --> I[busca no resto: B ajustes x k-fold interno]
    I --> P[melhor ajuste, reajustado no resto]
    P --> E[score no fold j]
```

Na competição (`python -m titanic tune`), o gradient boosting acerta 0,8306 com o ajuste padrão; o melhor de
20 ajustes acerta 0,8328 nos folds que o escolheram, e a estimativa aninhada é 0,8316. A busca ganha menos que
a dispersão dos folds.

## Ler uma curva de aprendizado

Uma **curva de aprendizado** traça a acurácia de treino e a de validação conforme a parte de treino cresce.
Uma diferença grande que se fecha quando se acrescentam linhas diz que o modelo ganharia com mais dados; duas
curvas que se encontram embaixo dizem que ele é simples demais. Para o gradient boosting na competição, a
diferença cai de 24 pontos com 71 passageiros para 8 com 712, enquanto a validação ainda sobe: mais
passageiros provavelmente ajudariam, e não há mais.

## Importância por permutação

Quanto um modelo depende de uma coluna? Embaralhe essa coluna entre os passageiros de um fold de validação,
quebrando a sua ligação com o resultado, e meça a queda da acurácia:

$$
I_c = a - \frac{1}{R}\sum_{r=1}^{R} a_{c,r}
$$

em que $a$ é a acurácia no fold e $a_{c,r}$ a acurácia depois do $r$-ésimo embaralhamento da coluna $c$.
Uma coluna que o modelo nunca lê, como o bilhete aqui, tem $I_c = 0$ exatamente. Duas colunas que carregam a
mesma informação a dividem: na competição, embaralhar o nome custa 17 pontos ao gradient boosting, porque o
título sai dele, mas embaralhar o sexo custa só 2,5, porque o título ainda separa Mr de Mrs.

## Erros comuns

- Preencher, escalar ou codificar a tabela inteira antes da validação cruzada; o score então inclui
  vazamento. Ponha cada passo no pipeline.
- Relatar o melhor score de uma busca como o score do modelo; use uma estimativa aninhada.
- Ler como classificação a ordem de modelos cujas médias diferem menos que a dispersão dos folds.
- Construir atributos com as listas de treino e de teste juntas (contagens de bilhetes repetidos, por
  exemplo): a lista de teste então molda o treino.
- Tomar uma importância por permutação pequena como "não usada": uma coluna correlacionada pode estar
  carregando a mesma informação.

## Confira o que aprendeu

1. Por que a regra por sexo acerta, entre os homens, exatamente o que a classe majoritária acerta?
2. No exemplo de vazamento, quais passageiros decidem a idade preenchida de Miss Fizzwick quando o fold 1 fica
   de fora? Confira com `FeatureBuilder().fit` nos outros três folds.
3. Com $k = n$ (deixar um de fora), quais são os valores possíveis de cada $a_j$, e por que o desvio padrão
   deles não serve aqui?
4. Rode `python -m titanic tune --model svm --budget 5` no Gravy Boat (`--synthetic`) e compare o score
   interno com o aninhado.

## Referências

- HASTIE, T.; TIBSHIRANI, R.; FRIEDMAN, J. The Elements of Statistical Learning. 2. ed. Springer, 2009.
  Capítulo 7, Model Assessment and Selection, para a validação cruzada e como não vazar nela; capítulos 10, 15
  e 12 para boosting, florestas aleatórias e máquinas de vetores de suporte.
- JAMES, G.; WITTEN, D.; HASTIE, T.; TIBSHIRANI, R. An Introduction to Statistical Learning. 2. ed.
  Springer, 2021. Capítulo 5, Resampling Methods, para a validação cruzada k-fold, num nível introdutório.
- VARMA, S.; SIMON, R. Bias in error estimation when using cross-validation for model selection. BMC
  Bioinformatics, 7, 2006. Por que o melhor score de uma busca é otimista, e a validação cruzada aninhada.
- BREIMAN, L. Random Forests. Machine Learning, 45(1), 2001. Florestas aleatórias e a medida de importância
  por permutação.
- FRIEDMAN, J. H. Greedy function approximation: a gradient boosting machine. The Annals of Statistics,
  29(5), 2001.
- CORTES, C.; VAPNIK, V. Support-vector networks. Machine Learning, 20(3), 1995.
- COVER, T.; HART, P. Nearest neighbor pattern classification. IEEE Transactions on Information Theory,
  13(1), 1967.
- scikit-learn 1.9: Cross-validation, Tuning the hyper-parameters of an estimator, Pipelines and composite
  estimators, Permutation feature importance.

Os ISBNs, DOIs e links estão nas [referências de aprendizado de máquina](../../docs/references/machine-learning.md).
