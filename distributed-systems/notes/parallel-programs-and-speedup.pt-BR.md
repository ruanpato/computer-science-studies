[English](parallel-programs-and-speedup.md) · **Português**

# Programas paralelos e o ganho deles

Vários trabalhadores podem dividir um cálculo, e então ele deveria levar menos tempo. Quanto menos dá para calcular, até certo
ponto, antes de alguém olhar o relógio: a partir das partes que só um trabalhador pode fazer, do trabalho que um algoritmo paralelo
faz duas vezes e do que precisa ser mandado de um lado para o outro. Este texto faz isso para dois problemas, dos quais um se divide
sozinho e o outro parece não se dividir de jeito nenhum.

**Antes de ler:** threads, corridas de dados e barreiras ([Sincronizar
threads](../../operating-systems/notes/synchronisation.pt-BR.md)), e o que uma cache faz ([Memória
cache](../../computer-organization/notes/cache-memory.pt-BR.md)). **Neste repositório:** a [multiplicação de matrizes e a soma de
prefixos em paralelo](../parallel-speedup/README.pt-BR.md), de onde vêm todos os exemplos, e uma iteração cujas threads se encontram
numa barreira ([média iterativa](../../operating-systems/iterative-averaging/README.pt-BR.md)).

## Dois tipos de trabalhador

As **threads** vivem num processo só e veem a mesma memória. Nada precisa ser mandado: cada uma lê a entrada onde ela está e escreve a
sua parte do resultado onde ela tem de ficar. O preço é que uma pode atrapalhar a outra. Duas threads que tocam o mesmo lugar, das
quais pelo menos uma escreve, sem nada que as ponha em ordem, têm uma **corrida de dados**, e o programa deixa de ter significado.

Os **processos** têm cada um a sua memória. Eles não podem ter uma corrida, porque ninguém consegue tocar no que é do outro. O que um
precisa e outro tem precisa viajar numa **mensagem**, também quando os dois rodam no mesmo computador, onde uma mensagem é uma cópia.
Em vários computadores, só restam as mensagens.

```mermaid
flowchart LR
    subgraph shared["threads: uma memória"]
        direction TB
        m[("a, b, c")]
        t0["thread 0"] --- m
        t1["thread 1"] --- m
        t2["thread 2"] --- m
    end
    subgraph messages["processos: uma memória para cada um"]
        direction TB
        p0["processo 0<br/>a, b, c"]
        p1["processo 1<br/>as suas linhas de a, b"]
        p2["processo 2<br/>as suas linhas de a, b"]
        p0 -- "linhas de a, b inteira" --> p1
        p0 -- "linhas de a, b inteira" --> p2
        p1 -- "linhas de c" --> p0
        p2 -- "linhas de c" --> p0
    end
```

O **OpenMP** é para threads: diretivas num programa sequencial dizem que partes uma equipe de threads roda. O **MPI** é para
processos: o mesmo programa é iniciado muitas vezes, cada cópia pergunta o seu número, o *rank*, e elas conversam por chamadas de uma
biblioteca.

### Nos dois: quem faz o quê

O trabalho é cortado em partes, e o tamanho da maior delas decide quanto tempo leva. Com $n$ itens e $p$ trabalhadores, sejam
$q = \lfloor n / p \rfloor$ e $r = n \bmod p$. Os primeiros $r$ trabalhadores pegam $q + 1$ itens, e os outros, $q$:

```text
trabalhador w:  primeiro = w × q + min(w, r)     quantos = q + 1 se w < r, senão q
```

Com 10 linhas e 4 trabalhadores, as partes têm 3, 3, 2 e 2 linhas e começam nas linhas 0, 3, 6 e 8. Ninguém tem duas a mais do que
outro. Com 2 linhas e 5 trabalhadores, três deles não têm o que fazer, e o programa precisa lidar com isso também.

Isso é certo quando todos os itens levam o mesmo tempo e todos os trabalhadores são igualmente rápidos. Se não são, um escalonamento
**dinâmico** entrega porções pequenas, e quem termina pede a próxima. No código, os dois são os ramos de `multiply_openmp`
([matrix_openmp.c](../parallel-speedup/src/matrix_openmp.c)), e a fórmula é `split` ([split.h](../parallel-speedup/src/split.h)).

## Ganho e eficiência

