[English](riscv-memory-and-recursion.md) · **Português**

# RISC-V: acesso à memória, recursão e a pilha

RISC-V é um conjunto de instruções aberto, feito de uma base pequena e de extensões opcionais. O RV32I, a
base para inteiros de 32 bits, tem loads e stores, aritmética e lógica sobre registradores, desvios e
saltos, e mais nada: nem multiplicação. Este texto acompanha os programas deste repositório pelas três
coisas que todo programador de assembly encontra primeiro: chegar aos elementos de um vetor na memória,
chamar uma rotina pelas regras da convenção de chamada, e a pilha que torna a recursão possível.

**Antes de ler:** números binários e hexadecimais, e o que é uma chamada de função em C. O texto sobre
[assembly MIPS e a convenção de chamada](mips-calling-convention.pt-BR.md) trata das mesmas ideias para o
MIPS; o RISC-V muda sobretudo nomes e detalhes, que este texto aponta.
**Neste repositório:** [assembly RISC-V](../riscv/README.pt-BR.md), oito programas rodados no simulador
RARS, e as [versões em C](../riscv/c-versions/README.pt-BR.md) deles. O texto sobre
[números de Stirling](stirling-recursion-and-wide-integers.pt-BR.md) continua a partir da recursão deste, e
[RISC e CISC](risc-and-cisc.pt-BR.md) diz o que as escolhas do conjunto de instruções custam e dão.

## O RV32I em uma página

São 32 registradores de 32 bits, de `x0` a `x31`. A convenção de chamada dá a cada um um nome pelo seu uso,
e o código assembly é escrito com esses nomes:

| Nome | Registrador | Uso | Preservado na chamada |
|---|---|---|---|
| `zero` | `x0` | sempre 0; escrever nele não faz nada | — |
| `ra` | `x1` | endereço de retorno, escrito pelo `jal` | não |
| `sp` | `x2` | ponteiro da pilha | sim |
| `gp`, `tp` | `x3`, `x4` | ponteiros global e de thread | — |
| `t0` a `t6` | `x5` a `x7`, `x28` a `x31` | temporários | não |
| `s0` a `s11` | `x8`, `x9`, `x18` a `x27` | registradores salvos | sim |
| `a0` a `a7` | `x10` a `x17` | argumentos; `a0` e `a1` também devolvem os resultados | não |

Cada instrução é uma palavra de 32 bits, em um de seis formatos. Os campos de registrador ficam nos mesmos
bits em todos eles, o que deixa o decodificador simples:

| Formato | Usado por | Exemplo |
|---|---|---|
| R | operações sobre dois registradores | `add t0, t0, t1` |
| I | um imediato de 12 bits, loads, `jalr` | `addi sp, sp, -16`, `lw a0, 0(t0)` |
| S | stores | `sw ra, 12(sp)` |
| B | desvios condicionais, que comparam dois registradores | `blt a0, t0, rib_out_of_range` |
| U | um imediato superior de 20 bits | `lui`, `auipc` |
| J | `jal` | `jal factorial` |

Três diferenças em relação ao MIPS aparecem por todo lado nos programas:

- um desvio compara dois registradores ele mesmo (`blt`, `bge`, `bltu`, `bgeu`, `beq`, `bne`), de modo que
  o `slt` seguido de `beq` do MIPS vira uma instrução só;
- o `ecall` lê o número do serviço em `a7` (o MIPS usava `$v0`), e os argumentos em `a0` em diante;
- não há multiplicação nem divisão: `mul` e `div` são da extensão M.

O montador também aceita **pseudoinstruções**, que ele transforma em uma ou duas instruções reais: `li`
(carrega uma constante), `la` (carrega um endereço, com `auipc` e `addi`), `mv`, `neg`, `j`, `ret` (que é
`jalr x0, ra, 0`), `beqz` e `bgt` (um `blt` com os operandos trocados).

### Exemplo resolvido: uma palavra do tipo S

`sw ra, 12(sp)` guarda `x1` no endereço `x2 + 12`. Uma instrução S divide o imediato em dois, para que
`rs1` e `rs2` fiquem nos seus lugares:

| `imm[11:5]` | `rs2` (`x1`) | `rs1` (`x2`) | `funct3` | `imm[4:0]` | opcode |
|---|---|---|---|---|---|
| 0000000 | 00001 | 00010 | 010 | 01100 | 0100011 |

Lido em grupos de quatro bits, `0000 0000 0001 0001 0010 0110 0010 0011` é `0x00112623`, a palavra que o
RARS escreve para essa linha de `lib/recursion.s`.

## Acesso à memória: vetores de palavras

A memória é endereçada em bytes e uma palavra tem quatro deles, então o elemento $i$ de um vetor de
palavras que começa em `base` fica em

$$
\text{endereço}(i) = \text{base} + 4i .
$$

As únicas instruções que tocam a memória são os loads e os stores, com um endereço feito de um registrador
mais um deslocamento de 12 bits: `lw rd, deslocamento(rs1)` e `sw rs2, deslocamento(rs1)`. Para chegar ao
elemento $i$, o código calcula $4i$ com um deslocamento de bits, soma a base e então lê:

```text
slli    t0, a1, 2               # t0 = 4i
add     t0, a0, t0              # t0 = base + 4i, o endereço do elemento i
lw      t2, 0(t0)               # t2 = values[i]
```

### Exemplo resolvido: uma troca vista no traço de memória

`swap.s` lê cinco valores no vetor `values`, o primeiro rótulo do seu segmento de dados, que o RARS põe em
`0x10010000`; depois troca as posições 0 e 4. `swap` calcula os dois endereços, lê as duas palavras e
guarda cada uma no lugar da outra. O traço de memória dessa execução (`./run computer-organization/riscv
build`, depois `build/traces/swap.trace`) tem estes acessos a dados para ela, entre as buscas de instrução:

```text
R 0x10010000 4      lw t2, 0(t0)    values[0] = 101
R 0x10010010 4      lw t3, 0(t1)    values[4] = 568, em base + 4 x 4
W 0x10010000 4      sw t3, 0(t0)
W 0x10010010 4      sw t2, 0(t1)
```

Os endereços diferem em 16 bytes, quatro palavras. Uma cache com blocos de 16 bytes põe os dois em blocos
diferentes; uma com blocos de 32 bytes põe os dois no mesmo. É a pergunta que o simulador de cache desta
área responde ao repetir o traço.

## Ordenação por seleção, feita de mínimo e troca

`min_index` percorre um vetor uma vez e devolve o índice do menor elemento; `swap` troca duas posições. Uma
ordenação por seleção são as duas num laço: a posição $i$ recebe o menor elemento das posições $i$ a
$n - 1$.

```text
selection_sort(values, n):
    para i de 0 a n - 2:
        k = i + min_index(values + i, n - i)    # o resto do vetor começa em base + 4i
        se k != i: swap(values, i, k)
```

### Exemplo resolvido

| $i$ | vetor antes do passo | menor do resto | troca |
|---|---|---|---|
| 0 | **7** 3 9 5 | 3, no índice 1 | 0 e 1 |
| 1 | 3 **7** 9 5 | 5, no índice 3 | 1 e 3 |
| 2 | 3 5 **9** 7 | 7, no índice 3 | 2 e 3 |
| | 3 5 7 9 | | |

### Custo

O passo $i$ compara $n - 1 - i$ pares, qualquer que seja a entrada, e faz no máximo uma troca:

$$
C(n) = \sum_{i=0}^{n-2} (n - 1 - i) = \frac{n(n-1)}{2}, \qquad S(n) \le n - 1 .
$$

As comparações a tornam $\Theta(n^2)$; as poucas escritas são o motivo de ela ainda ser ensinada. Como ela
passa `values + i` para `min_index`, o índice que volta conta a partir de $i$, e quem chama soma $i$.

## A convenção de chamada

