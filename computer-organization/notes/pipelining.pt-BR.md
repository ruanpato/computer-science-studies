[English](pipelining.md) · **Português**

# O pipeline de cinco estágios

Um processador pode começar uma instrução antes de a da frente terminar, como quem despeja a massa da segunda
panqueca enquanto a primeira recebe a calda. Cada instrução demora o mesmo que antes, e mais delas terminam por
segundo. O problema começa quando uma instrução precisa de algo que a da frente ainda não entregou: um valor, ou a
resposta sobre para onde o programa vai. Este texto acompanha esse problema ciclo a ciclo, com os números que um
modelo deste repositório dá.

**Antes de ler:** [um processador em vários ciclos](multicycle-processor.pt-BR.md), para o caminho de dados e os
ciclos por instrução, e as instruções RISC-V de
[RISC-V: acesso à memória, recursão e a pilha](riscv-memory-and-recursion.pt-BR.md). A última parte usa a
[memória cache](cache-memory.pt-BR.md).
**Neste repositório:** o [simulador de pipeline](../pipeline-simulator/README.pt-BR.md), que desenhou todos os diagramas
abaixo, e os [programas](../pipeline-simulator/programs/README.pt-BR.md) dele. O que um conjunto de instruções faz para
que estes estágios sejam possíveis está em [RISC e CISC](risc-and-cisc.pt-BR.md).

## Cinco estágios

O trabalho de uma instrução é cortado em cinco partes, cada uma com o seu hardware:

| Estágio | Nome | O que faz | O que usa |
|---|---|---|---|
| IF | busca | lê a instrução no endereço do contador de programa | a memória de instruções |
| ID | decodificação | descobre qual é a instrução e lê os registradores dela | o banco de registradores |
| EX | execução | soma, compara ou calcula um endereço | a ULA |
| ME | memória | lê ou escreve dados | a memória de dados |
| WB | escrita | põe o resultado no registrador | o banco de registradores |

Entre dois estágios há um **registrador de pipeline**, com o nome dos dois: IF/ID, ID/EX, EX/MEM e MEM/WB. A cada
borda do relógio os registradores guardam o que o estágio anterior produziu, e toda instrução anda um estágio. Para
que a instrução encontre com ela tudo de que precisa, os registradores levam os valores e também os dados da própria
instrução, como o número do registrador que ela vai escrever três ciclos depois.

```mermaid
flowchart LR
    IF[IF] --> R1[[IF/ID]] --> ID[ID] --> R2[[ID/EX]] --> EX[EX] --> R3[[EX/MEM]] --> ME[ME] --> R4[[MEM/WB]] --> WB[WB]
    WB -->|o banco de registradores| ID
```

### O ganho ideal

A primeira instrução termina no ciclo 5, e cada uma das outras um ciclo depois. Para $n$ instruções,

```math
\text{ciclos} = n + 4
```

Suponha que os cinco estágios levem 300, 200, 250, 300 e 150 picossegundos. Um processador que faz a instrução inteira
num ciclo de relógio precisa de um ciclo de 1200 ps. Com um pipeline, o ciclo só tem de caber o estágio mais lento,
300 ps. Para muitas instruções o ganho tende a

```math
\lim_{n \to \infty} \frac{1200 \cdot n}{300 \cdot (n + 4)} = 4
```

É 4 e não 5 porque os estágios não são iguais. O tempo de uma instrução até cresce, de 1200 para
$5 \cdot 300 = 1500$ ps: um pipeline melhora quantas instruções terminam por segundo, e não quanto demora cada uma.

O que estraga a conta ideal é um **conflito** (hazard): um ciclo em que uma instrução não pode seguir. O número médio
de ciclos por instrução, o **CPI**, diz o tamanho do estrago:

```math
\text{CPI} = \frac{\text{ciclos}}{n} \approx 1 + \frac{\text{ciclos perdidos}}{n}
```

## Conflitos de dados

Uma instrução está na decodificação enquanto a da frente ainda está na execução. Se ela lê o registrador que a outra
escreve, o banco de registradores ainda tem o valor velho.

