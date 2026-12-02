[English](markov-chains.md) · **Português**

# Cadeias de Markov e passeios aleatórios

Muitas coisas mudam passo a passo e esquecem como chegaram aonde estão: o tempo de um dia para o outro, um leitor que
segue links, a bolsa de um jogador. Uma cadeia de Markov é o modelo de uma coisa assim. Ela responde a três tipos de
pergunta: onde a cadeia passa o tempo a longo prazo, onde ela termina e quando, e com que frequência ela volta. Este
texto também trata do processo de Poisson, o modelo sem memória das coisas que acontecem em instantes ao acaso.

**Antes de ler:** probabilidade condicional, produto de matrizes e [autovetores pelo método da
potência](../../mathematics-for-computing/notes/linear-algebra.pt-BR.md).
**Neste repositório:** as [cadeias de Markov](../bayesian-and-stochastic/markov-chains/README.pt-BR.md) calculam todos os
números abaixo; o [Monte Carlo via cadeias de Markov](markov-chain-monte-carlo.pt-BR.md) constrói uma cadeia para uma
distribuição estacionária dada; os [modelos ocultos de Markov](hidden-markov-models.pt-BR.md) põem uma cadeia atrás de uma
cortina; os
[modelos de recuperação](../../information-retrieval/notes/ranking-and-measuring.pt-BR.md) ordenam documentos, e o
PageRank acrescenta um sinal a eles.

## A cadeia

Uma **cadeia de Markov finita** tem $n$ estados e se move uma vez por passo. O próximo estado depende do atual e de nada
antes dele:

$$
P(X_{t+1} = j \mid X_t = i,\ X_{t-1}, \dots, X_0) = P(X_{t+1} = j \mid X_t = i) = P_{ij}.
$$

Os números $P_{ij}$ formam a **matriz de transição** $P$. A linha $i$ diz o que acontece depois do estado $i$, e por isso
toda linha soma 1.

### Como funciona

Uma distribuição sobre os estados é um vetor linha $\mu$. Um passo depois ela é $\mu P$, porque
$P(X_{t+1} = j) = \sum_i \mu_i P_{ij}$, e depois de $t$ passos ela é $\mu P^t$.

Para **simular** a cadeia, corte o intervalo de 0 a 1 em pedaços do tamanho das probabilidades da linha atual, sorteie um
número uniforme e vá para o estado do pedaço em que ele caiu.

### Exemplo resolvido

Depois de um dia de sol, o próximo é de sol com probabilidade 0,8. Depois de um dia de chuva, 0,4.

```mermaid
flowchart LR
    s0((sol))
    s1((chuva))
    s0 -->|0,8| s0
    s0 -->|0,2| s1
    s1 -->|0,4| s0
    s1 -->|0,6| s1
```

Hoje há sol, $\mu = (1;\ 0)$. Amanhã é $(0{,}8;\ 0{,}2)$. Depois de amanhã há sol com probabilidade
$0{,}8 \cdot 0{,}8 + 0{,}2 \cdot 0{,}4 = 0{,}72$, e em seguida $0{,}72 \cdot 0{,}8 + 0{,}28 \cdot 0{,}4 = 0{,}688$.

### Custo

Um passo de uma distribuição custa $n^2$ produtos, ou um por seta quando se pulam os zeros. Um passo de uma simulação
custa uma busca numa linha, $O(\log n)$ por bisseção.

### No código

`markov/chain.py`: `Chain.simulate` sorteia uma trajetória e `Chain.after` dá $\mu P^t$. O comando
`run chains weather --mermaid` imprime o diagrama acima, em inglês.

## O longo prazo

Os números $1;\ 0{,}8;\ 0{,}72;\ 0{,}688; \dots$ se acomodam. Uma distribuição que mais um passo não muda é
**estacionária**:

$$
\pi = \pi P, \qquad \sum_i \pi_i = 1.
$$

### Ela existe, e é uma só?