Uma rotina é chamada com `jal rótulo`, que escreve em `ra` o endereço da instrução seguinte, e volta com
`ret`. Os argumentos vão em `a0` a `a7` e os resultados voltam em `a0` e `a1`. A rotina chamada pode mudar
`t0` a `t6` e `a0` a `a7` à vontade, mas tem de devolver `s0` a `s11` e `sp` como os encontrou. Por isso
quem chama guarda em registradores `s` o que precisa depois da chamada, e uma rotina que usa um registrador
`s` o salva antes.

Uma rotina **folha** não chama nenhuma outra: `min_index`, `swap`, `multiply` e `digit_count` usam só
registradores `t` e `a`, não tocam a pilha e terminam com `ret`. Qualquer outra sobrescreve `ra` no seu
primeiro `jal`, então tem de salvar `ra` antes. Ela o faz no seu **quadro** (frame), um bloco que reserva na
pilha:

```text
selection_sort:
        addi    sp, sp, -16             # reserva 16 bytes; a convenção mantém sp múltiplo de 16
        sw      ra, 12(sp)
        sw      s0, 8(sp)               # s0 a s2 vão guardar base, n e i
        sw      s1, 4(sp)
        sw      s2, 0(sp)
        ...                             # o corpo chama min_index e swap
        lw      s2, 0(sp)               # devolve tudo, em qualquer ordem
        lw      s1, 4(sp)
        lw      s0, 8(sp)
        lw      ra, 12(sp)
        addi    sp, sp, 16
        ret
```

### Como os testes conferem

`tests/unit_tests.s` chama cada rotina por meio de `call_checked`, que enche `s0` a `s11` com valores
conhecidos (`0x5a5a0000` a `0x5a5a000b`) e guarda `sp` na memória, faz a chamada, e compara tudo depois.
Uma rotina que esquece de restaurar um registrador `s`, ou o restaura do deslocamento errado, ou deixa `sp`
mudado, falha o seu grupo mesmo quando o resultado está certo.

## Recursão e a pilha

Uma rotina recursiva é uma rotina comum, que não é folha e que por acaso chama a si mesma. Cada chamada
ganha o seu quadro, então cada chamada tem o seu próprio `ra` e a sua própria cópia dos valores que guarda
em registradores `s`; os quadros se empilham enquanto as chamadas descem, e saem na ordem contrária quando
elas voltam.

### Exemplo resolvido: os quadros de 5!

`factorial` guarda $n$ em `s0` durante a chamada recursiva e depois multiplica:

```text
factorial:
        addi    sp, sp, -16
        sw      ra, 12(sp)
        sw      s0, 8(sp)
        mv      s0, a0                  # s0 = n, guardado durante as chamadas abaixo
        li      t0, 1
        bgt     s0, t0, fact_recurse
        li      a0, 1                   # 0! = 1! = 1
        j       fact_return
fact_recurse:
        addi    a0, s0, -1
        jal     factorial               # a0 = (n - 1)!
        mv      a1, s0
        jal     multiply                # a0 = (n - 1)! x n
fact_return:
        lw      s0, 8(sp)
        lw      ra, 12(sp)
        addi    sp, sp, 16
        ret
```

O RARS começa `sp` em `0x7fffeffc`. O traço de `factorial.example` (n = 5) mostra os cinco quadros sendo
escritos a 16 bytes um do outro, primeiro `ra` e depois `s0`, e lidos de volta na ordem contrária:

```text
W 0x7fffeff8 4      factorial(5): ra      W 0x7fffefc8 4      factorial(2): ra
W 0x7fffeff4 4      factorial(5): s0      W 0x7fffefc4 4      factorial(2): s0
W 0x7fffefe8 4      factorial(4): ra      W 0x7fffefb8 4      factorial(1): ra
W 0x7fffefe4 4      factorial(4): s0      W 0x7fffefb4 4      factorial(1): s0
W 0x7fffefd8 4      factorial(3): ra      R 0x7fffefb4 4      factorial(1) volta ...
W 0x7fffefd4 4      factorial(3): s0      R 0x7fffefb8 4
```

