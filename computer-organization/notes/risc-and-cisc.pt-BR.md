[English](risc-and-cisc.md) · **Português**

# RISC e CISC

Um conjunto de instruções é um contrato entre programas e processadores: quais instruções existem, o que cada uma faz, e
como cada uma se escreve em bits. Há dois jeitos antigos de escrever esse contrato. Um **CISC** (complex instruction set
computer) dá muito trabalho a cada instrução. Um **RISC** (reduced instruction set computer) mantém as instruções poucas,
simples e parecidas, para que cada uma seja rápida de decodificar e de rodar. Este texto compara os dois em quatro pontos,
com código deste repositório em MIPS e em RISC-V, que são os dois RISC, e com o processador com acumulador, que não é nem
um nem outro, mas tem instruções que trabalham na memória.

**Antes de ler:** [assembly MIPS e a convenção de chamada](mips-calling-convention.pt-BR.md) e
[RISC-V: acesso à memória, recursão e a pilha](riscv-memory-and-recursion.pt-BR.md).
**Neste repositório:** a [rotina escrita nos dois conjuntos](../instruction-sets/README.pt-BR.md), os programas
[MIPS](../mips/README.pt-BR.md) e [RISC-V](../riscv/README.pt-BR.md), o
[processador com acumulador](../accumulator-cpu/README.pt-BR.md) e o
[simulador de pipeline](../pipeline-simulator/README.pt-BR.md). Onde o conjunto de instruções fica entre as outras camadas de
um computador está em [um computador em níveis](multilevel-machine.pt-BR.md).

## Os dois de relance

A coluna da direita diz o que as páginas da Microsoft sobre x86 dizem, e nada mais; elas o chamam de processador CISC.

| | MIPS e RV32I | x86, 32 bits |
|---|---|---|
| Registradores para inteiros | 32, e quase toda instrução aceita qualquer um; um deles vale sempre 0 | oito, alguns com um uso próprio: `ecx` conta, `esi` e `edi` são a origem e o destino das instruções de string |
| Memória numa soma | nunca: leituras e escritas são as únicas instruções que tocam a memória | um operando pode estar na memória, e não os dois |
| Tamanho de uma instrução | 32 bits | varia |
| Como um programa decide | um desvio olha registradores | uma comparação liga flags, e um salto condicional olha as flags |
| Uma instrução que faz várias coisas | poucas: `jal` guarda o endereço de retorno e salta | `leave` copia `ebp` para `esp` e depois desempilha `ebp`; uma instrução de string com `rep` repete `ecx` vezes |

## Formatos de instrução

Um processador lê uma instrução como campos de bits. No MIPS e no RISC-V há 32 registradores, então cinco bits dão nome a
um registrador, e três registradores ocupam quinze.

### Exemplo resolvido

A mesma soma e a mesma leitura nos dois conjuntos, da rotina do fim deste texto:

<!-- words: computer-organization/instruction-sets/mips/largest.s computer-organization/instruction-sets/largest.s -->

| MIPS | Palavra | RISC-V | Palavra |
|---|---|---|---|
| `addu $t1, $a0, $t1` | `0x00894821` | `add t1, a0, t1` | `0x00650333` |
| `lw $t2, 0($a0)` | `0x8c8a0000` | `lw t2, 0(a0)` | `0x00052383` |

Cortadas em campos, com os números dos bits em cima:

| MIPS | 31-26 | 25-21 | 20-16 | 15-11 | 10-6 | 5-0 |
|---|---|---|---|---|---|---|
| `addu` (R) | `op` 000000 | `rs` 00100 | `rt` 01001 | `rd` **01001** | `shamt` 00000 | `funct` 100001 |
| `lw` (I) | `op` 100011 | `rs` 00100 | `rt` **01010** | imediato, 16 bits: | 0000000000 | 000000 |

| RISC-V | 31-25 | 24-20 | 19-15 | 14-12 | 11-7 | 6-0 |
|---|---|---|---|---|---|---|
| `add` (R) | `funct7` 0000000 | `rs2` 00110 | `rs1` 01010 | `funct3` 000 | `rd` **00110** | opcode 0110011 |
| `lw` (I) | imediato, 12 bits: 0000000 | 00000 | `rs1` 01010 | `funct3` 010 | `rd` **00111** | opcode 0000011 |

O registrador que recebe o resultado está em negrito. No MIPS ele fica nos bits 15-11 do `addu` e nos bits 20-16 do `lw`,
então o processador tem de escolher entre dois campos depois de saber o formato. No RISC-V fica sempre nos bits 11-7. O preço
é que as constantes das escritas e dos desvios são cortadas em dois pedaços, para deixar os registradores onde estão.

