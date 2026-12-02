[English](neighbours-trees-and-forests.md) · **Português**

# Vizinhos, árvores e florestas

Três classificadores que não ajustam nenhuma equação. Os vizinhos mais próximos guardam os dados e perguntam quem
está perto; uma árvore de decisão faz uma sequência de perguntas e guarda só as perguntas; uma floresta aleatória
cria muitas árvores que erram de maneiras diferentes e deixa que elas votem. Este texto explica a entropia e a
impureza de Gini, que escolhem as perguntas, por que a média funciona, e o que a importância de uma variável diz e
não diz.

**Antes de ler:** a acurácia e a validação cruzada, e o compromisso entre viés e variância (veja
[validação de modelos e o compromisso entre viés e variância](model-validation.pt-BR.md)).
**Neste repositório:** [k-NN, árvores e florestas do zero](../machine-learning/trees-and-forests/README.pt-BR.md), de
onde vem cada exemplo abaixo. A [competição Titanic](../../machine-learning/titanic-competition/README.pt-BR.md) usa
os do scikit-learn, explicados em
[aprendizado supervisionado numa tabela](../../machine-learning/notes/supervised-learning-on-a-table.pt-BR.md).

## Os vizinhos mais próximos

Uma amostra nova provavelmente se parece com as amostras conhecidas que estão perto dela. Não há nada para ajustar:
o modelo **é** o conjunto de treino.

### Como funciona

```text
ajustar:  guardar X e y
prever:   para cada amostra nova x
              calcular a distância até cada amostra de treino
              pegar as k menores
              responder a classe com mais votos entre elas
```

Duas escolhas fazem o modelo. A primeira é a **distância**. Para $x, z \in \mathbb R^d$,

$$
d_p(x, z) = \Bigl(\sum_{j=1}^{d} |x_j - z_j|^p\Bigr)^{1/p}, \qquad p \ge 1,
$$

é a distância euclidiana para $p = 2$ e a de Manhattan para $p = 1$, e tende a $\max_j |x_j - z_j|$, a distância de
Chebyshev, quando $p$ cresce. Com $p < 1$, dois lados de um triângulo podem somar menos que o terceiro, e o nome
distância deixa de ser merecido.

A segunda é o **$k$**. Com $k = 1$ o modelo repete todos os rótulos de treino, os errados também: nenhum viés e muita
variância. Com $k = n$ ele sempre responde a classe majoritária: muito viés e nenhuma variância. Um voto também pode
pesar $1/d$, para que os vizinhos mais próximos contem mais.

As variáveis têm de estar em unidades comparáveis. Uma distância soma todas elas, e a que tem os maiores números
decide sozinha; por isso cada variável é padronizada com a média e o desvio da parte de treino.

### Exemplo resolvido

Chapéus a $0, 1, 3, 7, 8$ metros do portão; a cabra comeu os que estavam em 1 e 3. E um que está em $2{,}4$?

| $k$ | Vizinhos, do mais próximo em diante | Votos | Resposta |
|---:|---|---|---|
| 1 | 3 (a 0,6) | 1 comido | comido |
| 3 | 3, 1, 0 (a 0,6, 1,4 e 2,4) | 2 comidos, 1 ignorado | comido |
| 5 | todos | 2 comidos, 3 ignorados | ignorado |

Em 300 chapéus num pasto, dos quais 8% têm um destino sem sentido, a escolha do $k$ mostra as duas pontas. As
acurácias são as de 5 folds de 224 chapéus (`run neighbours --dataset pasture`):

| $k$ | 1 | 5 | 15 | 25 | 45 |
|---|---:|---:|---:|---:|---:|
| amostras de treino | 1,000 | 0,885 | 0,874 | 0,867 | 0,858 |
| folds reservados | 0,799 | 0,808 | 0,835 | 0,852 | 0,848 |

### Custo

Nada para ajustar, e $O(nd)$ para **cada** previsão, mais a ordenação. Todos os outros modelos deste texto são o
contrário. Em dimensão alta há um custo mais fundo: as distâncias se concentram, a amostra mais próxima e a mais
distante ficam quase à mesma distância, e "perto" deixa de querer dizer "parecido", a não ser que os dados estejam
sobre algo de menos dimensões.

### No código

[distances.py](../machine-learning/trees-and-forests/trees/distances.py) e
[knn.py](../machine-learning/trees-and-forests/trees/knn.py), que calcula as distâncias em blocos para que a memória
não cresça com o número de amostras novas.