O estado $j$ é **alcançável** a partir de $i$ quando algum caminho de setas vai de $i$ a $j$. Estados que se alcançam
formam uma **classe**, e uma classe de onde nenhuma seta sai é **fechada**.

- Com uma classe fechada há exatamente uma distribuição estacionária. Os estados fora da classe ficam com 0.
- Com várias classes fechadas, o fim depende do começo, e há infinitas distribuições.
- O **período** de uma classe é o máximo divisor comum dos comprimentos dos seus ciclos. Com período 1, $\mu P^t$ tende a
  $\pi$ a partir de qualquer começo. Com um período maior ela gira para sempre, embora $\pi$ continue a existir.

O elevador da prefeitura de Brejo tem período 2. Ele anda um andar por parada, e todo ciclo tem comprimento par:

```mermaid
flowchart LR
    s0((térreo))
    s1((primeiro))
    s2((segundo))
    s3((terceiro))
    s0 -->|1| s1
    s1 -->|0,5| s0
    s1 -->|0,5| s2
    s2 -->|0,5| s1
    s2 -->|0,5| s3
    s3 -->|1| s2
```

Saindo do térreo, ele está num andar par em toda parada par. A distribuição estacionária dele é
$(\frac16, \frac13, \frac13, \frac16)$.

### Como achá-la

- **Sistema linear.** $\pi(I - P) = 0$ são $n$ equações, e a soma delas é $0 = 0$, então uma sobra. Ponha
  $\sum_i \pi_i = 1$ no lugar dela e resolva. Custa $O(n^3)$ e não se importa com o período.
- **Método da potência.** Multiplique por $P$ até nada mudar. A distância até $\pi$ encolhe cerca de $|\lambda_2|$ por
  passo, o segundo maior módulo de um autovalor. Uma cadeia periódica tem $|\lambda_2| = 1$ e nunca se acomoda. A cadeia
  **preguiçosa** $\frac12(I + P)$ fica onde está metade das vezes: tem o mesmo $\pi$ e nenhum período.
- **Simulação.** Siga uma trajetória e conte o tempo em cada estado.

### Exemplo resolvido

No tempo, o fluxo do sol para a chuva tem de ser igual ao de volta: $`0{,}2\,\pi_s = 0{,}4\,\pi_c`$, então
$\pi = (\frac23, \frac13)$. Os autovalores são 1 e 0,4, e a partir de um dia de sol

```math
P(\text{sol depois de } t \text{ dias}) = \tfrac23 + \tfrac13\, 0{,}4^t,
```

que devolve $1;\ 0{,}8;\ 0{,}72;\ 0{,}688$. Depois de dez dias a diferença é 0,000035: o tempo esqueceu o dia de hoje.

### A que distância uma simulação pode ficar?

Uma cadeia seguida por $n$ passos gasta uma parte $\hat\pi_i$ deles no estado $i$. Os passos não são independentes, e o
erro padrão $\sqrt{\pi_i(1 - \pi_i)/n}$ dos sorteios independentes está errado. Seja $f$ uma função do estado e
$g = f - \pi f$ a mesma função com média zero. Somando as covariâncias de todos os pares de passos,

```math
n \mathrm{Var}(\bar f) \to \sum_i \pi_i g_i^2 + 2 \sum_{k \ge 1} \sum_i \pi_i\, g_i\, (P^k g)_i
= 2 \sum_i \pi_i\, g_i\, (Z g)_i - \sum_i \pi_i\, g_i^2,
\qquad Z = (I - P + \mathbf{1}\pi)^{-1},
```

porque $Z g = g + Pg + P^2 g + \dots$ quando $\pi g = 0$. Para a parte de um estado, $f$ vale 1 nele e 0 nos outros.

Com dois estados, $P^k g = \lambda^k g$, e a variância é a dos sorteios independentes vezes
$\frac{1 + \lambda}{1 - \lambda}$. No tempo, $\frac{1{,}4}{0{,}6} = \frac73$: os dias de sol vêm em sequências, e 7 dias
dizem tanto quanto 3 dias independentes. Em 100.000 dias o erro padrão da parte de sol é
$\sqrt{\frac73 \cdot \frac29 / 100.000} = 0{,}00228$.

