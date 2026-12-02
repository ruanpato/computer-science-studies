[English](README.md) · **Português**

# CPU de acumulador

Um computador de 16 bits em VHDL, a partir dos flip-flops: um processador com um registrador de trabalho, o
acumulador, que leva cada instrução por vários ciclos de clock; uma memória; e um console. Um montador transforma
programas em imagens de memória, o GHDL simula o computador rodando esses programas, e o terminal mostra os
registradores ciclo a ciclo. O maior programa é um jogo, com um guaxinim, quatro lanches e um cachorro.

| | |
|---|---|
| Área | [Organização de computadores](../README.pt-BR.md) |
| Linguagem e ferramentas | VHDL-2008, GHDL; Perl 5, só com os módulos que vêm com ele, para o montador, o modelo e a linha de comando |
| Roda em | `vhdl` |

As ferramentas estão em Perl porque ele já vem na imagem do GHDL, ao lado do simulador que elas chamam.

## O que pede

Juntar três exercícios numa máquina só: um conjunto de instruções com acumulador, um circuito dividido em caminho de
dados e unidade de controle, e um processador que roda um programa:

- um conjunto de instruções em que um operando é sempre o acumulador e o outro vem da memória ou da instrução, com
  aritmética, carga de constantes, armazenamento e desvios, o bastante para calcular uma expressão e para somar uma
  sequência;
- o caminho de dados: acumulador, contador de programa, registrador de instrução, ULA e interface com a memória;
- a unidade de controle, como uma máquina de estados com estados de busca, decodificação e execução;
- um montador que grava imagens de memória;
- programas de exemplo, de laços aritméticos a um jogo com entrada e saída mapeadas em memória;
- testbenches para cada bloco e para o computador inteiro rodando os programas.

## O conjunto de instruções

Palavras, endereços e instruções: uma palavra tem 16 bits, em complemento de dois, e é a única unidade da memória. Um
endereço tem 10 bits, então há 1024 deles. Uma instrução é uma palavra:

| Bits | 15 a 12 | 11 e 10 | 9 a 0 |
|---|---|---|---|
| Campo | opcode | modo | operando |

O modo diz o que é o operando. No montador, a forma dele diz o modo:

| Modo | Bits | Como se escreve | O valor da instrução |
|---|---|---|---|
| imediato | `00` | `ADD #5` | o próprio operando, de -512 a 511 |
| direto | `01` | `ADD total` | a palavra naquele endereço |
| indireto | `10` | `ADD (pointer)` | a palavra cujo endereço está nos 10 bits baixos da palavra naquele endereço |

W é o acumulador, $v$ o valor acima, e $a$ o endereço onde o valor está, nos modos direto e indireto. As três últimas
colunas são ciclos de clock.

| Opcode | Nome | O que faz | imediato | direto | indireto |
|---|---|---|---|---|---|
| 0 | `HALT` | para; não tem operando | 2 | | |
| 1 | `LOAD` | $W \leftarrow v$ | 3 | 4 | 5 |
| 2 | `STORE` | palavra em $a \leftarrow W$ | | 3 | 4 |
| 3 | `ADD` | $W \leftarrow W + v$ | 3 | 4 | 5 |
| 4 | `SUB` | $W \leftarrow W - v$ | 3 | 4 | 5 |
| 5 | `MUL` | $W \leftarrow W \cdot v$, os 16 bits baixos | 20 | 21 | 22 |
| 6 | `DIV` | $W \leftarrow W / v$, arredondado na direção do zero | 20 | 21 | 22 |
| 7 | `REM` | $W \leftarrow$ o resto, com o sinal de $W$ | 20 | 21 | 22 |
| 8 | `AND` | $W \leftarrow W$ e $v$, bit a bit | 3 | 4 | 5 |
| 9 | `OR` | $W \leftarrow W$ ou $v$ | 3 | 4 | 5 |
| A | `XOR` | $W \leftarrow W$ ou exclusivo $v$ | 3 | 4 | 5 |
| B | `JUMP` | continua em $a$ | | 3 | 4 |
| C | `JZERO` | continua em $a$ quando $W = 0$ | | 3, ou 2 | 4, ou 2 |
| D | `JNEG` | continua em $a$ quando $W < 0$ | | 3, ou 2 | 4, ou 2 |
| E | `CALL` | palavra em $a \leftarrow$ o endereço da próxima instrução; continua em $a + 1$ | | 3 | 4 |

