[English](multicycle-processor.md) · **Português**

# Um processador em vários ciclos

Um processador é um circuito que lê as suas próprias ordens de uma memória. Ele tem duas partes: um caminho de dados, com
registradores e a aritmética entre eles, e uma unidade de controle, uma máquina de estados que diz o que o caminho de
dados faz em cada ciclo de clock. Este texto constrói um com um só registrador de trabalho, o acumulador, e acompanha as
instruções dele ciclo a ciclo.

**Antes de ler:** [circuitos combinacionais](combinational-circuits.pt-BR.md) e
[circuitos sequenciais e máquinas de estados](sequential-circuits.pt-BR.md).
**Neste repositório:** a [CPU de acumulador](../accumulator-cpu/README.pt-BR.md), em VHDL; os registradores e o somador de
que ela é feita, em [circuitos sequenciais](../sequential-circuits/README.pt-BR.md). Processadores com muitos
registradores, vistos pelos programas deles, estão em [assembly MIPS](mips-calling-convention.pt-BR.md) e
[RISC-V](riscv-memory-and-recursion.pt-BR.md), e [RISC e CISC](risc-and-cisc.pt-BR.md) os compara com este.

## Onde estão os operandos

Uma soma tem dois operandos e um resultado, ou seja, três lugares. Os conjuntos de instruções diferem em quantos deles uma
instrução cita:

| Tipo | `total = total + number` | Lugares citados por uma soma |
|---|---|---|
| registradores (MIPS, RISC-V) | `lw t0, total`, `lw t1, number`, `add t0, t0, t1`, `sw t0, total` | três registradores |
| acumulador | `LOAD total`, `ADD number`, `STORE total` | um endereço: o acumulador W é o outro operando e o resultado |

Com um acumulador, a instrução é curta e o processador é pequeno. Os valores de que um programa precisa logo depois vão para
a memória e voltam, já que só há um lugar para guardá-los. No programa que soma os números de 1 a 100, cargas e
armazenamentos levam cerca de metade dos ciclos.

### A instrução como uma palavra

As instruções desta máquina têm 16 bits: um opcode (4), um modo (2) e um operando (10). O modo diz como ir do operando ao
valor:

- **imediato**: o operando é o valor. Ele tem dez bits, e o sinal dele preenche os outros seis, então os valores vão de
  $-512$ a $511$;
- **direto**: o operando é o endereço do valor;
- **indireto**: o operando é o endereço de uma palavra que tem o endereço do valor. Essa palavra é um ponteiro: somar 1 a ela
  leva ao próximo elemento de uma lista.

### Exemplo resolvido

`ADD number`, com `number` no endereço 15, no modo direto:

| Campo | Significado | Bits |
|---|---|---|
| opcode | `ADD` é 3 | `0011` |
| modo | direto | `01` |
| operando | 15 | `0000001111` |

Juntos, `0011 0100 0000 1111`, ou `340F`. Essa é a palavra que a listagem do montador mostra.

## O caminho de dados

Os registradores são os de que uma instrução precisa entre duas bordas do clock:

| Registrador | O que guarda |
|---|---|
| PC | o endereço da próxima instrução |
| IR | a instrução que está rodando |
| MAR | o endereço do operando dela |
| MDR | a palavra que veio desse endereço |
| W | o acumulador |

Entre eles só há portas: a ULA, que combina W com o operando, e um somador para PC. Um lugar que pode receber o valor por mais
de um caminho tem um seletor, e cada registrador tem um sinal de carga. Os seletores e os sinais de carga são os **sinais de
controle**. Um conjunto de valores para eles diz o que um ciclo de clock faz, como "MAR ← o operando de IR".

### Por que vários ciclos

Uma soma com uma palavra da memória usa a memória duas vezes, para a instrução e para o operando, e a memória tem uma porta só.
Um ciclo único para tudo precisaria de duas memórias, e de um clock tão lento quanto a instrução mais lenta. Com um ciclo por
passo, a memória e a ULA são usadas de novo e de novo, o clock cabe no **passo** mais longo, e as instruções curtas terminam
antes. O preço é um lugar para guardar o resultado de cada passo, e é por isso que IR, MAR e MDR existem.

## A unidade de controle