Sejam $T_1$ o tempo do programa sequencial e $T_p$ o do paralelo com $p$ trabalhadores.

```math
S_p = \frac{T_1}{T_p} \qquad\qquad E_p = \frac{S_p}{p}
```

$S_p$ é o **ganho** (*speedup*) e $E_p$ é a **eficiência**, a parte do tempo dos trabalhadores que serviu para alguma coisa. $T_1$ é o
tempo de um bom programa sequencial, e não o do paralelo com um trabalhador só, que faz coisas de que um programa sequencial não
precisa.

Exemplo: 100 ms em sequência, e 28,75 ms com 4 threads. O ganho é $100 / 28{,}75 = 3{,}48$ e a eficiência é $`3{,}48 / 4 = 87\%`$.

Há dois jeitos de acrescentar trabalhadores:

- **escalabilidade forte:** o problema fica igual, e se quer a resposta mais cedo;
- **escalabilidade fraca:** o problema cresce com os trabalhadores, de modo que cada um tenha tanto a fazer quanto antes. Quer-se
  uma resposta maior no mesmo tempo.

## A lei de Amdahl

Suponha que uma parte $f$ do tempo sequencial não possa ser dividida, e que o resto possa, perfeitamente. Então

```math
T_p = f T_1 + \frac{(1 - f) T_1}{p} \qquad\qquad S_p = \frac{1}{f + \dfrac{1 - f}{p}} < \frac{1}{f}
```

Com $`f = 5\%`$, 4 trabalhadores dão $1 / (0{,}05 + 0{,}95 / 4) = 3{,}48$, e nenhum número de trabalhadores dá mais do que 20. O
`speedup limits` imprime:

```text
              Amdahl's law, with a serial part of
  workers       1 %      5 %     10 %     25 %
        4      3.88      3.48      3.08      2.29
       16     13.91      9.14      6.40      3.37
       64     39.26     15.42      8.77      3.82
     1024     91.18     19.64      9.91      3.99
```

### No sentido contrário

Os ganhos medidos dizem que parte serial os explicaria. Resolvida para $f$, a lei dá a **fração serial determinada pelo experimento**,
de Karp e Flatt:

```math
e = \frac{\dfrac{1}{S_p} - \dfrac{1}{p}}{1 - \dfrac{1}{p}}
```

Para 3,48 com 4 trabalhadores, isso é $(0{,}2875 - 0{,}25) / 0{,}75 = 0{,}05$. O valor para um $p$ só diz pouco, e a sequência para
muitos deles diz bastante. Se $e$ fica igual enquanto $p$ cresce, uma parte fixa do programa é serial, como na lei. Se $e$ cresce, a
perda vem de algo que cresce com os trabalhadores, como as mensagens ou uma memória que eles dividem.

Para ter um $f$ só a partir de muitas medidas, escreva a lei como $1/S_p - 1/p = f (1 - 1/p)$. É uma reta que passa pela origem e cuja
inclinação é $f$, e os mínimos quadrados dão

```math
f = \frac{\sum x_p y_p}{\sum x_p^2} \qquad \text{com } x_p = 1 - \frac{1}{p},\quad y_p = \frac{1}{S_p} - \frac{1}{p}
```

Isso é `fit_amdahl`, em [stats.c](../parallel-speedup/src/stats.c).

### Quando o problema cresce

Gustafson olhou para o mesmo programa pelo outro lado. Muitas vezes a parte serial não cresce com o problema, e mais trabalhadores
existem para resolver problemas maiores. Seja $s$ a parte serial do tempo *do programa paralelo*. Um trabalhador sozinho precisaria de
$s + (1 - s) p$ vezes esse tempo para o mesmo trabalho, de modo que o **ganho escalado** é $p - s (p - 1)$, uma reta sem teto. Com
$`s = 5\%`$ e 64 trabalhadores ele é 60,85, enquanto a lei de Amdahl dá 15,42. Os dois estão certos: falam de problemas diferentes.

## Multiplicar matrizes

$c = a b$ para matrizes de $n \times n$: cada elemento é uma soma de $n$ produtos.

```math
c_{ij} = \sum_{k=0}^{n-1} a_{ik} b_{kj}
```

