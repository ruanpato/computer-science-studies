[English](queueing.md) · **Português**

# Filas e simulação de eventos discretos

Pessoas chegam, esperam, são atendidas e vão embora. As chegadas e os atendimentos têm alguma sorte, e essa sorte faz fila mesmo
onde há balcões suficientes. Este texto tem duas maneiras de descobrir o tamanho da fila: simular, evento por evento, e calcular.
Cada uma confere a outra, e a última parte é sobre o que dá errado quando uma simulação é lida sem cuidado.

**Antes de ler:** a distribuição exponencial e o erro padrão, em [Distribuições, o teorema central do limite e Monte
Carlo](monte-carlo-simulation.pt-BR.md), e o que um intervalo promete, em [Intervalos de confiança e
testes](intervals-and-tests.pt-BR.md). O processo de Poisson está em [Cadeias de
Markov](../../self-study/notes/markov-chains.pt-BR.md).
**Neste repositório:** [queue-simulation](../queue-simulation/README.pt-BR.md) calcula todos os números abaixo. A fila de
processos na frente de uma CPU está em [Escalonamento de CPU](../../operating-systems/notes/cpu-scheduling.pt-BR.md).

## O modelo

O Departamento de Guarda-Chuvas Perdidos tem uma fila e $c$ balcões. Quem está na frente vai para o primeiro balcão livre. Três
números o descrevem:

- $\lambda$, as chegadas por minuto. Os intervalos entre elas são independentes e exponenciais, com média $1/\lambda$;
- $\mu$, os clientes por minuto que um balcão atende quando nunca para. Um atendimento leva $1/\mu$ em média;
- $c$, os balcões.

A notação de Kendall diz o mesmo com letras. Em **M/M/c** o primeiro M é dos intervalos, o segundo é dos atendimentos, e os dois
são exponenciais, ou *sem memória*. **M/D/1** tem atendimentos que levam sempre o mesmo tempo, e **M/G/1** tem atendimentos
quaisquer.

A **carga** é $\rho = \lambda / (c\mu)$, o trabalho que chega dividido pelo trabalho que os balcões conseguem fazer. Abaixo de 1 a
fila cresce e encolhe, e as médias dela se acomodam: é o **regime estacionário**. De 1 em diante elas não se acomodam, e a fila
cresce sem fim.

Quatro médias descrevem o regime estacionário: $W_q$, a espera na fila, e $W$, o tempo de porta a porta; $L_q$, os clientes na
fila, e $L$, todos os que estão dentro.

## O laço de eventos

Nada acontece entre dois eventos, então não há motivo para olhar o relógio ali. Uma **simulação de eventos discretos** guarda a
**lista de eventos**, os eventos futuros que já são conhecidos, e pula de um para o seguinte:

```text
agende a primeira chegada
enquanto a lista de eventos não estiver vazia:
    tire o evento de menor instante, e leve o relógio até ele
    se for uma chegada:
        se houver um balcão livre, comece o atendimento e agende a saída
        senão entre na fila
        agende a próxima chegada
    se for uma saída:
        se houver alguém na fila, comece esse atendimento e agende a saída
        senão o balcão está livre
```

```mermaid
flowchart LR
    L[(lista de eventos)] -->|o menor instante| C[mover o relógio]
    C --> A{o que é?}
    A -->|chegada| B[balcão ou fila]
    A -->|saída| D[próximo cliente, ou balcão livre]
    B -->|a próxima chegada, e talvez uma saída| L
    D -->|talvez uma saída| L
```

A lista é um heap, para que pôr um evento e tirar o primeiro custem $O(\log n)$. Com $c$ balcões nunca há mais de $c + 1$ eventos
nela: uma saída para cada balcão ocupado, e a próxima chegada.

### Exemplo resolvido

Dois balcões e seis clientes, que chegam nos minutos 0, 1, 2, 3, 8 e 8, e precisam de 5, 4, 3, 1, 2 e 2 minutos. A3 é a chegada do
cliente 3, e D3 é a saída dele.