## Impureza: quão misturado é um grupo?

Uma árvore precisa de um número que diga a que distância um grupo de amostras está de ter uma classe só. Seja $p_c$ a
fração da classe $c$ no grupo.

$$
H = -\sum_c p_c \log_2 p_c, \qquad G = 1 - \sum_c p_c^2 = \sum_c p_c (1 - p_c), \qquad E = 1 - \max_c p_c .
$$

- A **entropia** $H$ é o número de respostas de sim ou não, em média, de que o melhor código precisa para dizer a
  classe de uma amostra do grupo, em bits. O termo de uma classe que não está ali é 0.
- A **impureza de Gini** $G$ é a chance de que duas amostras sorteadas do grupo, com reposição, sejam de classes
  diferentes; ou a fração de erros de quem chuta com as frequências do grupo.
- A **taxa de erro** $E$ é a fração de erros da classe majoritária.

As três são 0 para uma classe só e máximas para frações iguais: $\log_2 K$, $1 - 1/K$ e $1 - 1/K$ para $K$ classes.

### O que um corte ganha

Um corte manda as $n$ amostras de um nó para um filho à esquerda, com $n_L$, e um à direita, com $n_R$. O seu valor é
a diminuição da impureza $I$:

```math
\Delta = I(\text{nó}) - \frac{n_L}{n}\, I(\text{esquerda}) - \frac{n_R}{n}\, I(\text{direita}) .
```

Com a entropia, $\Delta$ é o **ganho de informação**: o que a resposta à pergunta conta sobre a classe, em média. As
frações do nó são a média ponderada das frações dos filhos, e $H$, $G$ e $E$ são funções côncavas das frações, então
$\Delta \ge 0$ sempre (desigualdade de Jensen).

Por que não crescer pela taxa de erro, que é o que queremos baixar no fim? Porque ela é feita de pedaços retos. Um nó
com 4 amostras de cada classe pode ser cortado de duas maneiras:

| Corte | $\Delta E$ | $\Delta G$ | $\Delta H$ |
|---|---:|---:|---:|
| $[3, 1]$ e $[1, 3]$ | $1/2 - 1/4 = 1/4$ | $1/2 - 3/8 = 1/8$ | $1 - 0{,}811 = 0{,}189$ |
| $[2, 4]$ e $[2, 0]$ | $1/2 - 1/4 = 1/4$ | $1/2 - 1/3 = 1/6$ | $1 - 0{,}689 = 0{,}311$ |

O segundo tem um lado que já está terminado. $E$ não consegue ver isso; $G$ e $H$, que são curvas, conseguem. Entre
essas duas, a escolha raramente importa.

## Uma árvore de decisão

Uma árvore é uma sequência de perguntas "a variável $j$ é no máximo $t$?". Cada folha responde com a classe
majoritária das amostras de treino que chegam a ela, e as frações das classes ali são as suas probabilidades.

### Como funciona

```text
crescer(amostras):
    se são de uma classe só, ou poucas demais, ou o caminho é longo demais:  fazer uma folha
    para cada variável j, para cada limiar t entre dois valores vizinhos:
        calcular a diminuição da impureza
    ficar com o melhor (j, t)
    crescer(amostras com x_j <= t)
    crescer(amostras com x_j > t)
```

Ela é **gulosa**: cada pergunta é a melhor por enquanto, e nunca volta atrás. Achar a menor árvore que classifica as
amostras é NP-completo (Hyafil e Rivest, 1976), e a gulosa costuma ser boa. Ela pode ser enganada: num ou exclusivo,
em que um chapéu é comido se é velho ou molhado mas não os dois, nenhuma pergunta sozinha baixa a impureza, e a
primeira pergunta certa tem $\Delta = 0$. A árvore deste trabalho faz a pergunta mesmo assim, e a seguinte resolve
tudo.

### Exemplo resolvido

Dez chapéus, o cheiro de queijo de 0 a 9 e a largura da aba em centímetros. A cabra Jurema comeu cinco.

| Queijo | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---|---|---|---|---|---|---|---|---|---|
| Aba | 9 | 14 | 7 | 12 | 8 | 11 | 16 | 6 | 10 | 13 |
| Comido | não | não | não | não | sim | sim | não | sim | sim | sim |

A raiz tem cinco de cada: $H = 1$ bit e $G = 1/2$. A pergunta "queijo $\le 3{,}5$?" deixa $[4, 0]$ de um lado, que é
puro, e $[1, 5]$ do outro:

$$
H([1, 5]) = -\tfrac16 \log_2 \tfrac16 - \tfrac56 \log_2 \tfrac56 = 0{,}650, \qquad
\Delta H = 1 - \tfrac{6}{10} \cdot 0{,}650 = 0{,}610,
$$

$$
G([1, 5]) = 1 - \tfrac{1}{36} - \tfrac{25}{36} = \tfrac{5}{18}, \qquad
\Delta G = \tfrac12 - \tfrac{6}{10} \cdot \tfrac{5}{18} = \tfrac13 .
$$

Nenhuma outra pergunta faz melhor (`run splits` mostra todas); as segundas melhores são o queijo em 2,5 e em 6,5, com
um ganho de 0,396 bit. No lado $[1, 5]$, "aba $\le 14{,}5$?" separa o chapéu de 16 cm, que não cabe na boca dela, e a
árvore está pronta:

```mermaid
flowchart TB
    n0["cheiro de queijo #lt;= 3,5?<br>5, 5"]
    n1(["ignorado<br>4, 0"])
    n2["aba (cm) #lt;= 14,5?<br>1, 5"]
    n3(["comido<br>0, 5"])
    n4(["ignorado<br>1, 0"])
    n0 -->|sim| n1
    n0 -->|não| n2
    n2 -->|sim| n3
    n2 -->|não| n4
```

O trabalho desenhou este diagrama, em inglês: `run tree --dataset ten-hats --format mermaid`.

### O que uma árvore consegue ver, e o que não

Cada pergunta compara **uma** variável com um número, então as regiões de uma árvore são caixas com lados paralelos
aos eixos. Um círculo vira uma escada, ou uma caixa se a árvore é pequena. Por outro lado, só a ordem dos valores
importa: uma variável em outras unidades, ou o seu logaritmo, dá os mesmos grupos, e não é preciso padronizar.

Sem limites, uma árvore continua até cada folha ser pura, e então decorou todos os destinos estranhos. Os limites
(`max_depth`, `min_samples_leaf`) trocam essa variância por viés. No pasto, onde a verdade é um círculo que o autor dos
dados conhece:

| Modelo | Acerta dos seus 300 chapéus | Concorda com o círculo em |
|---|---:|---:|
| uma árvore de uma pergunta | 61,7% | 58,1% da área |
| uma árvore de profundidade 5 com folhas de 5 chapéus ou mais | 90,0% | 92,3% |
| uma árvore sem limites | 100,0% | 87,1% |
| 1 vizinho mais próximo | 100,0% | 89,9% |
| 15 vizinhos mais próximos | 90,0% | 96,2% |
| uma floresta de 100 árvores sem limites | 100,0% | 95,7% |

### Custo

Ordenar cada variável do nó uma vez e passar pelos cortes da esquerda para a direita, movendo uma amostra por vez das
contagens da direita para as da esquerda: $`O(d\,n \log n)`$ por nó em vez de $`O(d\,n^2)`$. Uma previsão custa uma
comparação por nível.

### No código

`cuts`, em [tree.py](../machine-learning/trees-and-forests/trees/tree.py), ordena as colunas e calcula todos os cortes
de uma vez com contagens acumuladas. `margin` guarda quanto o segundo melhor corte foi pior. Quando é 0 houve um
**empate**, e dois programas corretos podem escolher árvores diferentes; a comparação com o scikit-learn usa isso para
saber onde parar.

## Bagging: por que a média funciona

Uma árvore sem limites tem pouco viés e muita variância: basta trocar algumas amostras e as perguntas mudam. A média
baixa a variância. Se $B$ estimativas têm a mesma variância $\sigma^2$ e são independentes, a média delas tem
$\sigma^2 / B$. Mas elas vêm de um dataset só, então se parecem. Com uma correlação $\rho$ entre cada duas,

```math
\mathrm{Var}\Bigl(\frac1B \sum_{b=1}^{B} T_b\Bigr)
= \frac{1}{B^2}\Bigl(B \sigma^2 + B(B - 1)\,\rho\,\sigma^2\Bigr)
= \rho\,\sigma^2 + \frac{1 - \rho}{B}\,\sigma^2 .
```

Mais árvores removem o segundo termo e nunca o primeiro. Por isso uma floresta trabalha no $\rho$, com dois tipos de
acaso:

1. **Bagging** (*bootstrap aggregating*): cada árvore cresce sobre $n$ amostras sorteadas *com reposição* das $n$.
2. **Subconjuntos aleatórios das variáveis**: cada nó só pode olhar para $m$ variáveis, sorteadas para aquele nó.
   Costuma-se usar $m \approx \sqrt d$. Sem isso, uma variável forte fica no topo de todas as árvores, e elas se
   repetem.

Um $m$ menor deixa cada árvore pior ($\sigma^2$ cresce) e as árvores menos parecidas ($\rho$ cai). A resposta é a
classe com a maior probabilidade média. Acrescentar árvores não causa sobreajuste: a média só se assenta.

### Exemplo resolvido

Florestas de 100 árvores sobre 1.347 dígitos manuscritos de 64 pixels, medidas em outros 450
(`run forest --dataset digits`):

| Pixels por nó | Uma árvore, em média | Duas árvores dão a mesma resposta | A floresta |
|---:|---:|---:|---:|
| 1 | 0,646 | 0,483 | 0,969 |
| 8 ($\sqrt{64}$) | 0,769 | 0,650 | **0,971** |
| 21 | 0,804 | 0,702 | **0,971** |
| 42 | 0,817 | 0,731 | 0,964 |
| 64 (só o bagging) | 0,823 | 0,755 | 0,949 |

As melhores árvores isoladas estão na última linha, e a melhor floresta não. Com um pixel por nó, uma árvore erra uma
vez em três, duas árvores concordam menos da metade das vezes, e cem delas juntas acertam 97%.

### Fora da amostra (out of bag)

Uma amostra escapa de todos os $n$ sorteios de uma árvore com probabilidade

$$
\Bigl(1 - \frac1n\Bigr)^n \to e^{-1} \approx 0{,}368 .
$$

Então cada árvore tem cerca de 37% das amostras que nunca viu, e cada amostra tem cerca de 37% das árvores para
julgá-la com justiça. A fração de erros desses votos é o **erro out-of-bag**: uma estimativa do erro em dados novos que
não custa nenhum ajuste a mais e não reserva nada. Com poucas árvores ele é alto demais, porque cada amostra é julgada
por só um terço delas. Com 200 árvores no breast-cancer ele é 0,042, e 5 folds, que custam mais cinco florestas, dão
0,038.

### No código

[forest.py](../machine-learning/trees-and-forests/trees/forest.py): cada árvore tem um gerador próprio, derivado da
semente, então uma floresta de 200 árvores começa pela floresta de 100. `staged_oob_error` segue a estimativa árvore a
árvore.

## Quais variáveis importam?

### Pela impureza

Some, para cada variável, a diminuição $\Delta$ de cada nó que a usa, ponderada pela fração das amostras no nó, e
divida pelo total. Na árvore dos dez chapéus, com Gini, o queijo traz $\frac{10}{10} \cdot \frac13$ e a aba
$\frac{6}{10} \cdot \frac{5}{18} = \frac16$, então as importâncias são $2/3$ e $1/3$. Uma floresta tira a média das
suas árvores. Ela vem de graça com o crescimento, e tem dois defeitos: é medida nas amostras de treino, e uma variável
com muitos valores diferentes tem muitas chances de achar um corte que parece bom por sorte.

### Por permutação

Tome um modelo ajustado e amostras que ele não viu. Embaralhe uma coluna e meça a acurácia de novo; os pontos perdidos
são a importância da variável. Funciona com qualquer modelo. Uma variável de que o modelo não precisa não perde nada.

### Exemplo resolvido

400 chapéus com seis colunas. As três últimas não dizem nada sobre o destino deles: o preço e o número de série, com
quase tantos valores quanto chapéus, e se há uma fita, com dois. Uma floresta de 100 árvores (`run importance`):

| Variável | Pela impureza | Embaralhada, parte de treino | Embaralhada, parte de teste |
|---|---:|---:|---:|
| metros até o açude | 0,300 | 0,251 | 0,225 |
| passos até o portão | 0,242 | 0,129 | 0,108 |
| metros até o portão | 0,224 | 0,099 | 0,058 |
| número de série | **0,111** | 0,033 | −0,014 |
| preço do chapéu | **0,105** | 0,045 | −0,013 |
| tem uma fita | 0,018 | 0,002 | 0,007 |