Nenhum elemento de $c$ precisa de outro, e por isso as linhas de $c$ podem ser entregues aos trabalhadores, que precisam das mesmas
linhas de $a$ e de $b$ inteira. O trabalho são $n^3$ produtos, e nada é feito duas vezes. O limite do ganho é $p$, desde que $p$ divida
$n$. Com 7 linhas e 3 trabalhadores, alguém tem 3 linhas, e o limite é $7 / 3 = 2{,}33$.

### O que custam as mensagens

Com MPI, o processo 0 tem as matrizes. Ele manda as linhas de $a$ para os processos delas (*scatter*) e $b$ inteira para todos
(*broadcast*), e recebe de volta as linhas de $c$ (*gather*). São uns $n^2$ números para $a$, $n^2$ para cada processo com $b$, e $n^2$
para $c$, contra $n^3 / p$ produtos para cada processo. Se um número leva o tempo $\beta$ para ser mandado e um produto leva o tempo
$\gamma$, então

```math
\frac{\text{mensagens}}{\text{produtos}} \approx \frac{\beta n^2}{\gamma n^3 / p} = \frac{\beta}{\gamma} \cdot \frac{p}{n}
```

vezes um fator pequeno, que depende de como o *broadcast* é feito. As mensagens pesam menos em matrizes maiores e mais com mais
processos. Por isso a "parte serial" deste programa não é uma constante, e é por constante que a lei de Amdahl a toma.

### A ordem dos laços

Um programa sequencial mais rápido vem primeiro. Os três laços podem ser aninhados em qualquer ordem. Duas delas, para uma matriz
guardada linha por linha:

```text
para i, j: para k: c[i][j] += a[i][k] × b[k][j]      por uma coluna de b: cada passo fica n números adiante
para i, k: para j: c[i][j] += a[i][k] × b[k][j]      por uma linha de b: cada passo é o próximo número
```

Uma cache carrega linhas de 64 bytes, que são 8 doubles. Ao longo de uma linha da matriz, sete de cada oito números já estão lá, e o
processador vê as próximas linhas chegando. Por uma coluna, cada passo precisa de outra linha da cache, e quando $n$ linhas não cabem
nela, elas já foram embora antes de a próxima coluna as querer. Se o comprimento de uma linha da matriz é uma potência de dois, é pior
ainda, porque muitas dessas linhas disputam os mesmos poucos lugares da cache.

A segunda ordem ainda percorre $b$ inteira para cada linha de $c$. Quando $b$ não cabe na cache, ela vem de mais longe a cada vez. A
**blocagem** (ou *tiling*) corta $b$ em ladrilhos que cabem, e usa um ladrilho para todas as linhas antes de ir para o próximo:

```text
para cada ladrilho de b, com as linhas K e as colunas J:
    para i: para k em K: para j em J: c[i][j] += a[i][k] × b[k][j]
```

Aqui os ladrilhos têm 64 linhas de 512 números, 256 KiB. Os produtos são os mesmos, e um ladrilho carregado uma vez é usado $n$ vezes.

### Os mesmos bits

A soma de doubles é arredondada depois de cada adição, de modo que outra ordem das adições pode dar outros bits. Nos três laços deste
trabalho, um elemento recebe os seus produtos na ordem $k = 0, 1, 2, \dots$, também quando há ladrilhos no meio, porque os ladrilhos vão
de cima para baixo. E um elemento é calculado por um trabalhador só, do primeiro produto ao último. Por isso o programa sequencial, as
threads e os processos dão os mesmos bits, e os testes podem exigir exatamente isso.

## A soma de prefixos

A **soma de prefixos**, ou *scan*, troca cada número pela soma dele com todos os anteriores: $y_i = x_0 + x_1 + \dots + x_i$.

```text
x   6 2 1 6 8 3 9 5 1 5 3 7 5 9 9
y   6 8 9 15 23 26 35 40 41 46 49 56 61 70 79
```

O laço é `y[i] = y[i - 1] + x[i]`. Cada passo precisa do anterior, e parece que nada pode ser dividido. Mas a adição é **associativa**: a
soma de um bloco inteiro pode ser calculada sem saber o que está à esquerda dele, e acrescentada depois.

### Em dois passos

Corte o vetor em um bloco a mais do que o número de threads.

1. Cada thread calcula a soma de um bloco, menos a do último. O primeiro bloco não tem nada à esquerda, e por isso a thread dele já
   escreve as somas de prefixos.