| Relógio | Evento | Ocupados | Na fila | Lista de eventos depois dele |
|---:|---|---:|---:|---|
| 0 | A1 | 1 | 0 | 1 A2, 5 D1 |
| 1 | A2 | 2 | 0 | 2 A3, 5 D1, 5 D2 |
| 2 | A3 | 2 | 1 | 3 A4, 5 D1, 5 D2 |
| 3 | A4 | 2 | 2 | 5 D1, 5 D2, 8 A5 |
| 5 | D1 | 2 | 1 | 5 D2, 8 D3, 8 A5 |
| 5 | D2 | 2 | 0 | 6 D4, 8 D3, 8 A5 |
| 6 | D4 | 1 | 0 | 8 D3, 8 A5 |
| 8 | D3 | 0 | 0 | 8 A5 |
| 8 | A5 | 1 | 0 | 8 A6, 10 D5 |
| 8 | A6 | 2 | 0 | 10 D5, 10 D6 |
| 10 | D5 | 1 | 0 | 10 D6 |
| 10 | D6 | 0 | 0 | (vazia) |

Várias coisas acontecem no minuto 8, e um empate precisa de uma regra, ou o resultado depende da máquina. Aqui as saídas vão
primeiro. Os clientes 5 e 6 acham os balcões livres, e ninguém espera por um balcão que está ficando livre naquele instante.

### Duas contas

As esperas são 0, 0, 3, 2, 0 e 0 minutos, em média $5/6$. Essa é a conta dos **clientes**.

O **relógio** faz outra. Houve um cliente dentro por 3 minutos, dois por 4, três por 1 e quatro por 2. Dois balcões atendem dois
de cada vez, então a fila teve em média $(1 \cdot 1 + 2 \cdot 2)/10 = 0{,}5$ cliente, e os balcões trabalharam
$(3 \cdot 0{,}5 + 4 + 1 + 2)/10 = 0{,}85$ do tempo deles.

As duas contas somam os mesmos 5 minutos. Cada minuto que um cliente passa na fila é um minuto em que o relógio conta esse
cliente. Com $n$ clientes num tempo $T$, a soma é $n W_q$ para uma e $T L_q$ para a outra, e $n/T$ é a taxa $\lambda$:

```math
L_q = \lambda W_q, \qquad L = \lambda W .
```

Essa é a **lei de Little**. Ela não pergunta nada sobre as distribuições, a ordem da fila nem o número de balcões. De uma sala
vazia a uma sala vazia ela vale em cada execução, exatamente, e numa execução longa o que sobra nas pontas deixa de contar. No
programa as duas contas são códigos separados, e os testes as comparam.

### No código

`queueing/engine.py` tem o laço em três métodos curtos, `step`, `_arrive` e `_depart`. A regra dos empates é a ordem dos campos de
`Event`, em `queueing/events.py`. `python -m queueing events` imprime a tabela acima para clientes sorteados, e `watch` os
desenha.

## Um balcão: M/M/1

### A fórmula

Enquanto há $n$ clientes dentro, uma chegada leva a sala a $n + 1$ com a taxa $\lambda$, e uma saída a traz de volta com a taxa
$\mu$. No regime estacionário, as passagens de $n$ para $n + 1$ são tantas quanto as de volta. Se $p_n$ é a parte do tempo com $n$
dentro, $\lambda p_n = \mu p_{n+1}$, e então cada parte é $\rho$ vezes a anterior. Elas somam 1, e

```math
p_n = (1 - \rho) \rho^n .
```

A sala está vazia em $1 - \rho$ do tempo, e o balcão trabalha em $\rho$ dele. A média dessa distribuição, e a lei de Little, dão o
resto:

```math
L = \frac{\rho}{1 - \rho}, \qquad W = \frac{1}{\mu - \lambda}, \qquad W_q = W - \frac{1}{\mu} = \frac{\rho}{\mu - \lambda}, \qquad L_q = \lambda W_q .
```

### Exemplo resolvido

Com 0,8 chegada por minuto e atendimentos de um minuto, $\rho = 0{,}8$, $L = 4$, $W = 5$ minutos, $W_q = 4$ minutos e
$L_q = 3{,}2$. O balcão descansa 20% do tempo, e os clientes ainda esperam quatro atendimentos em média. Os minutos livres vêm
quando não há ninguém para usá-los.