### Esperar

O remédio simples é segurar a instrução na decodificação até que os operandos estejam no banco de registradores. Os
estágios da frente seguem, e o lugar que se abre na execução recebe uma **bolha**, uma instrução que não faz nada.

O banco de registradores ajuda um pouco: escreve na primeira metade do ciclo e lê na segunda. Uma instrução pode então
estar na decodificação no mesmo ciclo em que a outra está na escrita. A espera depende de quantas instruções há entre
as duas:

| Instruções no meio | Ciclos de espera |
|---|---|
| 0 | 2 |
| 1 | 1 |
| 2 ou mais | 0 |

### Exemplo resolvido

Em `chain`, cada um de `add`, `sub` e `xor` usa o resultado da instrução anterior. Uma instrução que espera aparece em
minúsculas:

```text
$ python -m pipesim diagram chain --no-forwarding
chain
Operands: without forwarding
Predictor: not-taken (never taken)

                         1  2  3  4  5  6  7  8  9 10 11 12 13 14 15 16
   1 addi a7, zero, 10  IF ID EX ME WB
   2 addi t0, zero, 5      IF ID EX ME WB
   3 add t1, t0, t0           IF ID id id EX ME WB
   4 sub t2, t1, t0              IF if if ID id id EX ME WB
   5 xor t3, t2, t1                       IF if if ID id id EX ME WB
   6 ecall                                         IF if if ID EX ME WB
...
16 cycles = 6 instructions + 4 to fill the pipeline + 6 waiting for operands + 0 lost to branches, jumps and caches
```

O `add` (3) espera na decodificação nos ciclos 5 e 6, e lê `t0` no ciclo 6, quando o `addi` (2) está em WB. A instrução
de trás espera na busca ao mesmo tempo. Três instruções dependentes, dois ciclos cada: $6 + 4 + 6 = 16$.

### Adiantamento

O resultado do `addi` existe muito antes de chegar ao banco de registradores: a ULA o calculou em EX. O
**adiantamento** (forwarding) leva esse resultado de um registrador de pipeline direto para a entrada da ULA. Para um
registrador `r` que a instrução em execução lê:

```text
se r é x0:                                  o valor é 0
senão, se a instrução em ME escreve r:      pegar o resultado dela em EX/MEM
senão, se a instrução em WB escreve r:      pegar o valor dela em MEM/WB
senão:                                      usar o que a decodificação leu
```

A ordem importa. Se as duas instruções escrevem `r`, a que está em ME é a mais nova, e o valor certo é o dela.

```text
$ python -m pipesim step chain --from 6 --cycles 1
...
Cycle 6
  stage  instruction          what it does
  IF     #6 ecall             0x00400014
  ID     #5 xor t3, t2, t1
  EX     #4 sub t2, t1, t0    result 0x00000005
  ME     #3 add t1, t0, t0    passes on
  WB     #2 addi t0, zero, 5  t0 = 0x00000005
  > #4 takes t1 from EX/MEM, the result of #3
  > #4 takes t0 from MEM/WB, the result of #2
...
```

Com adiantamento, `chain` leva $6 + 4 = 10$ ciclos.

### A leitura que o adiantamento não salva

Uma leitura da memória tem o seu valor no fim de ME, quando a instrução logo atrás já está no fim de EX. Um valor não
volta no tempo, então essa instrução espera um ciclo:

```text
$ python -m pipesim diagram load-use
load-use
Operands: with forwarding
Predictor: not-taken (never taken)

                         1  2  3  4  5  6  7  8  9 10
   1 addi a7, zero, 10  IF ID EX ME WB
   2 lui t0, 0x10010       IF ID EX ME WB
   3 lw t1, 0(t0)             IF ID EX ME WB
   4 add t2, t1, t1              IF ID id EX ME WB
   5 ecall                          IF if ID EX ME WB
...
```