2. Uma thread acumula essas somas, que são só $p$. Aí cada bloco sabe a soma de tudo o que está à sua esquerda.
3. Cada thread pega um bloco, menos o primeiro, e escreve as somas de prefixos dele, começando pelo que está à esquerda.

O `speedup explain` mostra isso para 4 threads:

```text
              block 0     block 1     block 2     block 3     block 4
  numbers     6 2 1       6 8 3       9 5 1       5 3 7       5 9 9
  step 1      6 8 9       sum 17      sum 15      sum 15
              (thread 0)  (thread 1)  (thread 2)  (thread 3)
  between                 left: 9     left: 26    left: 41    left: 56
  step 2                  15 23 26    35 40 41    46 49 56    61 70 79
                          (thread 0)  (thread 1)  (thread 2)  (thread 3)
```

Há uma barreira depois do passo 1 (*step 1*) e outra depois das somas do meio (*between*), porque o passo seguinte lê o que os outros
escreveram.

### O limite

Os blocos têm $n / (p + 1)$ números, e cada thread trata de um em cada passo. São $2n / (p + 1)$ adições, uma depois da outra, contra
$n$ no laço:

```math
S_p \le \frac{n}{2n / (p + 1)} = \frac{p + 1}{2}
```

No exemplo, 15 adições viram 24, das quais 6 ficam uma depois da outra: 2,5 vezes mais rápido com 4 threads, e isso é o melhor que pode
acontecer quando toda adição leva o mesmo tempo.

Não é bem assim. Na soma de um bloco a ordem é livre, e o compilador soma dois números com uma instrução e não guarda nada. As somas de
prefixos esperam uma pela outra, e cada uma é guardada. Se o passo 1 não levasse tempo nenhum, o limite seria $p + 1$. Com poucas threads e
um vetor que está nas caches, o ganho do programa fica entre os dois.

A metade não é culpa do programa. Snir mostrou que uma soma de prefixos feita de $s$ adições, cuja cadeia mais longa tem $d$ delas, tem
$s + d \ge 2n - 2$. No tempo de $d$ adições, $p$ trabalhadores fazem no máximo $p d$ delas, de modo que $(p + 1) d \ge 2n - 2$. Os dois
passos ficam a poucas adições do melhor que existe.

Nada disto é serial, e ainda assim as medidas parecem mostrar uma parte serial. Ponha $S_p = (p + 1) / 2$ na fórmula de Karp e Flatt:

```math
e = \frac{\dfrac{2}{p + 1} - \dfrac{1}{p}}{1 - \dfrac{1}{p}} = \frac{1}{p + 1}
```

Uma execução perfeita com 4 threads parece ter uma parte serial de 20 %, e uma com 16, de 5,9 %. Um valor de $e$ que *cai* com mais
trabalhadores é o sinal de um algoritmo que faz mais trabalho do que o sequencial.

### Com processos

Um processo fica com o seu bloco nos dois passos, porque passá-lo adiante custaria mais do que economiza. Então há $p$ blocos, e o limite
são $2n/p$ adições, $S_p \le p / 2$. Dois processos nunca são mais rápidos do que o laço: o segundo precisa esperar pela soma do
primeiro.

O passo do meio também é uma soma de prefixos, com um número para cada processo. Há vários jeitos:

- **uma corrente:** cada processo espera pelo vizinho da esquerda, acrescenta a sua soma e conta ao vizinho da direita. São $p - 1$
  mensagens, e cada uma espera pela anterior.
- **dobrar a distância:** na primeira rodada cada processo manda a sua soma ao processo que está 1 à direita, depois ao que está 2 à
  direita, depois 4, e assim por diante. Depois da rodada com a distância $d$, cada um tem a soma dos $2d$ processos que terminam
  nele. Depois de $\lceil \log_2 p \rceil$ rodadas, ele tem tudo.

```text
              process 0   process 1    process 2    process 3
  step 1      sum 15      sum 25       sum 16       waits
  from 1                  +15 = 40     +25 = 41     +16 = 16
  from 2                               +15 = 56     +40 = 56
  between     left: 0     left: 15     left: 40     left: 56
```

```mermaid
flowchart LR
    subgraph r0["somas"]
        a0["15"]
        a1["25"]
        a2["16"]
        a3["0"]
    end
    subgraph r1["depois da distância 1"]
        b0["15"]
        b1["40"]
        b2["41"]
        b3["16"]
    end
    subgraph r2["depois da distância 2"]
        c0["15"]
        c1["40"]
        c2["56"]
        c3["56"]
    end
    a0 --> b1
    a1 --> b2
    a2 --> b3
    b0 --> c2
    b1 --> c3
```