O preço de cada pedaço de carga cresce com a carga. De 0,5 a 0,8 a espera vai de 1 a 4 minutos, e de 0,8 a 0,9 ela vai a 9:

```mermaid
xychart-beta
    title "M/M/1: waiting time, 20 runs and the formula"
    x-axis "load" ["0.1", "0.2", "0.3", "0.4", "0.5", "0.6", "0.7", "0.8", "0.9"]
    y-axis "services"
    bar [0.11, 0.25, 0.43, 0.68, 1.02, 1.52, 2.35, 4.09, 9.12]
    line [0.11, 0.25, 0.43, 0.67, 1.00, 1.50, 2.33, 4.00, 9.00]
```

As barras são a simulação e a linha é a fórmula. O eixo horizontal é a carga, e o vertical é a espera, medida em atendimentos.

## Mais balcões: M/M/c

### A fórmula

Com $n$ clientes dentro e $c$ balcões, $\min(n, c)$ deles estão sendo atendidos, e as saídas vêm com a taxa
$\min(n, c) \cdot \mu$. O equilíbrio é o mesmo, com essa taxa no lugar de $\mu$. O número importante é a parte dos clientes que
precisa esperar, a **fórmula C de Erlang**. Com a carga oferecida $a = \lambda / \mu$:

```math
C = \frac{\dfrac{a^c}{c!} \dfrac{1}{1 - \rho}}{\displaystyle\sum_{k=0}^{c-1} \frac{a^k}{k!} + \frac{a^c}{c!} \frac{1}{1 - \rho}}, \qquad W_q = \frac{C}{c\mu - \lambda} .
```

Quem espera vê todos os balcões ocupados. Eles ficam livres com a taxa $c\mu$, contra o $\lambda$ das chegadas, e isso dá uma
espera exponencial com média $1/(c\mu - \lambda)$. Então $P(\text{espera} > t) = C e^{-(c\mu - \lambda) t}$.

### Sem estourar

Com 200 balcões e $a = 180$, $a^c$ tem 452 algarismos, e um número de ponto flutuante para perto de $10^{308}$. A saída passa por
outra fórmula, a **B de Erlang**: a parte dos clientes que se perde quando não há fila, e quem acha os balcões ocupados vai
embora. Ela tem uma recorrência cujos resultados estão todos entre 0 e 1, sem nenhuma subtração:

```math
B_0 = 1, \qquad B_k = \frac{a B_{k-1}}{k + a B_{k-1}}, \qquad C = \frac{B_c}{1 - \rho (1 - B_c)} .
```

### Exemplo resolvido

Num dia de chuva chegam 2,4 pessoas por minuto, e um atendimento ainda leva um minuto. Com três balcões, $a = 2{,}4$ e
$\rho = 0{,}8$:

```math
B_1 = \frac{2{,}4}{3{,}4} = 0{,}7059, \qquad B_2 = \frac{1{,}6941}{3{,}6941} = 0{,}4586, \qquad B_3 = \frac{1{,}1007}{4{,}1007} = 0{,}2684 .
```

Então $C = 0{,}2684 / (1 - 0{,}8 \cdot 0{,}7316) = 0{,}6472$, e $W_q = 0{,}6472 / 0{,}6 = 1{,}0787$ minuto. Com um quarto balcão
seria 0,1794, e com dois não teria limite.

Compare os três balcões com três salas, cada uma com um balcão, a sua própria fila e um terço das pessoas. A carga é a mesma, 0,8,
mas em cada sala a espera é de 4 minutos. Numa fila única ninguém espera enquanto há um balcão livre, e com três filas isso
acontece o tempo todo.

```mermaid
xychart-beta
    title "Waiting time with 1, 2 and 5 servers"
    x-axis "load of each server" ["0.1", "0.2", "0.3", "0.4", "0.5", "0.6", "0.7", "0.8", "0.9"]
    y-axis "services"
    line [0.11, 0.25, 0.43, 0.67, 1.00, 1.50, 2.33, 4.00, 9.00]
    line [0.01, 0.04, 0.10, 0.19, 0.33, 0.56, 0.96, 1.78, 4.26]
    line [0.00, 0.00, 0.01, 0.02, 0.05, 0.12, 0.25, 0.55, 1.52]
```