### O que não cabe

Um tamanho fixo limita as constantes. Estes limites vêm das larguras dos campos:

| Constante | MIPS | RV32I |
|---|---|---|
| numa soma, ou o deslocamento de uma leitura | 16 bits: $-32768$ a $32767$ | 12 bits: $-2048$ a $2047$ |
| até onde um desvio condicional alcança | 16 bits de palavras: uns 128 KiB para cada lado | 13 bits de bytes: uns 4 KiB para cada lado |
| até onde um salto alcança | 26 bits de palavras: qualquer lugar dos mesmos 256 MiB | 21 bits de bytes: uns 1 MiB para cada lado |

Uma constante maior leva duas instruções: uma para a parte de cima e outra para o resto. O endereço de um vetor é uma
dessas. Uma linha só do programa vira `lui` e `ori` no MARS, e `auipc` e `addi` no RARS:

<!-- from: computer-organization/mips/assembly-exercises/for_loop.s -->
```asm
        la      $s0, vector_A                   # s0 holds the address of A[0]
        la      $s1, vector_B                   # s1 holds the address of B[0]
```

Uma instrução de tamanho variável não tem esse limite, porque uma constante grande só a deixa mais comprida.

## Modos de endereçamento

Um **modo de endereçamento** é um jeito de a instrução dizer onde está um operando. Os conjuntos RISC têm poucos, e só
leituras, escritas e saltos calculam endereços.

| Modo | O operando está | MIPS | RISC-V | Processador com acumulador |
|---|---|---|---|---|
| imediato | na instrução | `addiu $a0, $a0, 4` | `addi a0, a0, 4` | `SUB #1` |
| registrador | num registrador | `addu $t1, $a0, $t1` | `add t1, a0, t1` | não |
| base e deslocamento | na memória, num registrador mais uma constante | `lw $t2, 0($a0)` | `lw t2, 0(a0)` | não |
| direto | na memória, no endereço que está na instrução | não | não | `ADD number` |
| indireto | na memória, num endereço que também está na memória | não | não | `SUB (pointer)` |
| relativo ao contador de programa | é o destino de um salto, a uma distância | `beq $a0, $t1, done` | `beq a0, t1, done`, `jal zero, next` | não |
| quase direto | é o destino de um salto, com 26 bits do endereço | `j next` | não | não |

A Microsoft dá `BYTE PTR [esi+edx*8+3]` como exemplo de um operando do x86: um registrador, mais outro vezes 8, mais uma
constante. No RISC-V cada um desses passos é uma instrução. O elemento $i$ de um vetor de palavras está na base mais $4i$:

<!-- from: computer-organization/riscv/lib/array.s -->
```asm
swap:
        slli    t0, a1, 2
        add     t0, a0, t0              # t0 = the address of element i
...
        lw      t2, 0(t0)
```

Três instruções para um elemento parecem uma perda. Mas um laço que percorre um vetor só precisa do primeiro endereço, e
depois de uma soma por elemento: a rotina do fim do texto faz isso, e as leituras dela não têm mais nada a calcular.

## Leitura e escrita separadas

Num projeto **load-store**, só leituras (load) e escritas (store) acessam a memória, e a aritmética só trabalha com
registradores. `for_loop.s` faz `A[x] = B[x] + x`, então lê, soma e escreve:

<!-- from: computer-organization/mips/assembly-exercises/for_loop.s -->
```asm
        lw      $t2, 0($t3)                     # Reads B[x]
        # Adds
        add     $t2, $t2, $s2                   # computes B[x]+x
...
        sw      $t2, 0($t3)                     # Writes A[x]
```

O processador com acumulador é o caso contrário. Ele tem um registrador de trabalho, então o outro operando de toda soma está
na memória:

<!-- from: computer-organization/accumulator-cpu/programs/sum.asm -->
```asm
add_next:       LOAD total
                ADD number
                STORE total
```

Os dois levam três instruções aqui. A diferença vem no segundo uso do mesmo valor. Com 32 registradores, `total` e `number`
poderiam ficar em registradores durante o laço inteiro, e o laço não teria acesso nenhum à memória. Uma instrução que soma
direto da memória economiza uma leitura, e paga a viagem de novo a cada vez.