Um desvio que não é tomado leva 2 ciclos. O opcode F, o modo `11` e um operando imediato onde é preciso um endereço são
ilegais, e param o computador; uma divisão por zero também, e ela deixa W como estava. A aritmética dá a volta em 16 bits
sem avisar.

`CALL` guarda o endereço de retorno na primeira palavra da rotina, e a rotina volta desviando por essa palavra, então não
há pilha:

```text
                CALL add_ten
                ...
add_ten:        .word 0             ; o endereço de retorno vem para cá
                ADD #10
                JUMP (add_ten)
```

Os últimos 16 endereços são dispositivos, e não memória. O montador conhece os nomes deles:

| Endereço | Nome | O que é |
|---|---|---|
| 1008 | `CONSOLE_OUT` | um `STORE` escreve o caractere dos 8 bits baixos |
| 1009 | `CONSOLE_IN` | um `LOAD` pega o próximo caractere da entrada, ou -1 no fim dela |
| 1010 | `RANDOM` | um `LOAD` dá um número de 0 a 32767, que muda a cada ciclo de clock |
| os outros | | são lidos como 0; um `STORE` neles se perde |

### O montador

Uma linha tem um rótulo opcional com dois pontos, uma instrução ou uma diretiva, e um comentário depois de um ponto e
vírgula. Um valor é um número decimal ou `0x`, um caractere como `'a'` ou `'\n'`, um nome, ou uma soma deles, como
`map+WIDTH-1`.

| Diretiva | O que faz |
|---|---|
| `.word a, b` | uma palavra por valor |
| `.string "text"` | uma palavra por caractere, e um zero |
| `.space n` | `n` palavras com zero |
| `.equ NAME valor` | dá um nome a um valor |
| `.include "file.asm"` | lê outro arquivo ali, uma vez |

## O caminho de dados

```mermaid
flowchart LR
    MEM[("memória e dispositivos")]
    PC["PC, 10 bits"]
    IR["IR, 16 bits"]
    MAR["MAR, 10 bits"]
    MDR["MDR, 16 bits"]
    W["W, 16 bits"]
    ADDER["+0 ou +1"]
    ALU["ULA"]
    MD["multiplica e divide, 1 bit por ciclo"]
    OP{"operando"}
    PC -->|endereço| MEM
    MAR -->|endereço| MEM
    MEM -->|palavra lida| IR
    MEM -->|palavra lida| MDR
    MEM -->|ponteiro| MAR
    IR -->|endereço| MAR
    PC --> ADDER
    MAR --> ADDER
    ADDER --> PC
    IR -->|"número, com o sinal estendido"| OP
    MDR --> OP
    OP --> ALU
    OP --> MD
    W --> ALU
    W --> MD
    ALU --> W
    MD --> W
    W -->|palavra a escrever| MEM
    PC -->|"palavra a escrever, numa chamada"| MEM
```

Onde duas setas chegam ao mesmo lugar, um sinal de controle escolhe. Todo registrador tem um sinal de carga, e todos
dividem um clock.