A linha de cima tem um balcão, a do meio tem dois e a de baixo tem cinco. O eixo horizontal é a carga de cada balcão.

## Outros atendimentos: M/G/1

### A fórmula

Com um balcão, a espera média só precisa da média e da variância dos atendimentos, qualquer que seja a distribuição deles. Um
cliente que chega espera duas coisas: os atendimentos dos que estão na fila, $L_q$ deles, e o que falta do atendimento que está no
balcão.

Chegadas de Poisson veem as médias do tempo, então o cliente acha $L_q$ pessoas na fila e o balcão ocupado com probabilidade
$\rho$. O que falta de um atendimento pego no meio é $\mathrm{E}[S^2] / (2 \mathrm{E}[S])$ em média, e não meio atendimento: uma
chegada tem mais chance de cair num que é longo. Então

```math
W_q = L_q\, \mathrm{E}[S] + \rho\, \frac{\mathrm{E}[S^2]}{2\, \mathrm{E}[S]}
\quad\text{e}\quad L_q = \lambda W_q
\quad\text{dão}\quad
W_q = \frac{\lambda\, \mathrm{E}[S^2]}{2 (1 - \rho)} = \frac{1 + v}{2} \cdot \frac{\rho}{1 - \rho}\, \mathrm{E}[S] .
```

Essa é a **fórmula de Pollaczek-Khinchine**. O $v$ é o quadrado do coeficiente de variação, a variância dos atendimentos dividida
pelo quadrado da média deles.

### Exemplo resolvido

Com uma carga de 0,8 e atendimentos de um minuto em média, só a sorte deles muda:

| Fila | Atendimentos | $v$ | $W_q$ |
|---|---|---:|---:|
| M/D/1 | todos de um minuto | 0 | 2 |
| M/E4/1 | quatro etapas exponenciais | 0,25 | 2,5 |
| M/M/1 | exponenciais | 1 | 4 |
| M/H2/1 | muitos rápidos e alguns muito longos | 4 | 10 |

Uma máquina que sempre leva um minuto corta a espera pela metade, sem ser mais rápida. A outra metade vem da sorte nas chegadas.

## O que há de errado com a média das esperas

Parece simples: simular 40.000 clientes e tirar a média das esperas, com $\pm 1{,}96 s / \sqrt n$ em volta dela. Esse intervalo
está errado por dois motivos, e nenhum deles aparece no número.

### A sala abre vazia

O primeiro cliente nunca espera, e os seguintes acham uma fila curta. O número médio exato de clientes dentro, minuto a minuto,
para uma carga de 0,8:

```mermaid
xychart-beta
    title "M/M/1 at a load of 0.8, from empty"
    x-axis "minute" ["50", "100", "150", "200", "250", "300", "350", "400", "450", "500"]
    y-axis "mean number inside"
    line [3.41, 3.79, 3.92, 3.96, 3.98, 3.99, 4.00, 4.00, 4.00, 4.00]
    line [4.00, 4.00, 4.00, 4.00, 4.00, 4.00, 4.00, 4.00, 4.00, 4.00]
```

Mais execuções não ajudam: cada uma começa com o mesmo erro. A cura é jogar fora o **aquecimento**. O tamanho dele tem de sair da
própria fila, porque uma fila ocupada esquece devagar. Na M/M/1 a memória diminui por um fator $e$ em cerca de um **tempo de
relaxação**, $1/(\sqrt\mu - \sqrt\lambda)^2$. São 90 atendimentos com carga 0,8, 380 com 0,9 e 39.800 com 0,99.

A regra do programa é cinco vezes a soma de um atendimento e um tempo de relaxação, com $c\mu$ no lugar de $\mu$, e o tempo de
relaxação multiplicado por $(1 + v)/2$. Com carga 0,8 são 454 minutos, depois dos quais a média está em 99,98% do seu lugar. As
médias exatas acima, que vêm da cadeia de Markov e não da simulação, conferem a regra para 1 a 30 balcões e cargas de 0,3 a 0,95.

De uma carga de 1 em diante não há o que esperar. Com 1,1 a sala ganha mais um cliente a cada 10 minutos, e com exatamente 1 o
número médio de clientes dentro cresce como $2\sqrt{\lambda t/\pi}$, sem nenhum limite. O programa se recusa a procurar uma média
ali.