### Balanço detalhado

Uma cadeia satisfaz o **balanço detalhado** quando o fluxo entre dois estados quaisquer é o mesmo nos dois sentidos,
$\pi_i P_{ij} = \pi_j P_{ji}$. Somando em $i$ vem $\sum_i \pi_i P_{ij} = \pi_j$, e um $\pi$ assim é estacionário. Toda
cadeia de dois estados satisfaz, e o elevador também. O gato de `chains/cat.json` não: ele vai da caça à caneca e nunca
volta, e um filme do dia dele passado de trás para a frente parece errado.

### No código

`markov/stationary.py`: `by_linear_solve`, `by_power_iteration` e `frequency_errors`, a fórmula acima:

```python
z = np.linalg.inv(np.eye(n) - transition + np.outer(np.ones(n), pi))
variance = 2 * pi @ (centred * (z @ centred)) - pi @ centred**2
```

## PageRank

Que página de um conjunto importa mais, antes de alguém perguntar alguma coisa? Uma resposta: aquela em que um leitor que
clica ao acaso passa mais tempo. Esse leitor é uma cadeia de Markov, e o tempo é a distribuição estacionária dela.

### Como funciona

Da página $i$, com $L_i$ links, o surfista segue cada um com probabilidade $1/L_i$. Duas coisas dão errado. Uma página
sem links não tem próximo passo, e um grupo de páginas que só apontam umas para as outras nunca deixa o surfista sair.
Por isso, com probabilidade $d$, o **fator de amortecimento**, o surfista segue um link, e com probabilidade $1 - d$ abre
qualquer uma das $N$ páginas. De uma página sem links, ele sempre abre qualquer página:

```math
x_j = \frac{1 - d}{N} + d \left( \sum_{i \to j} \frac{x_i}{L_i} + \frac1N \sum_{i:\, L_i = 0} x_i \right).
```

Com $d < 1$ toda página alcança qualquer outra num passo. Há então uma classe fechada com período 1, e o método da
potência sempre se acomoda. Ele encolhe a distância em pelo menos $d$ por rodada: com $d = 0{,}85$, uma distância de
$10^{-12}$ leva no máximo $\lceil \ln 10^{-12} / \ln 0{,}85 \rceil = 171$ rodadas, seja qual for o tamanho do grafo. Uma
rodada custa uma soma por link, e a matriz, que não tem zeros, nunca é escrita.

### Exemplo resolvido

As páginas $a$ e $c$ apontam para $b$, e $b$ aponta para as duas. Tome $d = \frac12$.

```mermaid
flowchart LR
    a((a)) --> b((b))
    b --> a
    b --> c((c))
    c --> b
```

Por simetria $x_a = x_c = x$, e $x_b = 1 - 2x$. A página $a$ recebe metade do que $b$ dá:

$$
x = \frac16 + \frac12 \cdot \frac{1 - 2x}{2} \quad\Rightarrow\quad x = \frac{5}{18}, \qquad x_b = \frac{8}{18}.
$$

A iteração, a partir de $\frac13$ para cada uma, chega lá em poucas rodadas:

| rodada | $x_a = x_c$ | $x_b$ |
|---|---|---|
| 0 | 0,3333 | 0,3333 |
| 1 | $\frac16 + \frac12 \cdot \frac{0{,}3333}{2} = 0{,}2500$ | $\frac16 + \frac12 (0{,}3333 + 0{,}3333) = 0{,}5000$ |
| 2 | 0,2917 | 0,4167 |
| 3 | 0,2708 | 0,4583 |
| limite | 0,2778 | 0,4444 |

### De outro ponto de vista

O surfista pode abrir páginas de um conjunto escolhido em vez de qualquer página. As pontuações dizem então o que está
perto daquele conjunto. No código isso é o argumento `teleport`, e no terminal é o `run pagerank --to`.