| Entidade | O que faz |
|---|---|
| [`word_register`](hardware/word_register.vhd) | um registrador com sinal de carga, feito do `d_flip_flop` dos circuitos sequenciais |
| [`alu`](hardware/alu.vhd) | as operações de um ciclo; as somas vêm do `signed_adder` dos circuitos sequenciais |
| [`multiply_divide`](hardware/multiply_divide.vhd) | `MUL`, `DIV` e `REM`, em 16 passos cada |
| [`datapath`](hardware/datapath.vhd) | o diagrama de cima |
| [`control_unit`](hardware/control_unit.vhd) | a máquina de estados de baixo |
| [`cpu`](hardware/cpu.vhd) | o caminho de dados e a unidade de controle |
| [`memory`](hardware/memory.vhd) | 1024 palavras, com a imagem de um programa |
| [`random_source`](hardware/random_source.vhd) | o `shift_register` dos circuitos sequenciais, com 16 bits, alimentado pelos próprios bits |
| [`computer`](hardware/computer.vhd) | o processador, a memória e os dispositivos |

O pacote [`cpu_types`](hardware/cpu_types.vhd) tem os tamanhos, os opcodes, os estados e os sinais de controle. Os três
blocos que vêm de outro trabalho estão em [circuitos sequenciais](../sequential-circuits/README.pt-BR.md).

## A unidade de controle

```mermaid
stateDiagram-v2
    [*] --> fetch
    fetch --> decode
    decode --> execute: imediato
    decode --> read_operand: direto
    decode --> read_pointer: indireto
    decode --> write_word: STORE
    decode --> jump: JUMP, ou uma condição que vale
    decode --> save_return: CALL
    decode --> fetch: a condição não vale
    decode --> halted: HALT
    decode --> illegal_stop: não é uma instrução
    read_pointer --> read_operand
    read_pointer --> write_word: STORE
    read_pointer --> jump: desvios
    read_pointer --> save_return: CALL
    read_operand --> execute
    execute --> fetch: um ciclo basta
    execute --> iterate: MUL, DIV, REM
    execute --> divide_stop: divisão por zero
    iterate --> iterate: não terminou
    iterate --> fetch: terminou
    write_word --> fetch
    jump --> fetch
    save_return --> fetch
```

As transições de `decode` para `write_word`, `jump` e `save_return` são as do modo direto.

| Estado | O que o caminho de dados faz no fim do ciclo |
|---|---|
| `fetch` | IR ← palavra em PC; PC ← PC + 1 |
| `decode` | MAR ← operando de IR |
| `read_pointer` | MAR ← palavra em MAR |
| `read_operand` | MDR ← palavra em MAR |
| `execute` | W ← resultado da ULA, ou a unidade iterativa começa |
| `iterate` | um passo; quando termina, W ← o resultado dela |
| `write_word` | palavra em MAR ← W |
| `jump` | PC ← MAR |
| `save_return` | palavra em MAR ← PC; PC ← MAR + 1 |
| `halted`, `illegal_stop`, `divide_stop` | nada, até um clear |