Este é o **conflito de leitura e uso** (load-use hazard). A decodificação o detecta comparando os registradores que lê
com o que uma leitura em EX vai escrever. Quem escreve o código, uma pessoa ou um compilador, pode preencher esse ciclo
com uma instrução que não precise do valor, como faz o programa `load-gap`.

### No código

No simulador, `Pipeline._must_wait`, em
[pipesim/pipeline.py](../pipeline-simulator/pipesim/pipeline.py), decide se a decodificação segura a instrução. Ela roda
depois que as instruções da frente andaram, então `me` é a que acabou de sair de EX. Sem as linhas que contam a história
do ciclo, é assim:

```python
for older in (self.me, self.wb):
    if not older or older.instruction.destination not in sources:
        continue
    if self.forwarding and not (older is self.me and older.instruction.late):
        continue
    return True
return False
```

`late` é verdadeiro para as instruções cujo valor vem do estágio de memória. Sem adiantamento, as duas instruções
`older` são motivo de espera; com ele, só uma `late` logo à frente.

## Conflitos de controle

O estágio de busca precisa do endereço da próxima instrução em todo ciclo. Um desvio condicional só compara os seus
registradores em EX, dois ciclos depois de ser buscado. Enquanto isso a busca segue um palpite. Se o palpite estava
errado, as duas instruções atrás do desvio viram bolhas: um **descarte** (flush). Elas não fizeram mal nenhum, já que
nada escreve um registrador ou a memória antes de ME.

```text
$ python -m pipesim diagram branch-taken
branch-taken
Operands: with forwarding
Predictor: not-taken (never taken)

                                  1  2  3  4  5  6  7  8  9 10
   1 addi a7, zero, 10           IF ID EX ME WB
   2 beq zero, zero, 0x00400010     IF ID EX ME WB
   3 addi t0, zero, 1                  IF ID --
   4 addi t1, zero, 2                     IF --
   5 addi t2, zero, 3                        IF ID EX ME WB
   6 ecall                                      IF ID EX ME WB
...
```

Quantos ciclos se perdem depende de quando o processador fica sabendo:

| O que aconteceu | Quando a busca é corrigida | Ciclos perdidos |
|---|---|---|
| um desvio com palpite de não tomado, e não tomado | nunca | 0 |
| um desvio com palpite de tomado, e tomado | em ID, que soma o deslocamento ao endereço | 1 |
| um desvio com palpite errado | em EX, que compara | 2 |
| `jal` | em ID | 1 |
| `jalr`, cujo destino está num registrador | em EX | 2 |

Um processador também pode comparar na decodificação, com um comparador próprio ali. Um palpite errado custa então 1
ciclo, e em troca o desvio espera por um valor que a instrução logo à frente ainda está calculando.

### Dar palpites

Um preditor **estático** diz sempre o mesmo sobre um desvio: nunca tomado, sempre tomado, ou tomado quando volta, porque
um desvio para trás costuma fechar um laço.

Um preditor **dinâmico** lembra. Ele tem uma tabela de contadores pequenos, e os bits de baixo do endereço do desvio
escolhem um. Com um bit, o contador é o último resultado. Com dois bits, ele conta de 0 a 3, sobe quando o desvio é
tomado e desce quando não é, e o palpite é tomado a partir de 2:

```mermaid
stateDiagram-v2
    direction LR
    s0: 0, não tomado
    s1: 1, não tomado
    s2: 2, tomado
    s3: 3, tomado
    s0 --> s1: tomado
    s1 --> s2: tomado
    s2 --> s3: tomado
    s3 --> s3: tomado
    s3 --> s2: não tomado
    s2 --> s1: não tomado
    s1 --> s0: não tomado
    s0 --> s0: não tomado
```

### Exemplo resolvido

Em `nested-loops`, um laço de três voltas roda dentro de um laço de quatro, e os dois testam no fim. O desvio de dentro é
tomado, tomado, não tomado, quatro vezes. Os contadores começam no maior valor que ainda diz não tomado: 0 com um bit,
1 com dois. Na tabela, T é tomado e N é não tomado.