Na rodada com a distância $d$, $p - d$ processos mandam algo. Com 4 processos são $3 + 2 = 5$ mensagens em 2 rodadas, contra 3 mensagens
em 3 rodadas na corrente. Com 1024 processos são 10 rodadas contra 1023. A biblioteca também tem essa operação: `MPI_Scan`. Ela diz o que
sai, e não como é feito.

Dobrar também serve para o vetor inteiro, com cada número no papel de um processo. É o algoritmo de Hillis e Steele, para uma máquina
com tantos processadores quantos são os números. Ele faz umas $n \log_2 n$ adições, e por isso não serve com poucos trabalhadores:
primeiro os blocos, e dobrar só entre eles.

### Quando não compensa

Uma adição leva menos tempo do que mandar o número que é somado. Se o vetor começa no processo 0 e precisa terminar lá, $2n$ números
viajam e se economizam $n$ adições. Nenhum número de processos muda isso. O programa com MPI serve quando os blocos já estão com os
processos, porque foram feitos ou lidos lá.

As threads não mandam nada, mas os números precisam vir da memória. Todos os núcleos a dividem, e um núcleo que só soma já é rápido o
bastante para mantê-la ocupada. Quando o vetor é maior do que as caches, mais threads esperam pela mesma memória, e o ganho fica baixo
por melhor que seja o algoritmo.

### Inteiros e doubles

O algoritmo agrupa as adições por blocos, o que só é permitido porque

```math
(x + y) + z = x + (y + z)
```

Para inteiros de 64 bits que dão a volta, isso vale sempre, e todo número de trabalhadores dá os mesmos bits. Para doubles, não vale. Com
$2^{53}$, 1 e 1, a soma da esquerda para a direita é $2^{53}$, porque $2^{53} + 1$ é arredondado de volta para $2^{53}$, duas vezes. Se os
dois uns se encontram primeiro, a soma é $2^{53} + 2$. O `speedup rounding` roda o algoritmo em um milhão de doubles aleatórios:

```text
  blocks  results with other bits  largest difference  last result
       1                        0            0.00e+00  -1331.89501627269
       4                   524288            3.41e-11  -1331.89501627265
      16                   917504            6.00e-11  -1331.89501627263
```

Nada está errado com nenhum deles. Mas o resultado depende do número de threads, e um teste não pode exigir bits iguais. É por isso que
este trabalho soma inteiros.

## O que as leis deixam em aberto

- **A memória.** As leis contam trabalho, como se ler fosse de graça.
- **O trabalho não é todo igual.** Uma adição de ordem livre pode ser feita duas ou quatro de cada vez. Uma que espera pelo último
  resultado, não.
- **A comunicação** cresce com os trabalhadores, e a parte serial da lei de Amdahl não.
- **Os núcleos não são todos iguais.** Alguns processadores têm núcleos rápidos e lentos, e dois processadores lógicos podem dividir
  um núcleo. O 16º trabalhador traz então menos do que o segundo.
- **As caches crescem com os núcleos.** Cada núcleo tem um pouco de cache só dele. Um problema que não cabe em uma pode caber em
  quatro, e o ganho pode ser maior do que $p$.
- **O calor.** Um processador roda mais rápido quando só um núcleo está ocupado, o que deixa $T_1$ mais curto do que seria justo.

## Achar corridas de dados

Uma corrida não precisa aparecer. O programa errado pode dar a resposta certa mil vezes, porque as threads por acaso estavam na ordem
certa. O **Helgrind** não olha para a resposta. Ele acompanha cada acesso à memória e cada operação que põe as threads em ordem, e diz
quando dois acessos não estão em ordem nenhuma, aconteça o que tiver acontecido desta vez.

Ele precisa conhecer essas operações, e conhece as das threads POSIX. A biblioteca de OpenMP que vem com o GCC tem as suas próprias,
feitas de instruções atômicas e chamadas de sistema, e o Helgrind toma as barreiras dela por nada. Os testes deste trabalho ligam o
programa a uma pequena biblioteca que faz o mesmo com threads POSIX
([openmp_on_pthreads.c](../parallel-speedup/tests/openmp_on_pthreads.c)). Aí não sobra nenhuma corrida, e aparece uma quando se tira
uma barreira de propósito. Uma verificação que nunca achou nada não mostrou que consegue achar.