Os sinais da maioria dos estados dependem só do estado, como numa máquina de Moore. Em `execute` e `iterate` eles
dependem também da instrução e de a unidade ter terminado, como numa
[máquina de Mealy](../sequential-circuits/README.pt-BR.md#moore-e-mealy): W carrega no mesmo ciclo que vê `done`.

## Como rodar

### Em container

Na raiz do repositório (veja o [guia de execução](../../docs/running.pt-BR.md) para a primeira configuração):

```sh
./run computer-organization/accumulator-cpu test                # blocos, programas e a comparação com o modelo
./run computer-organization/accumulator-cpu demo                # uma sessão roteirizada, sem entrada
./run computer-organization/accumulator-cpu run run pantry      # joga o jogo
./run computer-organization/accumulator-cpu run run sum         # roda outro programa
./run computer-organization/accumulator-cpu run step sum        # os registradores, ciclo a ciclo
./run computer-organization/accumulator-cpu run step sum --animate   # um ciclo por Enter
./run computer-organization/accumulator-cpu run count primes    # para onde foram os ciclos
./run computer-organization/accumulator-cpu shell               # abre um shell na mesma imagem
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos. `./run <pasta> run` chama `perl tools/acc.pl` e acrescenta
os seus próprios argumentos, daí os dois `run` acima. Um programa é um nome da lista abaixo, ou o caminho de um arquivo
`.asm` a partir desta pasta.

| Comando | O que faz |
|---|---|
| `programs` | lista os programas de exemplo |
| `run PROGRAM` | roda o programa no computador em VHDL, com o terminal como console |
| `step PROGRAM` | uma linha por ciclo de clock; `--from`, `--cycles`, `--animate` e `--delay` escolhem o que mostrar |
| `count PROGRAM` | quantas vezes cada tipo de instrução rodou, e em quantos ciclos |
| `list PROGRAM` | as palavras que o montador faz, ao lado do fonte |
| `emulate PROGRAM` | roda o programa no modelo que os testes usam |
| `check PROGRAM` | roda nos dois e os compara; `--expect W=5050,total=5050` também confere valores |

`--limit N` para qualquer execução depois de N ciclos, e `--no-color` ou a variável `NO_COLOR` desligam as cores.

### Nativo

Nesta pasta, com o GHDL e o Perl instalados:

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | `ghdl` do gerenciador de pacotes, Perl 5 | `sh build.sh`, depois `perl tools/acc.pl run pantry` ou `sh test.sh` |
| macOS | GHDL da página de versões dele; Perl 5 | o mesmo |
| Windows | WSL, com os requisitos do Linux | o mesmo |

Os comandos foram conferidos dentro do container, e não de forma nativa em nenhum sistema. O `acc.pl` chama o GHDL com
`--elab-run`, como pede o back end mcode da imagem.

### Os programas

| Programa | O que mostra | Instruções | Ciclos | Ciclos por instrução |
|---|---|---|---|---|
| [sum](programs/sum.asm) | um laço: os números de 1 a 100 | 903 | 3066 | 3,40 |
| [snack_bill](programs/snack_bill.asm) | uma expressão com constantes e palavras da memória | 197 | 749 | 3,80 |
| [largest](programs/largest.asm) | uma lista lida por um ponteiro | 554 | 1966 | 3,55 |
| [primes](programs/primes.asm) | o crivo de Eratóstenes até 120 | 5124 | 19221 | 3,75 |
| [pantry](programs/pantry.asm) | o jogo, pelos 18 movimentos de um assalto que termina bem | 31530 | 106839 | 3,39 |

[lib.asm](programs/lib.asm) tem as rotinas que eles dividem, que escrevem um texto, um número e o fim de uma linha.

### The Pantry Raid

O guaxinim `R` junta os quatro lanches `*` enquanto o cachorro `D` vagueia no escuro, um passo ao acaso depois de cada
movimento. `w`, `a`, `s` e `d` movem, e `q` desiste; uma linha pode ter vários movimentos. O guaxinim primeiro espera lá
fora por tantas voltas de um laço quanto somam as letras do nome dele. A fonte aleatória muda a cada ciclo de clock, então
outro nome é outra noite, e o mesmo nome com os mesmos movimentos é a mesma noite de novo.

```text
$ ./run computer-organization/accumulator-cpu run run pantry
THE PANTRY RAID
Name of the raccoon: Mochi

###########
#R..#....*#
#.#.#.##..#
#*#...D#.##
#...##...*#
#.#..*.#..#
###########
Snacks left: 4
w a s d, or q: s

###########
#...#....*#
#R#.#.##..#
#*#..D.#.##
#...##...*#
#.#..*.#..#
###########
Snacks left: 4
w a s d, or q: q

The raccoon leaves on tiptoe. 1 moves.
Halted at address 111 (finish+6) after 6050 instructions in 19607 cycles, with W = 4.
```

### Exemplo: uma soma, ciclo a ciclo

```text
$ ./run computer-organization/accumulator-cpu run step sum --from 6 --cycles 11
  cycle  state          PC    IR   MAR   MDR       W  memory        instruction
      6  fetch           2  240F    15  0000     100     2 -> 1410
      7  decode          3  1410    15  0000     100                LOAD total
      8  read_operand    3  1410    16  0000     100    16 -> 0000
      9  execute         3  1410    16  0000     100
     10  fetch           3  1410    16  0000       0     3 -> 340F
     11  decode          4  340F    16  0000       0                ADD number
     12  read_operand    4  340F    15  0000       0    15 -> 0064
     13  execute         4  340F    15  0064       0
     14  fetch           4  340F    15  0064     100     4 -> 2410
     15  decode          5  2410    15  0064     100                STORE total
     16  write_word      5  2410    16  0064     100    16 <- 0064
```

Uma linha tem os registradores como estão durante o ciclo; o que o ciclo carrega aparece no seguinte. `16 -> 0000` é uma
leitura do endereço 16, e `16 <- 0064` uma escrita. PC, MAR, W e endereços estão em decimal, e IR, MDR e as palavras da
memória em hexadecimal.

## Conceitos

- **Acumulador.** Um operando e o resultado são sempre W, então uma instrução cita um endereço só e cabe numa palavra. O
  preço está nas cargas e nos armazenamentos: em `sum`, eles levam 52 % dos ciclos.
- **Caminho de dados e controle.** O caminho de dados tem os registradores e os caminhos entre eles, e a unidade de controle
  decide, em cada ciclo, quais registradores carregam e de onde. O programa é um terceiro nível, na memória.
- **Multiciclo.** Cada ciclo faz uma coisa que cabe nele: um uso da memória, ou um da ULA. As instruções levam quantos
  ciclos precisarem, e uma execução de $n_i$ instruções de cada tipo leva $\sum_i n_i c_i$ ciclos.
- **Multiplicar e dividir em passos.** O produto soma um $a$ dobrado para cada 1 nos bits de $b$. A divisão desce um bit do
  dividendo por vez e subtrai o divisor onde ele cabe. As duas precisam de 16 passos para 16 bits.
- **Dispositivos mapeados em memória.** O console tem um endereço, então `LOAD` e `STORE` bastam para ler e escrever nele.

A explicação completa está em [um processador em vários ciclos](../notes/multicycle-processor.pt-BR.md).

## Testes

`test.sh` analisa todos os arquivos com cada aviso tratado como erro e vai do menor bloco até os programas. Ele para antes
quando um bloco falha, já que um processador quebrado pode rodar um programa para sempre.

- **Síntese.** `ghdl --synth` transforma cada entidade numa netlist, sem latches.
- **Blocos.**

| Testbench | O que percorre | Com o que compara |
|---|---|---|
| `word_register_tb` | bordas com e sem `load`, e o `clear` | a palavra que cada uma tem de deixar |
| `alu_tb` | seis operações em 2064 pares, incluídos os extremos da faixa | inteiros módulo $2^{16}$ e os operadores de `std_logic` |
| `multiply_divide_tb` | 596 pares, incluídos os extremos da faixa | `*`, `/` e `rem` dos inteiros do VHDL, prontos depois de 16 bordas |
| `datapath_tb` | os sinais de controle, dados à mão numa carga, numa soma, num ponteiro, numa chamada, num desvio e num produto | todos os registradores depois de cada um |
| `control_unit_tb` | os 64 opcodes e modos com as 8 respostas do caminho de dados | os estados em ordem, os sinais de cada um, e a razão da parada |
| `memory_tb` | a imagem, e as 1024 palavras escritas e lidas de volta | o que foi escrito |
| `random_source_tb` | o período inteiro | os primeiros valores, e os 65535 passos até ela se repetir |

- **Programas.** [`tests/cases.txt`](tests/cases.txt) tem uma execução por linha: o programa, o acumulador e as palavras que
  ele tem de deixar, e uma frase com o que ela mostra. O console de cada execução é comparado com `tests/expected/`.
- **Comparação com um modelo.** [`Emulator.pm`](tools/Emulator.pm) roda os mesmos programas uma instrução por vez, sem
  registradores nem estados. Para cada caso e para 40 programas aleatórios, os dois têm de ter a mesma saída, os mesmos
  registradores, as mesmas 1024 palavras, o mesmo número de instruções e os mesmos ciclos de cada tipo de instrução.
- **Linha de comando.** O montador, as mensagens dele, as tabelas, os argumentos recusados e a demo.

```sh
./run computer-organization/accumulator-cpu test
```

Uma diferença diz o registrador, o rótulo ou o tipo de instrução: `position should be 3 and is 4`. `sh test.sh --record`,
no shell da imagem, grava de novo os arquivos esperados, menos o de um caso que deixe valores errados.

## Limitações

- Não há interrupções. Um programa pede um caractere ao console, e a simulação espera uma linha inteira; em hardware o
  dispositivo precisaria de uma palavra que dissesse se há um caractere.
- Uma rotina guarda o endereço de retorno numa palavra fixa, então ela não pode chamar a si mesma, nem por meio de outra.
- Nada distingue uma soma que deu a volta de uma que cabe, e `JNEG` depois de um `SUB` só compara dois números direito quando
  a diferença deles cabe em 16 bits.
- Ler a memória não gasta uma borda do clock, o que serve às memórias pequenas de uma FPGA, feitas de células lógicas. As
  memórias em bloco respondem uma borda depois, e a unidade de controle precisaria de mais um estado em cada leitura.
- `multiply_divide` leva sempre os seus 16 passos, até num produto por 1.
- Um programa é um arquivo com os seus includes, de até 1008 palavras, sem ligador nem relocação.
- A simulação roda algumas dezenas de milhares de ciclos por segundo, então um movimento do jogo leva uma fração de segundo.
- O computador foi sintetizado até uma netlist e não foi posto numa placa.

## Além do enunciado

- Uma interface de terminal: `step` como tabela, e `step --animate` como uma tela com o estado, os registradores, duas
  janelas da memória e o console, um ciclo por Enter ou sozinha com `--delay`.
- Contagem de ciclos por tipo de instrução, medida no computador em VHDL: `count`.
- Um modelo do computador como referência, e programas aleatórios para comparar os dois.
- Multiplicação, divisão e resto numa unidade iterativa, endereços indiretos, sub-rotinas, e uma parada com a razão dela para
  o que não é uma instrução.
- Uma fonte aleatória feita de um registrador de deslocamento, com o período inteiro conferido.
- Anotações de síntese: os registradores somam 146 flip-flops, 68 em PC, IR, MAR, MDR e W, 58 na unidade que multiplica e
  divide, 16 na fonte aleatória e 4 para o estado, se a ferramenta numerar os 12 estados em binário. A memória tem 16384
  bits. Nenhum tempo foi medido. O vai-um da ULA se propaga por 16 bits, então a
  [antecipação de vai-um](../digital-systems/README.pt-BR.md) desta área seria a primeira coisa a tentar para um clock mais
  rápido. Numa placa, `computer` precisa de um clock, de um `clear` vindo de um botão, e de algo como uma porta serial nas
  quatro portas do console.

## Referências

- PATTERSON, David A.; HENNESSY, John L. Organização e projeto de computadores. 3. ed. Rio de Janeiro: Campus, 2005.
- HARRIS, David M.; HARRIS, Sarah L. Digital design and computer architecture. Morgan Kaufmann/Elsevier, 2007.
- STALLINGS, William. Arquitetura e organização de computadores. 8. ed. São Paulo: Pearson, 2010.
- MONTEIRO, Mario A. Introdução à organização de computadores. 5. ed. Rio de Janeiro: LTC, 2007.
- ASHENDEN, Peter J. The student's guide to VHDL. 2nd ed. Morgan Kaufmann, 2008.

Veja as [referências de organização de computadores](../../docs/references/computer-organization.md).
