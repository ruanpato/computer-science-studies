[English](multilevel-machine.md) · **Português**

# Um computador em níveis

Ninguém escreve um jogo com transistores. Entre a pessoa e o circuito há uma pilha de máquinas, cada uma feita com a de
baixo e mais simples de usar que ela. Um programa de um nível não sabe nada dos níveis de baixo. Este texto desce a pilha
com uma linha de C, da linguagem até as portas lógicas, e diz quais projetos deste repositório moram em cada nível.

**Antes de ler:** [circuitos combinacionais](combinational-circuits.pt-BR.md) e
[RISC-V: acesso à memória, recursão e a pilha](riscv-memory-and-recursion.pt-BR.md).
**Neste repositório:** quase tudo de [organização de computadores](../README.pt-BR.md), os
[compiladores](../../compilers/README.pt-BR.md) e os [sistemas operacionais](../../operating-systems/README.pt-BR.md); o
trabalho que confere o código citado aqui é [conjuntos de instruções](../instruction-sets/README.pt-BR.md).

## Seis níveis

| Nível | Máquina | As "instruções" dela | Como roda no nível de baixo |
|---|---|---|---|
| 5 | linguagem de alto nível | comandos e expressões: C, Tatu, Scheme | um compilador traduz, ou um interpretador roda |
| 4 | linguagem de montagem (assembly) | um nome por instrução da máquina, e rótulos | um montador traduz |
| 3 | sistema operacional | as instruções do nível 2, e chamadas de sistema | o nível 2 roda as instruções comuns, e o sistema atende as chamadas |
| 2 | conjunto de instruções (ISA) | palavras de 32 bits: `add`, `lw`, `beq` | o processador executa cada uma |
| 1 | microarquitetura | transferências entre registradores, uma vez por ciclo de relógio | o controle liga os sinais dos circuitos |
| 0 | lógica digital | portas lógicas e flip-flops | é o circuito |

Há dois jeitos de descer um nível:

- **tradução**: o programa inteiro vira outro, do nível de baixo, que depois roda sozinho. Compiladores e montadores fazem
  isso;
- **interpretação**: um programa, ou um circuito, do nível de baixo lê cada instrução e faz o que ela diz. O processador faz
  isso com as palavras do nível 2, e um simulador como o RARS também.

O nível 3 é uma mistura. Um programa num sistema operacional ainda usa as instruções do processador, sem ninguém no meio. Só
as chamadas de sistema, e o que o sistema faz por trás, como a memória virtual, são novas.

Os níveis 5 e 4 são de quem resolve um problema, e os de baixo rodam principalmente programas dos outros. Por isso a troca da
tradução pela interpretação acontece por ali. É um costume e não uma lei: o interpretador de Scheme deste repositório roda
o nível 5 por interpretação.

### Os projetos deste repositório

```mermaid
flowchart TB
    subgraph L5[Nível 5: linguagens de alto nível]
        direction LR
        C[versões em C dos exercícios] ~~~ TATU[Tatu e o compilador dela] ~~~ SCHEME[interpretador de Scheme]
    end
    subgraph L4[Nível 4: assembly]
        direction LR
        MIPS[exercícios e campo minado em MIPS] ~~~ RV[exercícios de RISC-V] ~~~ ST[triângulos de Stirling]
    end
    subgraph L3[Nível 3: sistema operacional]
        direction LR
        CPUS[escalonamento da CPU] ~~~ PAGE[substituição de páginas] ~~~ THREADS[threads e semáforos]
    end
    subgraph L2[Nível 2: conjunto de instruções]
        direction LR
        ISA[largest, em dois conjuntos] ~~~ IMG[imagens do simulador de pipeline]
    end
    subgraph L1[Nível 1: microarquitetura]
        direction LR
        PIPE[pipeline de cinco estágios] ~~~ CACHE[simulador de cache] ~~~ ACC[processador com acumulador]
    end
    subgraph L0[Nível 0: lógica digital]
        direction LR
        COMB[somadores e código Gray] ~~~ SEQ[registradores e máquinas de estados]
    end
    L5 -->|compilado, ou interpretado| L4
    L4 -->|montado| L3
    L3 -->|as chamadas são atendidas, o resto roda direto| L2
    L2 -->|interpretado pelo controle| L1
    L1 -->|feito de| L0
```