| Volta do laço de fora | 1 | | | 2 | | | 3 | | | 4 | | |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| resultado | T | T | N | T | T | N | T | T | N | T | T | N |
| um bit, antes | 0 | 1 | 1 | 0 | 1 | 1 | 0 | 1 | 1 | 0 | 1 | 1 |
| o palpite está | errado | certo | errado | errado | certo | errado | errado | certo | errado | errado | certo | errado |
| dois bits, antes | 1 | 2 | 3 | 2 | 3 | 3 | 2 | 3 | 3 | 2 | 3 | 3 |
| o palpite está | errado | certo | errado | certo | certo | errado | certo | certo | errado | certo | certo | errado |

Um bit erra duas vezes em cada volta: quando o laço acaba, e quando recomeça, porque o último resultado foi o do fim. Dois
bits sobrevivem ao fim do laço: o 3 vai para 2, que ainda diz tomado. São 8 palpites errados contra 5. O desvio de fora,
com os resultados T, T, T, N, soma 2 a cada um. Dos 16 desvios, um bit acerta 6 e dois bits acertam 9:

```text
$ python -m pipesim predictors nested-loops
Operands: with forwarding; 64 counters

Conditional branches guessed right
  program       branches    taken  not-taken    taken  backward  one-bit  two-bit
  nested-loops        16  68.75 %    31.25 %  68.75 %   68.75 %  37.50 %  56.25 %
  all                 16             31.25 %  68.75 %   68.75 %  37.50 %  56.25 %

Cycles
  program       instructions  not-taken  taken  backward  one-bit  two-bit
  nested-loops            39         65     64        64       69       66
  all                     39         65     64        64       69       66
```