## Erros comuns

- **Comparar com um programa sequencial lento.** Com os laços do livro no papel de $T_1$, tudo parece rápido.
- **Tomar o programa paralelo com um trabalhador pelo sequencial.** Na soma de prefixos, dois passos com um trabalhador levariam
  $2n$ adições, e todo ganho pareceria duas vezes melhor.
- **Deixar as cópias fora do tempo** sem dizer isso. Os dois tempos interessam, e dizem coisas diferentes.
- **Contar com um ganho de $p$** para um algoritmo que faz mais trabalho do que o laço.
- **Acreditar numa medida só.** Outros programas também rodam. A mediana de várias execuções, e a mais rápida e a mais lenta delas,
  dizem quanto acreditar.
- **Testar um ganho.** Ele depende da máquina e do que mais ela faz. Os resultados e as contagens do trabalho, não.
- **Duas threads que escrevem lado a lado.** Os lugares são diferentes, de modo que não é uma corrida, mas eles dividem uma linha da
  cache, que então viaja entre os núcleos. É o *false sharing*. Aqui cada thread conta numa variável própria e entrega a contagem no
  fim.

## Confira você mesmo

1. Um programa leva 60 s, dos quais 6 s leem um arquivo. Quanto 10 trabalhadores podem ganhar no máximo, e qual é o máximo de todos?
2. Os ganhos com 2, 4 e 8 trabalhadores são 1,8, 2,9 e 3,9. Calcule $e$ para cada um. A culpa é de uma parte serial fixa?
3. Faça à mão a soma de prefixos de `3 1 4 1 5 9` com 2 threads. Quantas adições cada uma faz? O
   `speedup explain --size 6 --workers 2` mostra o mesmo para outros números.
4. Por que o limite da soma de prefixos com dois processos é 1, e com duas threads é 1,5?
5. De quantas mensagens precisam uma corrente e o método de dobrar com 6 processos, e em quantas rodadas? O
   `speedup join --workers 6` as conta.
6. Tire a linha com `#pragma omp barrier` de `scan_openmp.c`. Com que frequência o programa dá um resultado errado, e com que
   frequência o Helgrind acha a corrida?

## Referências

Onde cada entrada foi conferida está nas [referências de sistemas distribuídos](../../docs/references/distributed-systems.md).

- AMDAHL, G. M. Validity of the single processor approach to achieving large scale computing capabilities. In: AFIPS Spring Joint
  Computer Conference, 1967. O argumento por trás da lei.
- GUSTAFSON, J. L. Reevaluating Amdahl's law. Communications of the ACM, 31(5), 1988. O ganho escalado, em duas páginas.
- KARP, A. H.; FLATT, H. P. Measuring parallel processor performance. Communications of the ACM, 33(5), 1990. A fração serial a
  partir de medidas, e como lê-la.
- HILLIS, W. D.; STEELE, G. L. Data parallel algorithms. Communications of the ACM, 29(12), 1986. Dobrar a distância.
- LADNER, R. E.; FISCHER, M. J. Parallel prefix computation. Journal of the ACM, 27(4), 1980. Com quão poucas adições uma soma de
  prefixos rápida consegue.
- SNIR, M. Depth-size trade-offs for parallel prefix computation. Journal of Algorithms, 7(2), 1986. O limite das adições e da
  cadeia mais longa delas.
- BLELLOCH, G. E. Scans as primitive parallel operations. IEEE Transactions on Computers, 38(11), 1989. Para que servem as somas de
  prefixos.
- LAM, M. S.; ROTHBERG, E. E.; WOLF, M. E. The cache performance and optimizations of blocked algorithms. In: ASPLOS IV, 1991. Os
  ladrilhos, e os tamanhos para os quais não ajudam.
- GOLDBERG, D. What every computer scientist should know about floating-point arithmetic. ACM Computing Surveys, 23(1), 1991. Por
  que a ordem das adições importa.
- MESSAGE PASSING INTERFACE FORUM. MPI: a message-passing interface standard, version 4.1. As operações coletivas.
- OPENMP ARCHITECTURE REVIEW BOARD. OpenMP application programming interface, version 5.2. As diretivas.