```mermaid
flowchart TB
    F5["quadro de factorial(5), sp = 0x7fffefec: ra = main, s0 = 5, o n de main"]
    F4["quadro de factorial(4), sp = 0x7fffefdc: ra = fact_recurse, s0 = 5"]
    F3["quadro de factorial(3), sp = 0x7fffefcc: ra = fact_recurse, s0 = 4"]
    F2["quadro de factorial(2), sp = 0x7fffefbc: ra = fact_recurse, s0 = 3"]
    F1["quadro de factorial(1), sp = 0x7fffefac: ra = fact_recurse, s0 = 2"]
    F5 --> F4 --> F3 --> F2 --> F1
```

Cada quadro guarda o `s0` de quem chamou, que é o $n$ de quem chamou; a chamada mais funda, o caso base,
devolve 1, e cada retorno multiplica pelo $n$ que restaura. Cinco quadros de 16 bytes são o 80 da coluna
"stack bytes" da tabela que `traces.sh` escreve. A profundidade cresce linearmente, $16n$ bytes para $n!$.

### Exemplo resolvido: as chamadas de Fibonacci

`fibonacci` chama a si mesma duas vezes, guardando $n$ em `s0` durante a primeira chamada e o resultado
dela em `s1` durante a segunda. Ela conta as suas chamadas na palavra `fib_calls`. Seja $C(n)$ o número de
chamadas para calcular $\text{fib}(n)$: uma pela própria chamada mais as das duas abaixo dela, e uma para
cada caso base:

$$
C(0) = C(1) = 1, \qquad C(n) = 1 + C(n-1) + C(n-2) .
$$

Somar 1 dos dois lados dá $C(n) + 1 = (C(n-1) + 1) + (C(n-2) + 1)$, a própria recorrência de Fibonacci,
com $`C(0) + 1 = C(1) + 1 = 2 = 2\,\text{fib}(1) = 2\,\text{fib}(2)`$. Então

```math
C(n) = 2\,\text{fib}(n+1) - 1 ,
```

que cresce como $\varphi^n$, com $\varphi = (1 + \sqrt 5)/2 \approx 1{,}618$: fib(10) leva 177 chamadas e
fib(24) leva 150049. Os testes de unidade conferem essa fórmula para todo $n$ de 0 a 24.

```mermaid
flowchart TB
    A["fib(4)"] --> B["fib(3)"]
    A --> C["fib(2)"]
    B --> D["fib(2)"]
    B --> E["fib(1)"]
    D --> F["fib(1)"]
    D --> G["fib(0)"]
    C --> H["fib(1)"]
    C --> I["fib(0)"]
```

A árvore de fib(4) tem $C(4) = 2 \cdot 5 - 1 = 9$ nós, mas a pilha guarda só um caminho dela por vez: a
profundidade é de $n - 1$ quadros, já que uma chamada com $n < 2$ volta sem quadro. Por isso fib(10) roda
2782 instruções e usa só 144 bytes de pilha, nove quadros.

## Multiplicação sem instrução de multiplicar

O RV32I não tem `mul`, então `multiply` monta o produto com deslocamentos e somas, como a multiplicação
longa na base 2. Escreva $b$ em binário como $\sum_k b_k 2^k$; então

```math
a \times b = \sum_{k \,:\, b_k = 1} a \cdot 2^k = \sum_{k \,:\, b_k = 1} (a \ll k) .
```

O laço olha o bit mais baixo de $b$, soma $a$ quando ele é 1, e então desloca $a$ para a esquerda e $b$
para a direita:

| $k$ | bit $k$ de 11 (`1011`) | $a \ll k$ | produto |
|---|---|---|---|
| 0 | 1 | 13 | 13 |
| 1 | 1 | 26 | 39 |
| 2 | 0 | 52 | 39 |
| 3 | 1 | 104 | 143 |

As somas são feitas módulo $2^{32}$, como os registradores dão a volta. Em complemento de dois, um número
negativo é o seu valor mais $2^{32}$, então as mesmas somas dão o produto certo também para fatores
negativos, desde que ele caiba em 32 bits. O deslocamento para a direita é lógico (`srli`): um $b$ negativo
tem o bit mais alto ligado, então o laço passa pelos 32 bits em vez de parar antes, e ainda assim termina.