Os dois desvios deste programa fecham um laço, então dizer sempre tomado erra só uma vez por laço, e nenhum contador ganha
disso. Outros desvios pulam alguma coisa, ou saem de um laço pelo começo dele, e vão para o outro lado: nos
[dezoito programas](../pipeline-simulator/README.pt-BR.md#preditores-de-desvio) do simulador, dois bits acertam 82,36 %
dos desvios, e dizer sempre tomado acerta 39,68 %.

### Saber para onde ir

Um palpite certo de tomado ainda perdeu um ciclo, porque só a decodificação conhece o destino. Um **buffer de destinos de
desvio** (branch target buffer) é uma tabela no estágio de busca, do endereço de uma instrução para o lugar aonde ela foi
da última vez. Se o endereço buscado está na tabela, a busca seguinte já vai para o destino. Um laço com palpite certo
então não perde nada:

```text
$ python -m pipesim diagram countdown --predictor two-bit --btb 16
...
   3 addi t0, t0, -1                 IF ID EX ME WB
   4 bne t0, zero, 0x00400008           IF ID EX ME WB
   5 ecall                                 IF ID --
   6 (no instruction)                         IF --
   7 addi t0, t0, -1                             IF ID EX ME WB
   8 bne t0, zero, 0x00400008                       IF ID EX ME WB
   9 addi t0, t0, -1                                   IF ID EX ME WB
  10 bne t0, zero, 0x00400008                             IF ID EX ME WB
...
```

Na primeira vez o desvio não está na tabela e custa 2 ciclos. Depois o `addi` segue o `bne` sem intervalo. A tabela compara
o endereço inteiro, porque o destino de outra instrução mandaria o programa para o lugar errado.

## Caches num pipeline

IF e ME usam a memória no mesmo ciclo, para instruções diferentes. Uma memória com uma porta só faria um esperar pelo
outro, um **conflito estrutural**. Duas caches, uma para instruções e uma para dados, resolvem.

Uma falta na cache de instruções segura só a IF: as instruções da frente seguem, e bolhas vão atrás delas. Uma falta na
cache de dados segura ME, e ninguém ultrapassa uma instrução parada ali, então IF, ID e EX param também. Se cada falta
espera $p$ ciclos,

```math
\text{CPI} \le 1 + \frac{4 + s + b + p \cdot (m_I + m_D)}{n}
```

em que $s$ são as esperas por operandos, $b$ os ciclos perdidos com desvios e saltos, e $m_I$ e $m_D$ as faltas de cada
cache. É um limite e não uma igualdade porque as esperas se sobrepõem: enquanto uma leitura espera em ME, uma falta na
cache de instruções continua sendo atendida, e só a mais longa das duas se sente. Um palpite errado também pode encurtar
uma falta da busca.

### Exemplo resolvido

A ordenação por seleção dos exercícios de RISC-V roda 1078 instruções. Com o preditor de 2 bits, 512 bytes de cache de
instruções e 256 de dados, e $p = 10$, o simulador conta $s = 87$, $b = 307$, $m_I = 34$ e $m_D = 12$. O limite dá
$1078 + 4 + 87 + 307 + 460 = 1936$ ciclos. A execução leva 1803, um CPI de 1,673: as 12 faltas de dados custam os seus 120
ciclos, e as 34 de instruções custam 207 dos 340 que custariam sozinhas.

## Erros comuns

- Esperar cinco vezes a velocidade de cinco estágios. O estágio mais lento define o relógio, e os conflitos somam ciclos.
- Contar uma espera de 3 ciclos para a instrução depois da que escreve o seu operando. São 2 quando o banco de
  registradores escreve na primeira metade do ciclo e lê na segunda.
- Achar que o adiantamento acaba com toda espera. O uso de um valor lido da memória na instrução seguinte ainda espera.
- Pegar o valor de MEM/WB quando os dois registradores de pipeline têm um para o mesmo registrador. A instrução mais nova
  é a que está em ME.
- Adiantar um resultado cujo destino é `x0`. Ele é jogado fora, e a próxima instrução tem de ler 0.
- Julgar um preditor só pela parte de palpites certos. O que conta são os ciclos: um palpite certo de tomado ainda pode
  custar um, e programas com poucos desvios ganham pouco.

## Confira você mesmo

1. Quantos ciclos `load-gap` leva sem adiantamento? Conte as esperas pela tabela deste texto e confira com
   `python -m pipesim diagram load-gap --no-forwarding`.
2. Um contador de 2 bits está em 3. Depois de quantos resultados não tomados seguidos o palpite dele muda? E a partir de 0,
   quantos tomados?
3. Dê dez voltas ao laço de dentro de `nested-loops`, em vez de três. Quantos dos seus 40 desvios cada um de `taken`,
   `one-bit` e `two-bit` erra? Conte antes. Depois mude uma cópia do programa, monte-a como diz o
   [README dos programas](../pipeline-simulator/programs/README.pt-BR.md) e rode com cada `--predictor`.
4. Por que um caminho errado pode trazer um bloco para a cache de instruções, e por que isso nunca muda o que o programa
   imprime?

## Referências

- PATTERSON, David A.; HENNESSY, John L. Computer organization and design RISC-V edition: the hardware software
  interface. 2nd ed. Morgan Kaufmann/Elsevier, 2021. O capítulo sobre o processador: os cinco estágios e os registradores
  deles, o adiantamento, o conflito de leitura e uso e os desvios.
- HENNESSY, John L.; PATTERSON, David A. Arquitetura de computadores: uma abordagem quantitativa. 5. ed.
  Rio de Janeiro: Elsevier, 2014. O apêndice sobre pipelining, e o custo de cada conflito em ciclos por instrução.
- SMITH, James E. A study of branch prediction strategies. In: 25 years of the international symposia on computer
  architecture (selected papers). New York: ACM, 1998. p. 202-215. DOI 10.1145/285930.285980. Estratégias estáticas e
  tabelas de contadores, comparadas pela parte de palpites certos.
- LEE; SMITH. Branch prediction strategies and branch target buffer design. Computer, v. 17, n. 1, p. 6-22, 1984. DOI
  10.1109/MC.1984.1658927. A tabela de destinos, e o que ela guarda.
- RISC-V International. The RISC-V Instruction Set Manual: unprivileged ISA. O que cada instrução faz; não diz nada sobre
  estágios, que ficam por conta do processador.