| Nível | Trabalhos |
|---|---|
| 5 | as versões em C dos programas [MIPS](../mips/c-versions/README.pt-BR.md) e [RISC-V](../riscv/c-versions/README.pt-BR.md), [Tatu](../../compilers/tatu-language/README.pt-BR.md), o [interpretador de Scheme](../../programming-languages/scheme-interpreter/README.pt-BR.md) |
| do 5 ao 4 | o [front end](../../compilers/front-end/README.pt-BR.md), a [análise semântica](../../compilers/semantic-analysis/README.pt-BR.md) e o [back end](../../compilers/back-end/README.pt-BR.md) do compilador de Tatu |
| 4 | [MIPS](../mips/README.pt-BR.md), [RISC-V](../riscv/README.pt-BR.md), os [triângulos de Stirling](../stirling-triangles/README.pt-BR.md) |
| 3 | [escalonamento da CPU](../../operating-systems/cpu-scheduling/README.pt-BR.md), [substituição de páginas](../../operating-systems/page-replacement/README.pt-BR.md), um [shell](../../operating-systems/unix-shell/README.pt-BR.md), e os programas com [threads](../../operating-systems/README.pt-BR.md) |
| 2 | [conjuntos de instruções](../instruction-sets/README.pt-BR.md), as [imagens](../pipeline-simulator/programs/README.pt-BR.md) do simulador de pipeline |
| 1 | o [simulador de pipeline](../pipeline-simulator/README.pt-BR.md), o [simulador de cache](../cache-simulator/README.pt-BR.md), o [processador com acumulador](../accumulator-cpu/README.pt-BR.md) |
| 0 | [sistemas digitais](../digital-systems/README.pt-BR.md), [circuitos sequenciais](../sequential-circuits/README.pt-BR.md) |

O processador com acumulador atravessa a pilha sozinho: tem um montador (do 4 ao 2), um conjunto de instruções (2), um
caminho de dados com a sua unidade de controle (1), e é escrito em VHDL, sobre registradores e um somador (0).

## Uma linha, de cima até embaixo

### Nível 5: a linguagem

`swap`, da versão em C dos exercícios de RISC-V, começa lendo um elemento de um vetor:

<!-- from: computer-organization/riscv/c-versions/array.c -->
```c
void swap(int32_t *values, int i, int j) {
    int32_t kept = values[i];
```

Há um vetor, um índice e uma variável com tipo. Nenhum registrador aparece, nem o tamanho de um elemento.

### Nível 4: assembly

Na versão RISC-V, a mesma rotina dá nome aos registradores e calcula o endereço: uma palavra tem 4 bytes, então o elemento
$i$ fica $4i$ bytes depois do começo.

<!-- from: computer-organization/riscv/lib/array.s -->
```asm
swap:
        slli    t0, a1, 2
        add     t0, a0, t0              # t0 = the address of element i
...
        lw      t2, 0(t0)
```

`values` agora é `a0`, `i` é `a1`, e `kept` é `t2`. O que ainda é para pessoas são os nomes: das instruções, dos
registradores, e do lugar chamado `swap`.

### Nível 3: o sistema operacional

Nenhuma dessas três instruções precisa do sistema. Um programa o chama para o que não consegue fazer sozinho, como escrever
na tela. `minimum` imprime um número pedindo o serviço 1:

<!-- from: computer-organization/riscv/programs/minimum.s -->
```asm
        mv      a0, s2
        li      a7, 1                   # PrintInt
        ecall
```

`ecall` sai do programa e entra em quem atende as chamadas: aqui o RARS, e num computador o sistema operacional. O programa
vê uma instrução que imprime. Um sistema de verdade também tira às vezes o processador de um programa, para dar a outro, e
move as páginas dele entre a memória e o disco, e o programa não percebe; são os assuntos de
[escalonamento da CPU](../../operating-systems/notes/cpu-scheduling.pt-BR.md) e
[substituição de páginas](../../operating-systems/notes/page-replacement.pt-BR.md).

### Nível 2: o conjunto de instruções

O montador tira os nomes. Cada instrução agora é uma palavra:

<!-- words: computer-organization/riscv/lib/array.s -->

| Instrução | Palavra |
|---|---|
| `slli t0, a1, 2` | `0x00259293` |
| `add t0, a0, t0` | `0x005502b3` |
| `lw t2, 0(t0)` | `0x0002a383` |

A do meio, cortada em campos:

| `funct7` | `rs2` (`t0`, 5) | `rs1` (`a0`, 10) | `funct3` | `rd` (`t0`, 5) | opcode |
|---|---|---|---|---|---|
| 0000000 | 00101 | 01010 | 000 | 00101 | 0110011 |

O manual do conjunto de instruções acaba aqui. Ele diz que a soma dos registradores 10 e 5 vai para o registrador 5, e não
como, nem em quantos ciclos. [RISC e CISC](risc-and-cisc.pt-BR.md) compara o que dois manuais escolhem neste nível.

### Nível 1: a microarquitetura

Num [pipeline de cinco estágios](pipelining.pt-BR.md), o `add` é buscado num ciclo, lê `a0` e `t0` no seguinte, soma no
terceiro, passa pela memória no quarto, e escreve `t0` no quinto. O `slli` está um estágio à frente, e o resultado dele é
pego do registrador entre dois estágios, porque ainda não chegou a `t0`. Nada disso aparece no nível 2: outro processador,
com outros estágios, roda a mesma palavra com o mesmo resultado.

```mermaid
flowchart LR
    W["0x005502b3"] --> D[decodificação: registradores 10 e 5] --> A[somador]
    F[resultado do slli] -->|adiantamento| A
    A --> R[registrador 5]
```

Um processador sem pipeline faz de cada passo um estado. A unidade de controle do processador com acumulador diz o que
acontece no estado que busca uma instrução:

<!-- from: computer-organization/accumulator-cpu/hardware/control_unit.vhd -->
```vhdl
            when fetch =>
                control.address_from_pc <= '1';
                control.memory_read <= '1';
                control.load_ir <= '1';
```