## Lendo um traço de memória

O `rars-trace`, da imagem `riscv`, registra cada acesso à memória de uma execução, um por linha: `I` para
uma busca de instrução, `R` para uma leitura de dado e `W` para uma escrita de dado, depois o endereço e o
tamanho. Contar as linhas de cada tipo dá a tabela que `traces.sh` escreve em `build/counts.txt`:

- As linhas `I` são as instruções executadas. A contagem dá uma a mais do que o RARS imprime com a opção
  `ic`, porque o traço também tem a busca do último `ecall`, o que encerra o programa.
- As linhas `R` incluem as leituras das chamadas de sistema: imprimir uma string a lê byte a byte. Por isso
  `multiply`, que guarda tudo em registradores, ainda tem 210 leituras de dados.
- A pilha fica perto de `0x7fffeffc` e o segmento de dados em `0x10010000`, então só os endereços já dizem
  quais acessos são à pilha.

## Erros comuns

- **Esquecer o fator 4.** O elemento $i$ fica no deslocamento $4i$; `lw a0, 1(t0)` lê uma palavra
  desalinhada, e o RARS para com um erro.
- **Comparar valores com sinal usando `bltu`.** O `bltu` lê os dois registradores como sem sinal, então
  $-1$ fica maior que tudo. `min_index` usa `bge`; `digit_count` usa `bltu` de propósito, sobre um módulo.
- **Não salvar `ra`.** Uma rotina que chama outra e volta com `ret` sem ter salvo `ra` salta de volta para
  dentro de si mesma, para sempre.
- **Restaurar do deslocamento errado.** Salvar `s0` em `8(sp)` e lê-lo de `4(sp)` entrega a quem chamou o
  valor de outro. O programa pode até imprimir o resultado certo; o `call_checked` pega o erro.
- **Contar com um registrador `t` depois de uma chamada.** A rotina chamada pode mudar `t0` a `t6` e `a0`
  a `a7`. Os programas guardam em registradores `s` o que precisam depois de uma chamada.
- **Código com recursão dupla em entradas grandes.** `fibonacci(40)` levaria mais de 300 milhões de
  chamadas; o programa limita $n$ a 24.

## Confira

1. Por que `fibonacci` precisa de dois registradores salvos, `s0` e `s1`, e `factorial` só de `s0`?
2. Codifique `lw ra, 12(sp)` à mão (um load do tipo I, opcode `0000011`, `funct3` 010), depois confira com
   a palavra que o RARS escreve, usando `./run computer-organization/riscv shell` e
   `rars a dump .text SegmentWindow /dev/stdout programs/factorial.s lib/*.s`.
3. `sort.example` ordena doze valores. Com $C(n) = n(n-1)/2$, quantas comparações `min_index` faz ao
   todo? Depois conte as buscas de `bge t4, t2` em `build/traces/sort.trace` para conferir: o dump da
   pergunta 2, rodado sobre `programs/sort.s`, dá o endereço dela, e `grep -c "^I <endereço> "` as conta.

## Referências

- PATTERSON, David A.; HENNESSY, John L. Computer organization and design RISC-V edition: the hardware
  software interface. 2nd ed. Morgan Kaufmann/Elsevier, 2021. Para as instruções RISC-V e os seus
  formatos, as chamadas de procedimento e a pilha, e a multiplicação por deslocamentos e somas.
- RISC-V International. The RISC-V unprivileged ISA, versão 20260120. Para a definição exata do RV32I e da
  extensão M.
- RISC-V International. RISC-V ELF psABI, "RISC-V Calling Conventions". Para os nomes dos registradores,
  quais são salvos, e o alinhamento de `sp`.
- RARS 1.6. A wiki dele lista as chamadas de ambiente (`ecall`) que os programas usam.

Veja as [referências de organização de computadores](../../docs/references/computer-organization.md).