A unidade de controle é uma [máquina de estados](sequential-circuits.pt-BR.md#máquinas-de-estados-finitos). Toda instrução começa
nos mesmos dois estados:

1. `fetch`: a palavra em PC vai para IR, e PC segue para o próximo endereço;
2. `decode`: o operando vai para MAR, precise a instrução dele ou não, enquanto o opcode e o modo escolhem o próximo estado.

Depois cada tipo tem os seus:

| Tipo | Estados depois de decode |
|---|---|
| aritmética com um imediato | `execute` |
| aritmética, direto | `read_operand`, `execute` |
| aritmética, indireto | `read_pointer`, `read_operand`, `execute` |
| `STORE`, direto | `write_word` |
| `JUMP`, ou uma condição que vale | `jump` |
| uma condição que não vale | nenhum |

### Exemplo resolvido

Uma volta do laço de `sum` começa no ciclo 6, com `LOAD total` e `ADD number`. `total` está no endereço 16, `number` no 15, e os
registradores são os de **depois** de cada ciclo:

| Ciclo | Estado | O que carrega | PC | IR | MAR | MDR | W |
|---|---|---|---|---|---|---|---|
| 6 | `fetch` | IR ← palavra 2, PC ← 3 | 3 | `1410` | 15 | 0 | 100 |
| 7 | `decode` | MAR ← 16 | 3 | `1410` | 16 | 0 | 100 |
| 8 | `read_operand` | MDR ← palavra 16 | 3 | `1410` | 16 | 0 | 100 |
| 9 | `execute` | W ← MDR | 3 | `1410` | 16 | 0 | 0 |
| 10 | `fetch` | IR ← palavra 3, PC ← 4 | 4 | `340F` | 16 | 0 | 0 |
| 11 | `decode` | MAR ← 15 | 4 | `340F` | 15 | 0 | 0 |
| 12 | `read_operand` | MDR ← palavra 15 | 4 | `340F` | 15 | 100 | 0 |
| 13 | `execute` | W ← W + MDR | 4 | `340F` | 15 | 100 | 100 |

`./run computer-organization/accumulator-cpu run step sum` imprime a mesma execução, com os registradores como estão **durante** cada
ciclo.

### Custo

Se um programa roda $n_i$ instruções do tipo $i$ e cada uma leva $c_i$ ciclos, com um período de clock $T$:

$$
\text{ciclos} = \sum_i n_i c_i, \qquad \text{CPI} = \frac{\sum_i n_i c_i}{\sum_i n_i}, \qquad \text{tempo} = \text{ciclos} \cdot T
$$

CPI é o número de ciclos por instrução. Uma volta do laço de `sum` tem `LOAD`, `ADD`, `STORE`, `LOAD`, `SUB #1`, `STORE`, `JZERO`, que não
é tomado, e `JUMP`:

$$
4 + 4 + 3 + 4 + 3 + 3 + 2 + 3 = 26 \text{ ciclos}, \qquad \text{CPI} = 26 / 8 = 3{,}25
$$

### No código

[`control_unit.vhd`](../accumulator-cpu/hardware/control_unit.vhd) começa todo estado com todos os sinais em 0, e cada estado liga os de
que precisa:

```vhdl
when read_operand =>
    control.memory_read <= '1';
    control.load_mdr <= '1';
    following <= execute;
```

[`datapath.vhd`](../accumulator-cpu/hardware/datapath.vhd) tem a outra ponta de cada sinal, como
`address <= pc when control.address_from_pc = '1' else mar;`.

## Multiplicar e dividir em passos

Um circuito que multiplica 16 bits num ciclo só é grande. O método de lápis e papel precisa só de um somador e de dois
deslocamentos: para cada 1 nos bits de $b$, some $a$, dobrado tantas vezes quanto a posição desse bit.

```math
a \cdot b = \sum_{i} b_i \, (a \cdot 2^i)
```

| Passo | $a$ | $b$ | último bit de $b$ | total |
|---|---|---|---|---|
| 1 | 13 | 6 = `110` | 0 | 0 |
| 2 | 26 | 3 = `11` | 1 | 26 |
| 3 | 52 | 1 = `1` | 1 | 78 |

A divisão também vai bit a bit, a partir do topo do dividendo. Cada passo desce um bit para o resto. Se o divisor cabe, ele é
subtraído, e o bit do quociente é 1. O quociente entra em $a$ pela direita enquanto o dividendo sai pela esquerda. Para $13 / 4$ em
quatro bits:

| Passo | Desce | Resto com ele | 4 cabe | Resto | $a$ depois do passo |
|---|---|---|---|---|---|
| | | | | 0 | `1101` |
| 1 | 1 | 1 | não | 1 | `1010` |
| 2 | 1 | 3 | não | 3 | `0100` |
| 3 | 0 | 6 | sim | 2 | `1001` |
| 4 | 1 | 5 | sim | 1 | `0011` |

O quociente é `0011` = 3 e o resto é 1. Com sinais, os passos usam os valores absolutos, e os sinais vêm no fim: o quociente é negativo
quando os sinais diferem, e o resto fica com o sinal do dividendo, para que $x = q \cdot y + r$ continue valendo. $-7 / 2$ dá $-3$, com
resto $-1$.

A unidade de controle espera os passos num estado só, `iterate`. Quando a unidade diz que terminou, W carrega nesse mesmo ciclo, o que é
uma saída que depende de uma entrada: uma saída de Mealy.

## Rotinas sem pilha

`CALL` tem de guardar o endereço para onde voltar. Esta máquina o escreve na primeira palavra da rotina e continua na segunda. A rotina
termina com `JUMP (routine)`, um desvio indireto por essa palavra.

Uma rotina que chama outra funciona, já que cada uma tem a sua palavra. Uma que chama a si mesma não: a segunda chamada escreve por cima
do primeiro endereço de retorno. Uma pilha resolve isso dando um lugar novo a cada chamada, como na
[convenção de chamada do RISC-V](riscv-memory-and-recursion.pt-BR.md).

## Dispositivos como endereços

Um processador não precisa de uma instrução para um teclado ou uma tela. Se um circuito observa o endereço, ele pode responder a uma
carga, ou receber um armazenamento, no lugar da memória: isso é **entrada e saída mapeada em memória**. Aqui os últimos 16 endereços são
de dispositivos, e o circuito compara os seis bits de cima com uns:

```vhdl
device <= '1' when address(address'high downto 4) = device_page else '0';
```

Ler um endereço desses pode mudar alguma coisa. Cada carga do console tira um caractere, então duas cargas do mesmo endereço dão valores
diferentes. É por isso que a unidade de controle tem um sinal `memory_read`, que só é 1 quando a palavra vai ser usada.

## Erros comuns

- **Ler um registrador no ciclo que o carrega.** Ele ainda tem o valor antigo; o novo está lá no ciclo seguinte. Em `fetch`, o endereço é o
  PC antigo, embora PC esteja sendo somado.
- **Esquecer que PC já andou.** Quando `CALL` roda, PC aponta para a próxima instrução, que é exatamente o endereço para onde voltar.
- **Estender um número com zeros.** `#-3` é `1111111101` em dez bits. Com zeros à esquerda ele vira 1021.
- **Tomar dados por instruções.** Eles estão na mesma memória, e nada os marca. Um programa que passa do fim executa as suas variáveis;
  aqui uma palavra com zero é `HALT`, que para a maioria desses acidentes.

## Teste-se

1. Quantos ciclos leva `LOAD (pointer)`, e que registrador muda em cada um?
2. Codifique `SUB #1` e `JUMP (add_ten)`, com `add_ten` no endereço 70. Confira com o comando `list`.
3. Siga $11 / 3$ em quatro bits, como na tabela de cima.
4. O que mudaria na unidade de controle se a memória desse a palavra uma borda do clock depois do endereço?
5. Os quadrados de 1 a 10 podem ir para uma lista com `MUL` ou só com somas. Qual dos dois programas leva menos ciclos no comando `count`, e
   por quê?

## Referências

- PATTERSON, David A.; HENNESSY, John L. Organização e projeto de computadores. 3. ed. Rio de Janeiro: Campus, 2005. Para o caminho de
  dados e o controle de um processador multiciclo, e para a multiplicação e a divisão em passos.
- HARRIS, David M.; HARRIS, Sarah L. Digital design and computer architecture. Morgan Kaufmann/Elsevier, 2007. Para um processador
  multiciclo construído a partir dos seus registradores, com a descrição dele em VHDL.
- STALLINGS, William. Arquitetura e organização de computadores. 8. ed. São Paulo: Pearson, 2010. Para os modos de endereçamento, o ciclo
  de instrução e a entrada e saída.
- MONTEIRO, Mario A. Introdução à organização de computadores. 5. ed. Rio de Janeiro: LTC, 2007. Para o ciclo de instrução e os
  registradores de um processador, em português.

Veja as [referências de organização de computadores](../../docs/references/computer-organization.md).