### Nível 0: lógica digital

O somador é um circuito, sem passos e sem instruções. Estes são dois dos quatro bits da soma no somador com antecipação de
vai-um de [sistemas digitais](../digital-systems/README.pt-BR.md), em que `gen` é $x \wedge y$ e `prop` é $x \oplus y$, bit a
bit:

<!-- from: computer-organization/digital-systems/four-bit-adder/lookahead_adder.vhd -->
```vhdl
    sum(0) <= carry_in xor prop(0);
    sum(1) <= ((carry_in and prop(0)) or gen(0)) xor prop(1);
```

### Exemplo resolvido

Digamos que o vetor comece em `0x10010004`, e que $i = 3$. Então o `slli` dá $12$, e o `add` tem de dar `0x10010010`. Nos
quatro bits mais baixos, $0100 + 1100$:

| Bit | 3 | 2 | 1 | 0 |
|---|---|---|---|---|
| $x$ | 0 | 1 | 0 | 0 |
| $y$ | 1 | 1 | 0 | 0 |
| `gen` | 0 | 1 | 0 | 0 |
| `prop` | 1 | 0 | 0 | 0 |
| vai-um que entra no bit | 1 | 0 | 0 | 0 |
| soma, `prop` xor vai-um | 0 | 0 | 0 | 0 |

O vai-um que o bit 2 gera atravessa o bit 3 e sai para os quatro bits seguintes, que passam de 0000 a 0001. É o `1` de
`0x10010010`. Oito blocos assim fazem um somador de 32 bits, e `values[3]` em C virou o nível de alguns fios.

## Para que servem os níveis

- **Cada nível pode mudar sozinho.** Os oito [exercícios de RISC-V](../riscv/README.pt-BR.md) rodam no RARS, que não tem
  pipeline, e no [simulador de pipeline](../pipeline-simulator/README.pt-BR.md) com cinco preditores e qualquer cache, e
  imprimem o mesmo. Os testes do simulador comparam os dois.
- **A fronteira é onde se comparam as coisas.** As versões em C e as em assembly imprimem os mesmos bytes. O compilador de
  Tatu é testado rodando o que ele gera ao lado de um interpretador da mesma linguagem.
- **O desempenho atravessa os níveis.** Os dois percursos de uma matriz nos [traços](../cache-simulator/traces/README.pt-BR.md)
  são o mesmo laço com os índices trocados, e um tem 513 faltas na cache e o outro 129. Nada no nível 5 diz isso.
- **O que é hardware é uma escolha.** Uma função de um nível pode mudar para outro. O RV32I não tem multiplicação, e os
  [exercícios](../riscv/README.pt-BR.md) multiplicam com uma rotina de deslocamentos e somas (nível 4). A extensão M tem
  `mul` (nível 2). O processador com acumulador tem `MUL` como instrução, feita em passos pelo controle (nível 1).

## Erros comuns

- Tomar os níveis por lugares da máquina. Eles são jeitos de descrever a mesma máquina: enquanto `swap` roda, os seis estão
  acontecendo.
- Dizer que um compilador "roda" o programa. Ele traduz, e o que roda é o resultado. Um interpretador roda.
- Pôr assembly e código de máquina num nível só. Um rótulo e uma pseudoinstrução só existem para o montador; depois dele,
  há palavras.
- Achar que o conjunto de instruções diz quanto demora uma instrução. Dois processadores com o mesmo conjunto podem levar
  números diferentes de ciclos para ela.

## Confira você mesmo

1. Em que nível mora cada um destes: um registrador chamado `t0`, o registrador ID/EX, uma tabela de páginas, um `for`, um
   flip-flop?
2. O RARS roda um programa RISC-V num computador cujo processador não é RISC-V. Entre quais níveis ele está, e ele traduz ou
   interpreta?
3. Corte `0x0002a383` em campos e ache o registrador que recebe o valor. Confira com `python -m pipesim show sort`, na
   pasta do simulador de pipeline, que mostra a mesma palavra.
4. Refaça o exemplo resolvido com $i = 4$. Algum vai-um sai dos quatro bits mais baixos?

## Referências

- TANENBAUM, Andrew S. Organização estruturada de computadores. 5. ed. São Paulo: Pearson Prentice Hall, 2007. O livro
  construído em volta destes níveis, com um capítulo para cada um, da lógica digital ao assembly.
- PATTERSON, David A.; HENNESSY, John L. Organização e projeto de computadores. 3. ed. Rio de Janeiro: Campus, 2005. O
  caminho de um programa em C até as palavras, e das palavras ao caminho de dados.
- MONTEIRO, Mario A. Introdução à organização de computadores. 5. ed. Rio de Janeiro: LTC, 2007. As partes de um computador
  e a execução de um programa, em português.
- HARRIS, David M.; HARRIS, Sarah L. Digital design and computer architecture. San Francisco: Morgan Kaufmann/Elsevier,
  2007. O caminho para cima: das portas lógicas a um processador e o assembly dele.

Veja as [referências de organização de computadores](../../docs/references/computer-organization.md).