Isso também importa para a máquina de baixo. Os cinco estágios do [pipeline](pipelining.pt-BR.md) põem o acesso à memória
*depois* da soma, porque uma leitura soma antes, para achar o endereço. Uma instrução que lê a memória e depois soma não cabe
nessa ordem: ela precisa de mais um estágio, ou de uma segunda passada pelos mesmos.

## O custo de decodificar

### Onde está a próxima instrução?

Com um tamanho fixo, a próxima instrução está no contador de programa mais 4, e o estágio de busca sabe disso sem olhar a
instrução. Um processador que busca várias por ciclo sabe na hora onde cada uma começa. Quando o tamanho varia, o começo da
segunda depende do comprimento da primeira, que tem de ser descoberto antes.

O RISC-V permite os dois. A extensão C acrescenta instruções de 16 bits, e os dois bits mais baixos de uma instrução dizem o
tamanho: `11` é para 32 bits, e os outros três valores para 16. O comprimento então se conhece por dois bits, antes de
decodificar qualquer outra coisa.

### Ler registradores antes de conhecer a instrução

Como os campos dos registradores nunca se mexem no RISC-V, um processador pode recortá-los, e ler os registradores, enquanto
ainda descobre qual é a instrução. O decodificador do [simulador de pipeline](../pipeline-simulator/README.pt-BR.md) começa
assim, para qualquer palavra:

<!-- from: computer-organization/pipeline-simulator/pipesim/isa.py -->
```python
    opcode = word & 0x7F
    rd, rs1, rs2 = word >> 7 & 31, word >> 15 & 31, word >> 20 & 31
    funct3, funct7 = word >> 12 & 7, word >> 25
```

Se a instrução não tem `rs2`, o que foi lido é jogado fora, e nada se perdeu. É assim que a decodificação e a leitura dos
registradores cabem no mesmo estágio.

### Uma coisa por vez

Na ordenação por seleção, o fim da rotina devolve quatro registradores e a pilha, um por instrução:

<!-- from: computer-organization/riscv/lib/array.s -->
```asm
ss_done:
        lw      s2, 0(sp)
        lw      s1, 4(sp)
        lw      s0, 8(sp)
        lw      ra, 12(sp)
        addi    sp, sp, 16
        ret
```

Uma instrução que faz vários desses passos deixa o programa mais curto. Por dentro ela continua dando os passos, e o controle
do processador tem de contá-los. O processador com acumulador tem instruções assim: a
[unidade de controle](multicycle-processor.pt-BR.md) dele passa muitas vezes por um mesmo estado numa multiplicação ou numa
divisão.

## A mesma rotina nos dois conjuntos

`largest` devolve o maior elemento de um vetor. As duas versões seguem os mesmos passos, e as palavras são as que o MARS e o
RARS fazem:

<!-- routine: computer-organization/instruction-sets/mips/largest.s computer-organization/instruction-sets/largest.s -->

| MIPS | Palavra | RISC-V | Palavra | O que faz |
|---|---|---|---|---|
| `lw $t0, 0($a0)` | `0x8c880000` | `lw t0, 0(a0)` | `0x00052283` | o maior até agora é o primeiro |
| `sll $t1, $a1, 2` | `0x00054880` | `slli t1, a1, 2` | `0x00259313` | o tamanho do vetor em bytes |
| `addu $t1, $a0, $t1` | `0x00894821` | `add t1, a0, t1` | `0x00650333` | o endereço depois do último elemento |
| **next:** `addiu $a0, $a0, 4` | `0x24840004` | **next:** `addi a0, a0, 4` | `0x00450513` | vai para o próximo elemento |
| `beq $a0, $t1, done` | `0x10890005` | `beq a0, t1, done` | `0x00650a63` | para depois do último |
| `lw $t2, 0($a0)` | `0x8c8a0000` | `lw t2, 0(a0)` | `0x00052383` | lê o elemento |
| `slt $t3, $t0, $t2` | `0x010a582a` | | | ele é maior? |
| `beq $t3, $zero, next` | `0x1160fffb` | `bge t0, t2, next` | `0xfe72dae3` | se não é, segue |
| `addu $t0, $t2, $zero` | `0x01404021` | `addi t0, t2, 0` | `0x00038293` | se é, guarda |
| `j next` | `0x0810000f` | `jal zero, next` | `0xfedff06f` | segue |
| **done:** `addu $v0, $t0, $zero` | `0x01001021` | **done:** `addi a0, t0, 0` | `0x00028513` | o resultado |
| `jr $ra` | `0x03e00008` | `jalr zero, 0(ra)` | `0x00008067` | volta |