### Vizinhos esperam parecido

Se alguém espera uma hora, o próximo também espera perto de uma hora. Mil esperas vizinhas não se parecem em nada com mil números
independentes. Na M/M/1, em unidades do tempo de atendimento, a variância de uma espera e a que conta na média de muitas são

```math
\sigma^2 = \frac{\rho (2 - \rho)}{(1 - \rho)^2}, \qquad n \mathrm{Var}(\bar W_n) \to \frac{\rho (2 + 5\rho - 4\rho^2 + \rho^3)}{(1 - \rho)^4} .
```

Com carga 0,8 elas são 24 e 1.976. Uma espera vale $1/82$ de uma independente, o erro padrão sai 9 vezes pequeno demais, e o
intervalo que prometeu 95% contém a média em 17% das vezes.

A cura é ter observações que sejam mesmo independentes. Com **replicações independentes** o programa roda a fila 20 vezes, cada
vez com outros números aleatórios. Cada execução dá um número, a média dela depois do aquecimento, e os 20 números entram num
intervalo t. A outra maneira é uma execução longa cortada em 20 **lotes**, cada um tão longo que os vizinhos quase não importam.

### Exemplo resolvido

Mil experimentos com 40.000 clientes cada, com carga 0,8, em que a espera média é 4. Cada receita recebe os mesmos clientes, e
todas prometem 95% (`python -m queueing mistakes`):

| Receita | Média dos centros | Meia largura | Contém a média |
|---|---:|---:|---:|
| uma execução, cada espera como independente | 3,9842 | 0,04766 | 18,40% |
| 200 execuções curtas, desde a sala vazia | 3,4989 | 0,30012 | 12,50% |
| 20 execuções, desde a sala vazia | 3,9372 | 0,43463 | 91,10% |
| 20 execuções, depois de um aquecimento | 3,9873 | 0,48528 | 92,30% |
| uma execução, um aquecimento, 20 lotes | 3,9872 | 0,44604 | 93,20% |

O primeiro intervalo está no lugar certo e é dez vezes estreito demais. O segundo tem uma largura honesta em volta de um lugar
errado. O terceiro só é melhor porque as execuções dele são mais longas. Os dois últimos estão certos, e ainda abaixo de 95%:
2.000 clientes são poucos para essa carga, e as médias de execuções tão curtas pendem para um lado. Com 20.000 clientes em cada
execução são 94,60% (`coverage`).

### Quanto tempo é o bastante

A variância de uma média no tempo pode ser calculada para esta cadeia, sem simular. Para o número de clientes dentro da M/M/1 ela
é perto de $v_L / T$ num tempo longo $T$, com $v_L = 2\rho(1 + \rho) / (\mu (1 - \rho)^4)$. Os clientes que um intervalo de ±5% de
$L$ pede crescem como $1/(1 - \rho)^2$:

| Carga | $L$ | Clientes do aquecimento | Clientes para ±5% |
|---:|---:|---:|---:|
| 0,5 | 1 | 32 | 18.440 |
| 0,8 | 4 | 363 | 138.293 |
| 0,9 | 9 | 1.714 | 583.902 |
| 0,95 | 19 | 7.414 | 2.397.071 |
| 0,99 | 99 | 197.014 | 61.156.025 |

Perto de 1, uma simulação que parece longa não diz quase nada. Uma fórmula, onde existe, diz na hora. A simulação é para as filas
sem fórmula, e as que têm uma são onde ela é testada.

## A fila na frente de uma CPU

Processos que esperam por uma CPU são clientes de um atendente, as rajadas são os tempos de atendimento, e *o primeiro que chega é
o primeiro atendido* é a ordem da fila. O programa lê os arquivos do escalonador de CPU e dá os mesmos tempos. As outras políticas
de [Escalonamento de CPU](../../operating-systems/notes/cpu-scheduling.pt-BR.md) mudam quem espera. O que elas não mudam, fora o
preço das trocas de contexto, é o trabalho que chega, e a carga com ele.

## Erros comuns