Duas coisas para ler nela. A impureza dá um décimo do mérito a um número de série, e os embaralhamentos em chapéus
novos tomam de volta. E as duas distâncias até o portão, que são a mesma coisa medida duas vezes, **dividem** a
importância: quando uma é embaralhada, as árvores ainda têm a outra. Cada uma parece menos importante que a distância
até o açude, embora a cabra se importe igualmente com as duas direções. Uma importância pequena quer dizer "o modelo
passa sem ela", e não "ela não tem nada a ver com a resposta".

## Qual usar?

`run validate` põe as três famílias ao lado da regressão logística nos mesmos folds de 427 amostras do breast-cancer,
por validação cruzada aninhada:

| Família | Estimativa | Dispersão entre os folds externos |
|---|---:|---:|
| k-NN | 0,967 | 0,017 |
| árvore | 0,925 | 0,020 |
| floresta de 50 árvores | 0,956 | 0,010 |
| regressão logística | **0,977** | 0,008 |

Uma árvore sozinha paga por ser legível. A floresta e os vizinhos ficam perto, e o modelo linear ganha, porque nessas
medidas a fronteira entre as classes é quase plana. No pasto, onde ela é um círculo, o modelo linear estaria perdido.
Nenhuma família ganha em todo lugar: é para isso que serve a validação.

## Erros comuns

- Dar ao k-NN variáveis em unidades diferentes, ou padronizar antes de cortar os folds.
- Julgar uma árvore sem limites, ou o 1-NN, pela acurácia nas amostras de treino. Ela é 1 por construção.
- Escolher um $k$ par com duas classes e se surpreender com os empates.
- Ler a importância pela impureza como uma causa, ou compará-la entre uma variável com dois valores e uma com mil.
- Descartar de uma vez todas as variáveis com importância por permutação pequena. Duas cópias da mesma variável se
  protegem; sem as duas, o modelo a perde.
- Ajustar o número de árvores como se mais delas pudessem fazer mal. Use quantas o tempo permitir, e ajuste as
  variáveis por nó.

## Confira se entendeu

1. Quais são a entropia e a impureza de Gini de um nó com as contagens $[2, 1, 1]$? (1,5 bit e $5/8$.)
2. Quais são as importâncias pela impureza na árvore dos dez chapéus, com a entropia no lugar de Gini? ($0{,}610$ e
   $0{,}390$: a raiz tinha 1 bit e as folhas não têm nenhum, então as diminuições somam 1.)
3. Numa floresta de 5 árvores, quantas árvores julgam uma amostra fora da amostra delas, em média? Por que o erro
   out-of-bag de uma floresta pequena tende a ser alto demais? ($5 \times 0{,}37$, menos de duas árvores: ele mede uma
   floresta menor.)
4. Com $\rho = 0{,}5$, quanto da variância de uma árvore fica numa floresta de infinitas árvores? E numa de 10? (A
   metade; $0{,}5 + 0{,}5/10 = 0{,}55$.)
5. Rode `./run self-study/machine-learning/trees-and-forests run map --model full-tree`. De onde vêm as faixas finas?

## Referências

- HASTIE, T.; TIBSHIRANI, R.; FRIEDMAN, J. The Elements of Statistical Learning. 2. ed. Springer, 2009. O capítulo 9
  sobre as árvores e as impurezas, o 13 sobre os vizinhos mais próximos e o 15 sobre as florestas e a variância da
  média.
- COVER, T.; HART, P. Nearest neighbor pattern classification. IEEE Transactions on Information Theory, 13(1), 1967.
  Com dados ilimitados, um vizinho erra no máximo o dobro da melhor regra possível.
- QUINLAN, J. R. Induction of decision trees. Machine Learning, 1(1), 1986. Árvores que crescem pelo ganho de
  informação.
- HYAFIL, L.; RIVEST, R. L. Constructing optimal binary decision trees is NP-complete. Information Processing
  Letters, 5(1), 1976. Por que as árvores crescem de forma gulosa.
- BREIMAN, L. Bagging predictors. Machine Learning, 24(2), 1996. A média sobre amostras bootstrap.
- BREIMAN, L. Random forests. Machine Learning, 45(1), 2001. Os subconjuntos aleatórios das variáveis, a estimativa
  out-of-bag e a importância por permutação.
- STROBL, C.; BOULESTEIX, A.-L.; ZEILEIS, A.; HOTHORN, T. Bias in random forest variable importance measures. BMC
  Bioinformatics, 8, 2007. Por que variáveis com muitos valores parecem importantes.

O ISBN, os DOIs e onde cada um foi conferido estão nas
[referências de estudo por conta própria](../../docs/references/self-study.md).