### O PageRank numa busca

O [BM25](../../information-retrieval/notes/ranking-and-measuring.pt-BR.md#bm25) diz quão bem um documento responde a uma
consulta. O PageRank não conhece a consulta. Um jeito de usar os dois é somá-los numa escala comum:

$$
\text{score}(q, d) = \text{BM25}(q, d) + w \ln(N x_d).
$$

Uma página com a pontuação média tem $N x_d = 1$ e fica com o BM25 dela. O logaritmo importa, porque poucas páginas têm a
maior parte dos links. O peso $w$ tem de ser escolhido em consultas com julgamentos, como os parâmetros do BM25.

Os atos do diário inventado de Brejo citam uns aos outros. Para *capivaras no lago*, o BM25 prefere o ato B-11, sobre a
água do lago, com 4,539 contra os 3,954 do B-01, o decreto que dá preferência às capivaras. O B-01 tem o maior PageRank,
0,1724 contra 0,0886. Com $w = 1$ ele ganha $\ln(14 \cdot 0{,}1724) = 0{,}881$, o B-11 ganha 0,215, e o B-01 fica em
primeiro com 4,835 contra 4,754.

### No código

`markov/pagerank.py`, `pagerank`, uma rodada:

```python
following = np.bincount(graph.targets, weights=scores[graph.sources] * share, minlength=len(graph))
following = damping * following
following += (damping * scores[dangling].sum() + 1 - damping) * jump
```

A função `surfer` escreve a matriz inteira, para que o sistema linear e um surfista simulado confiram o resultado.

## Cadeias que terminam

De alguns estados nunca se sai: um formulário aceito, uma bolsa vazia. Eles são **absorventes**, e as perguntas são
onde a cadeia termina e depois de quantos passos.

### Como funciona

Corte $P$ em $Q$, os movimentos entre estados que não são absorventes, e $R$, os movimentos para os absorventes. A
entrada $(Q^k)_{ij}$ é a probabilidade de estar em $j$ depois de $k$ passos sem ter terminado. Somando em $k$ vem o número
esperado de visitas, a **matriz fundamental**:

$$
N = I + Q + Q^2 + \dots = (I - Q)^{-1}.
$$

Dela, com $\mathbf 1$ uma coluna de uns:

- $t = N \mathbf{1}$, os passos esperados até o fim, porque os passos são as visitas a todos os estados;
- $`(2N - I)\,t - t^2`$, a variância desses passos, com o quadrado tomado entrada por entrada;
- $B = N R$, a probabilidade de cada fim.

### Exemplo resolvido: a ruína do jogador

O Capitão Quindim tem $i$ moedas e aposta uma por vez, ganhando com probabilidade $p$ e perdendo com $q = 1 - p$, até ter
$N$ moedas ou nenhuma.

```mermaid
flowchart LR
    0((0)) -->|1| 0
    1((1)) -->|q| 0
    1 -->|p| 2((2))
    2 -->|q| 1
    2 -->|p| 3((3))
    3 -->|q| 2
    3 -->|p| 4((4))
    4 -->|1| 4
```

Para um objetivo de 4 moedas e um jogo justo, os estados 1, 2 e 3 dão

```math
Q = \begin{bmatrix} 0 & \frac12 & 0 \\ \frac12 & 0 & \frac12 \\ 0 & \frac12 & 0 \end{bmatrix}, \qquad
N = \begin{bmatrix} \frac32 & 1 & \frac12 \\ 1 & 2 & 1 \\ \frac12 & 1 & \frac32 \end{bmatrix}, \qquad
t = \begin{bmatrix} 3 \\ 4 \\ 3 \end{bmatrix},
```

e as probabilidades de ruína são $\frac34, \frac12, \frac14$. Em geral, a probabilidade de ruína $h_i$ satisfaz
$`h_i = p\,h_{i+1} + q\,h_{i-1}`$ com $h_0 = 1$ e $h_N = 0$. Tentar $h_i = r^i$ dá $r = 1$ e $r = q/p$, e as pontas fixam a
combinação:

$$
h_i = \frac{r^i - r^N}{1 - r^N} \quad (p \ne q), \qquad h_i = 1 - \frac{i}{N} \quad (p = q).
$$

O número esperado de apostas vem de um balanço. Cada aposta muda a bolsa em $p - q$ na média, e no fim a bolsa é $N$ com
probabilidade $1 - h_i$ e 0 no outro caso, então

$$
t_i = \frac{N(1 - h_i) - i}{p - q} \quad (p \ne q), \qquad t_i = i(N - i) \quad (p = q).
$$

Com 3 moedas, um objetivo de 10 e um jogo justo, ele perde tudo com probabilidade 0,7 depois de 21 apostas na média. Uma
desvantagem pequena cresce com o número de apostas: com 8 moedas, um objetivo de 20 e $p = 0{,}47$, a ruína vai de 0,6 a
0,8394, em 79,8 apostas na média.

### Custo

A inversa custa $O(m^3)$ para $m$ estados que não são absorventes. As fórmulas da ruína não custam nada, e o
`markov/ruin.py` as escreve com $e^x - 1$ e $\ln(1 + x)$, já que $r^N$ pode não caber num double e $1 - r^N$ perde os
dígitos quando $p$ está perto de $\frac12$.

### No código

`markov/absorbing.py`, `absorption`, para qualquer cadeia, como o formulário de `chains/paperwork.json`, que é aceito com
probabilidade $\frac{36}{61}$ depois de $\frac{250}{61} \approx 4{,}1$ mesas; `markov/ruin.py`, para as fórmulas e os
jogos.

## Voltar

Um andarilho começa na origem de uma malha e dá um passo por vez ao longo de um eixo, com a mesma probabilidade para cada
direção. Ele volta algum dia à origem?

### Como funciona

É preciso um número par de passos. Seja $u_k$ a probabilidade de estar na origem depois de $2k$ passos. Numa reta, metade
deles tem de ir para cada lado:

$$
u_k = \binom{2k}{k} \frac{1}{4^k} \approx \frac{1}{\sqrt{\pi k}}.
$$

Num plano, gire os eixos 45 graus: cada passo vira um passo de dois passeios independentes numa reta, e $u_k$ é o quadrado
do anterior, cerca de $\frac{1}{\pi k}$. Em três dimensões $u_k$ cai como $k^{-3/2}$.

Seja $f_k$ a probabilidade de que a **primeira** volta aconteça no passo $2k$. Quem está na origem no passo $2k$ voltou
pela primeira vez em algum passo $2j$, e estava lá de novo $2(k - j)$ passos depois:

```math
u_k = \sum_{j=1}^{k} f_j\, u_{k-j} \quad\Rightarrow\quad f_k = u_k - \sum_{j=1}^{k-1} f_j\, u_{k-j}.
```

Somando em todo $k$ vem $\sum u = 1 + \sum f \cdot \sum u$, então a probabilidade de voltar algum dia é
$1 - 1/\sum_k u_k$. Se a soma é infinita, a volta é certa. As somas de $\frac{1}{\sqrt k}$ e de $\frac1k$ são infinitas, e
a de $k^{-3/2}$ não é. Esse é o **teorema de Pólya**: o passeio volta com certeza em uma e em duas dimensões. Em três, a
soma é 1,5164, e o passeio volta com probabilidade 0,3405.

### Exemplo resolvido

Numa reta, $u = 1, \frac12, \frac38, \frac5{16}, \dots$ e então
$f_1 = \frac12$, $f_2 = \frac38 - \frac12 \cdot \frac12 = \frac18$, e
$f_3 = \frac5{16} - \frac12 \cdot \frac38 - \frac18 \cdot \frac12 = \frac1{16}$.

Certo não quer dizer logo. Até o passo 1.000, a parte dos passeios que voltou é 0,9748 numa reta, 0,6782 num plano e
0,3315 no espaço. Num plano ela cresce com o logaritmo do tempo.

### Custo

A convolução custa $O(k^2)$. Uma simulação custa um sorteio por passeio e por passo.

### No código

`markov/walks.py`: `origin_probabilities`, `first_return_probabilities` e `simulate`.

## Chegadas em instantes ao acaso

Capivaras atravessam a Avenida Central, quatro por hora na média, e nenhuma olha para as outras. Quando vem a próxima?

### Como funciona

Num **processo de Poisson** de taxa $\lambda$, as chegadas em intervalos separados são independentes, e um intervalo curto
$h$ tem uma chegada com probabilidade de cerca de $\lambda h$. Corte um tempo $t$ em $m$ pedaços. O número de chegadas é
quase binomial, com $m$ tentativas de probabilidade $\lambda t / m$, e quando $m$ cresce

$$
P(N_t = k) = e^{-\lambda t} \frac{(\lambda t)^k}{k!},
$$

com média e variância iguais a $\lambda t$. O intervalo $G$ até a próxima chegada é maior que $g$ quando não há nenhuma
num tempo $g$, e por isso ele é **exponencial**:

```math
P(G > g) = P(N_g = 0) = e^{-\lambda g}, \qquad \mathrm{E}\, G = \frac1\lambda, \qquad
\mathrm{Var}\, G = \frac1{\lambda^2}.
```

Para simulá-lo, sorteie intervalos independentes $-\ln(1 - U)/\lambda$ com $U$ uniforme, e some. Outro jeito dá o mesmo
processo: sorteie um número de Poisson de chegadas para o tempo todo, e jogue-as uniformemente nele.

### Sem memória, e a espera maior

$P(G > s + g \mid G > s) = e^{-\lambda(s + g)} / e^{-\lambda s} = e^{-\lambda g}$: ter esperado não aproxima a próxima
chegada. Por isso, quem chega num instante ao acaso espera $1/\lambda$ na média, um intervalo médio inteiro e não metade
dele. O intervalo em volta desse instante tem $2/\lambda$ na média: por simetria ele se estende $1/\lambda$ para cada
lado. Não há contradição, porque um instante ao acaso cai mais vezes num intervalo longo do que num curto.

### Exemplo resolvido

Com $\lambda = 4$ por hora, uma hora sem capivaras tem probabilidade $e^{-4} = 0{,}0183$, e 3 e 4 são as contagens mais
prováveis, com 0,1954 cada. O intervalo médio é de 15 minutos. Quem aparece num momento ao acaso espera 15 minutos na
média, e o intervalo em que caiu dura 30.

### Testar uma amostra

- **Os intervalos**: a distância de Kolmogorov-Smirnov $D$ é a maior diferença vertical entre a parte dos intervalos até
  $x$ e $1 - e^{-\lambda x}$. Para $n$ intervalos da distribuição certa,
  $`P(\sqrt n\, D > x) \to 2 \sum_{k \ge 1} (-1)^{k-1} e^{-2 k^2 x^2}`$.
- **As contagens**: com $O_k$ janelas que tiveram $k$ chegadas e $E_k$ esperadas, $\sum_k (O_k - E_k)^2 / E_k$ segue quase
  uma distribuição qui-quadrado com um grau de liberdade a menos que os grupos, se todo grupo espera pelo menos 5.

Chegadas em intervalos regulares têm a taxa certa e reprovam nos dois.

### No código

`markov/poisson.py`: `arrivals`, `scattered`, `waits`, e os dois testes com as caudas calculadas do zero.

## O simulado contra o exato

Quão perto é perto o bastante? Uma média de $n$ sorteios independentes erra o valor esperado por cerca de um **erro
padrão**, $\sigma/\sqrt n$, e quatro vezes mais sorteios só o reduzem à metade. Uma tolerância fixa como 0,01 é frouxa
para uma quantidade e apertada para outra. Aqui a tolerância é sempre de 4,5 erros padrão, com o $\sigma$ que a teoria dá:
um programa certo passa dela cerca de 7 vezes em um milhão para cada número.

Um $\sigma$ errado estragaria isso, então os erros também são conferidos. Em centenas de repetições, o quadrado da
distância em erros padrão tem de dar 1 na média.

## Erros comuns

- Multiplicar do lado errado. As distribuições são linhas e ficam à esquerda, $\mu P$. Em $P f$, com $f$ uma coluna, o
  resultado é o valor esperado de $f$ depois de um passo.
- Tomar os passos de uma cadeia como sorteios independentes. O erro de uma frequência pode ser muitas vezes maior que
  $\sqrt{\pi(1 - \pi)/n}$, ou menor quando a cadeia se alterna.
- Rodar o método da potência numa cadeia periódica, ou pará-lo porque a última mudança foi pequena quando $|\lambda_2|$
  está perto de 1. A mudança por passo não é a distância até o limite.
- Esquecer as páginas sem links no PageRank: o total vaza, e as pontuações deixam de somar 1.
- Ler "volta com certeza" como "volta logo". Num plano o tempo esperado da volta é infinito.
- Contar com esperar metade do intervalo médio num processo de Poisson.

## Teste-se

1. Que parte dos dias é de chuva se um dia de chuva é seguido por outro com probabilidade 0,9, e um dia de sol por um de
   chuva com probabilidade 0,2? (Resposta: $`0{,}2\,\pi_s = 0{,}1\,\pi_c`$, então $\frac23$.)
2. Um jogador com 1 moeda quer 3 num jogo justo. Qual é a probabilidade de ruína, e quantas apostas se esperam?
   (Resposta: $\frac23$ e 2.)
3. Rode `./run self-study/bayesian-and-stochastic/markov-chains run pagerank trap` com `--damping 0.5` e `0.99`. Para onde
   vai a importância de `home`, e por quê?
4. Rode `run stationary elevator --steps 1000` e depois com 4.000 e 16.000 passos. O que acontece com os erros padrão?
5. Quantas sequências de dias de sol se esperam em 100.000 dias? (Resposta: uma sequência termina em cada mudança do sol
   para a chuva, $100.000 \cdot \frac23 \cdot 0{,}2 \approx 13.333$.)

## Referências

- NORRIS, J. R. Markov Chains. Cambridge University Press, 1998. Classes, tempos de chegada, o longo prazo e processos de
  Poisson.
- LEVIN, D. A.; PERES, Y. Markov Chains and Mixing Times. 2. ed. American Mathematical Society, 2017. A variação total, a
  preguiça e quão depressa uma cadeia esquece o começo.
- KEMENY, J. G.; SNELL, J. L. Finite Markov Chains. Springer, 1983. A matriz fundamental, e a variância dos passos e das
  frequências.
- FELLER, W. An Introduction to Probability Theory and Its Applications. 3. ed. New York: Wiley, 1968. v. 1. A ruína do
  jogador, e as voltas pela equação de renovação.
- KINGMAN, J. F. C. Poisson Processes. Oxford: Clarendon Press, 1993. O processo a partir das suas propriedades.
- BRIN, S.; PAGE, L. The anatomy of a large-scale hypertextual Web search engine. Computer Networks and ISDN Systems,
  30(1–7), 107–117, 1998. O PageRank e o surfista aleatório.
- LANGVILLE, A.; MEYER, C. Deeper Inside PageRank. Internet Mathematics, 1(3), 335–380, 2004. As páginas sem links, o fator
  de amortecimento e a convergência.
- CRASWELL, N. et al. Relevance weighting for query independent evidence. In: SIGIR '05, 416–423. ACM, 2005. Como somar ao
  BM25 um sinal como o PageRank.
- PÓLYA, G. Über eine Aufgabe der Wahrscheinlichkeitsrechnung betreffend die Irrfahrt im Straßennetz. Mathematische
  Annalen, 84(1–2), 149–160, 1921. As voltas em uma, duas e mais dimensões.

Onde e quando cada entrada foi conferida está nas [referências de estudo por conta própria](../../docs/references/self-study.md).