- Ler uma carga de 90% como "10% de folga". A espera ali é de nove atendimentos, e com 95% é de dezenove.
- Calcular $1{,}96 s / \sqrt n$ com esperas vizinhas. O sinal disso é outra semente, cujo resultado fica a muitas meias larguras
  dali.
- Curar o começo vazio com mais execuções. O intervalo fica mais estreito em volta do mesmo lugar errado.
- Parar a simulação no meio e tirar a média só dos clientes que já saíram. Os que ainda estão dentro tendem a ser os que esperam
  mais. Aqui cada cliente que conta é seguido até o fim.
- Esquecer a regra dos empates. Com tempos em minutos inteiros eles acontecem o tempo todo.
- Escolher a semente cujo intervalo contém a teoria. De intervalos certos de 95%, um em vinte erra.

## Confira o que aprendeu

1. No exemplo resolvido, o cliente 3 precisa de 3 minutos. O que muda na tabela se forem 2? (D3 fica no minuto 7, quando os dois
   balcões estão livres, e no minuto 8 não sobra nenhuma saída para empatar.)
2. Com uma carga de 0,5, quanto é a espera da M/M/1, em atendimentos? E com dois balcões e a mesma carga? (Um, e um terço.)
   Compare com `theory --arrival-rate 0.5 --servers 1` e com `theory --arrival-rate 1 --servers 2`.
3. Uma máquina nova tem o mesmo tempo médio e metade da variância de uma exponencial. Quanto cai a espera? (De $(1 + 1)/2$ para
   $(1 + 0{,}5)/2$: um quarto.)
4. Por que o intervalo de `compare --loads 0.9` tem uma meia largura quatro ou cinco vezes a de `--loads 0.8`, com os mesmos
   clientes? (A variância da média tem $(1 - \rho)^4$ embaixo: 35.901 no lugar de 1.976, com uma raiz 4,3 vezes maior.)

## Referências

- CHWIF, L.; MEDINA, A. C. Modelagem e simulação de eventos discretos: teoria & aplicações. 2. ed. Autores, 2007. Para projetos de
  simulação, do modelo à análise dos resultados.
- FREITAS FILHO, P. J. Introdução à modelagem e simulação de sistemas: com aplicações em Arena. 2. ed. Visual Books, 2008. Para o
  mesmo assunto, com um pacote de simulação.
- FUJIMOTO, R. M. Parallel and distributed simulation systems. Wiley, 2000. Para uma lista de eventos espalhada por vários
  computadores.
- KENDALL, D. G. Stochastic processes occurring in the theory of queues and their analysis by the method of the imbedded Markov
  chain. The Annals of Mathematical Statistics, 24(3), 338-354, 1953. Para a notação e a M/G/1.
- LITTLE, J. D. C. A proof for the queuing formula: $L = \lambda W$. Operations Research, 9(3), 383-387, 1961. Para a lei.
- POLLACZEK, F. Über eine Aufgabe der Wahrscheinlichkeitstheorie. I. Mathematische Zeitschrift, 32(1), 64-100, 1930. Para a espera
  da M/G/1.
- MORSE, P. M. Stochastic properties of waiting lines. Journal of the Operations Research Society of America, 3(3), 255-261, 1955.
  Para o tempo em que uma fila esquece.
- DALEY, D. J. The serial correlation coefficients of waiting times in a stationary single server queue. Journal of the Australian
  Mathematical Society, 8(4), 683-699, 1968. Para quanto as esperas vizinhas se parecem.
- WOLFF, R. W. Poisson arrivals see time averages. Operations Research, 30(2), 223-231, 1982. Para o passo da M/G/1 que diz o que
  uma chegada vê.
- WHITT, W. Planning queueing simulations. Management Science, 35(11), 1341-1366, 1989. Para o tamanho de uma execução antes de
  fazê-la.
- WHITT, W. Asymptotic formulas for Markov processes with applications to simulation. Operations Research, 40(2), 279-291, 1992.
  Para a variância de uma média no tempo.

Onde e quando cada item foi conferido está nas [referências de probabilidade e
estatística](../../docs/references/probability-and-statistics.md). O artigo de Little está nas [referências de sistemas
operacionais](../../docs/references/operating-systems.md).