- Os desvios do MIPS usados aqui só testam se dois registradores são iguais, então "maior ou igual" leva um `slt` e depois um
  `beq`. O RISC-V compara e desvia numa instrução.
- Uma volta é `jr` no MIPS. No RISC-V, `jal` e `jalr` fazem todo salto, chamada e volta: o registrador em que guardam o
  endereço de retorno é `zero` quando ninguém precisa dele.
- `beq $a0, $t1, done` guarda um 5: cinco instruções depois da próxima. `beq a0, t1, done` guarda 20, cortado em pedaços: 20
  bytes depois dele mesmo.

Para os oito cochilos do programa, com três novos máximos depois do primeiro elemento, a rotina MIPS roda

```math
3 + 7 \cdot 5 + 3 \cdot 2 + 2 + 2 = 48
```

instruções, e a RISC-V, com uma a menos em cada uma das sete voltas, 41. Na memória elas ocupam 48 e 44 bytes.

### O que comparar

O número de instruções sozinho não decide nada. O tempo de um programa é

```math
\text{tempo} = \text{instruções} \times \frac{\text{ciclos}}{\text{instrução}} \times \frac{\text{segundos}}{\text{ciclo}}
```

Um CISC tenta baixar o primeiro fator, com instruções que fazem mais. Um RISC aceita mais instruções, para baixar os outros
dois: instruções simples descem um pipeline uma por ciclo, e um passo curto permite um ciclo curto. Qual dos dois ganha
depende do processador e do compilador, e não só do conjunto de instruções.

## Erros comuns

- Ler "reduzido" como "poucas instruções". O que é reduzido é o trabalho de cada uma, e quantas formas elas têm.
- Comparar dois conjuntos pelo tamanho de um programa, ou por quantas instruções ele roda, sem os ciclos de cada uma e a
  duração do ciclo.
- Tomar uma pseudoinstrução por uma instrução. `la` e `li` são linhas do montador, e podem ser uma ou duas palavras.
- Achar que load-store quer dizer mais acessos à memória. Quer dizer mais instruções para eles; com muitos registradores
  costuma haver menos acessos.
- Contar o deslocamento de um desvio do MIPS em bytes, ou a partir do próprio desvio.

## Confira você mesmo

1. Que bits de `0x00052383` têm o registrador que recebe o valor? E de `0x8c8a0000`? Confira com as tabelas.
2. `bge t0, t2, next` é `0xfe72dae3`, e o deslocamento dele é $-12$ bytes. Por que o deslocamento do desvio do MIPS para o
   mesmo lugar é `0xfffb`, que é $-5$?
3. Quantas instruções cada rotina roda para um vetor de um elemento? E para os mesmos oito cochilos em ordem crescente?
4. Mude `mips/largest.s` para que devolva o menor. Que instruções mudam, e quais mudariam no RISC-V?

## Referências

- PATTERSON, David A.; HENNESSY, John L. Organização e projeto de computadores. 3. ed. Rio de Janeiro: Campus, 2005. As
  instruções do MIPS, os formatos e os modos de endereçamento delas, e a equação do tempo de um programa.
- PATTERSON, David A.; HENNESSY, John L. Computer organization and design RISC-V edition: the hardware software
  interface. 2nd ed. Morgan Kaufmann/Elsevier, 2021. O mesmo para o RISC-V.
- STALLINGS, William. Arquitetura e organização de computadores. 8. ed. São Paulo: Pearson, 2010. Os capítulos sobre
  conjuntos de instruções, modos de endereçamento e computadores com conjunto reduzido de instruções.
- PATTERSON, David A.; DITZEL, David R. The case for the reduced instruction set computer. ACM SIGARCH Computer
  Architecture News, v. 8, n. 6, p. 25-33, 1980. DOI 10.1145/641914.641917. O argumento por instruções poucas e simples.
- PATTERSON, David A.; SEQUIN, Carlo H. RISC I. In: 25 years of the international symposia on computer architecture
  (selected papers). New York: ACM, 1998. p. 216-230. DOI 10.1145/285930.285981. Um processador feito assim.
- RISC-V International. The RISC-V Instruction Set Manual: unprivileged ISA. Os capítulos do RV32I e a introdução: por que os
  campos dos registradores ficam no lugar, e como se codifica o comprimento de uma instrução.
- MICROSOFT. x86 architecture; x86 instructions. Documentação de drivers do Windows. Tudo o que este texto diz sobre x86.

Veja as [referências de organização de computadores](../../docs/references/computer-organization.md).
