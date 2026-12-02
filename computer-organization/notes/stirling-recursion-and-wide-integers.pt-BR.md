[English](stirling-recursion-and-wide-integers.md) · **Português**

# Números de Stirling: recursão que se repete, e inteiros de 64 bits no RV32

Os números de Stirling de primeiro e de segundo tipo são dois triângulos de números, cada linha definida
pela de cima. Isso faz deles um bom exercício de assembly: a definição é uma rotina que chama a si mesma
duas vezes, o código óbvio repete o mesmo trabalho milhares de vezes, e os números logo precisam de mais de
um registrador. Este texto segue as três ideias.

**Antes de ler:** [RISC-V: acesso à memória, recursão e a pilha](riscv-memory-and-recursion.pt-BR.md), para
os registradores, a convenção de chamada e os quadros de uma recursão.
**Neste repositório:** [triângulos de números de Stirling](../stirling-triangles/README.pt-BR.md), em assembly
RV32IM, e [os mesmos programas em C](../stirling-triangles/c-version/README.pt-BR.md).

## Os dois tipos

Os dois contam maneiras de separar $n$ coisas diferentes em $k$ grupos, nenhum deles vazio.

- **Segundo tipo**, $S(n, k)$: os grupos são simples, como meias em gavetas iguais.
- **Primeiro tipo** sem sinal, $c(n, k)$: cada grupo é um ciclo, como convidados numa mesa redonda, em que
  girar a mesa não muda nada, mas trocar quem está à esquerda de quem muda. É também o número de permutações
  de $n$ coisas com $k$ ciclos.

Olhe para a última coisa, a de número $n$. No segundo tipo, ou ela está sozinha num grupo, e as outras formam
$k - 1$ grupos, ou entra em um dos $k$ grupos das outras. No primeiro tipo, ou está sozinha numa mesa, ou está
à esquerda de um dos $n - 1$ convidados já sentados. Por isso, para $n \ge 1$ e $k \ge 1$,

```math
S(n, k) = k\,S(n-1, k) + S(n-1, k-1), \qquad c(n, k) = (n-1)\,c(n-1, k) + c(n-1, k-1),
```

com as mesmas bordas para os dois: 1 quando $n = k = 0$, e 0 quando só um dos dois é 0. Delas saem
$S(n, n) = c(n, n) = 1$ e 0 para $k > n$, que os programas usam como casos base.

### Exemplo resolvido: a linha 4 a partir da linha 3

A linha 3 do segundo tipo é $1, 3, 1$, e a linha 3 do primeiro tipo é $2, 3, 1$.

| $k$ | $`S(4, k) = k\,S(3, k) + S(3, k-1)`$ | $`c(4, k) = 3\,c(3, k) + c(3, k-1)`$ |
|---|---|---|
| 1 | $1 \cdot 1 + 0 = 1$ | $3 \cdot 2 + 0 = 6$ |
| 2 | $2 \cdot 3 + 1 = 7$ | $3 \cdot 3 + 2 = 11$ |
| 3 | $3 \cdot 1 + 3 = 6$ | $3 \cdot 1 + 3 = 6$ |
| 4 | $4 \cdot 0 + 1 = 1$ | $3 \cdot 0 + 1 = 1$ |

A soma da linha do primeiro tipo é uma conferência: $6 + 11 + 6 + 1 = 24 = 4!$, porque toda permutação tem
algum número de ciclos. A do segundo tipo dá 15, o número de Bell de 4, que conta todas as partições de quatro
coisas.

## A recursão, chamada por chamada

Escrita como está, a recorrência do segundo tipo é uma rotina que guarda três valores entre as suas chamadas:
$n - 1$ e $k$, para a segunda chamada, e o resultado da primeira. Esta é a versão de 32 bits, em
[lib/words.s](../stirling-triangles/lib/words.s):

```text
stirling2_word:
        beq     a0, a1, w2_one
        blez    a1, w2_zero
        blt     a0, a1, w2_zero
        addi    sp, sp, -16
        sw      ra, 12(sp)
        sw      s0, 8(sp)
        sw      s1, 4(sp)
        sw      s2, 0(sp)
        addi    s0, a0, -1              # s0 = n - 1
        mv      s1, a1                  # s1 = k
        mv      a0, s0
        jal     stirling2_word
        mul     s2, a0, s1              # s2 = k S(n - 1, k)
        mv      a0, s0
        addi    a1, s1, -1
        jal     stirling2_word          # a0 = S(n - 1, k - 1)
        add     a0, s2, a0
        ...                             # devolve s2, s1, s0, ra e sp
        ret
```

Os casos base vêm antes de o quadro ser feito, então metade das chamadas nem toca a pilha.

### Exemplo resolvido: as chamadas de S(4, 2)

```mermaid
flowchart TB
    A["S(4,2) = 2·3 + 1 = 7"] --> B["S(3,2) = 2·1 + 1 = 3"]
    A --> C["S(3,1) = 1·1 + 0 = 1"]
    B --> D["S(2,2) = 1"]
    B --> E["S(2,1) = 1·1 + 0 = 1"]
    C --> F["S(2,1) = 1·1 + 0 = 1"]
    C --> G["S(2,0) = 0"]
    E --> H["S(1,1) = 1"]
    E --> I["S(1,0) = 0"]
    F --> J["S(1,1) = 1"]
    F --> K["S(1,0) = 0"]
```

São onze chamadas, e $S(2, 1)$ é calculado duas vezes. Em geral, seja $T(n, k)$ o número de chamadas para um
valor. Ele é 1 nas duas bordas, $k = 0$ e $k = n$, e $1 + T(n-1, k) + T(n-1, k-1)$ no meio. Somando 1 aos dois
lados,

$$
T(n, k) + 1 = \bigl(T(n-1, k) + 1\bigr) + \bigl(T(n-1, k-1) + 1\bigr),
$$

que é a regra de Pascal, com 2 nas bordas no lugar de 1. Logo

$$
T(n, k) = 2\binom{n}{k} - 1 ,
$$

e $T(4, 2) = 2 \cdot 6 - 1 = 11$. A soma sobre o triângulo inteiro, com $N$ linhas e $k \ge 1$, dá
$2^{N+2} - 4 - 2N - N(N+1)/2$ chamadas: 4017 para 10 linhas e 261972 para 16. Uma linha a mais dobra o
trabalho.

A pilha não dobra. Ela guarda um caminho da árvore por vez, e cada passo de um caminho vai para a linha
$n - 1$, então há no máximo $n - 1$ quadros: os casos base não têm quadro. Com quadros de 16 bytes, 12 linhas
usam 176 bytes de pilha enquanto executam 215867 instruções.

## Lembrar os resultados

Um triângulo com $N$ linhas tem só $N(N+1)/2$ valores diferentes. A **memoização** guarda cada um numa tabela
na primeira vez em que ele é calculado, e olha lá antes de chamar de novo. A tabela precisa de uma marca para
"ainda não calculado". Aqui o 0 está livre para isso, porque os valores com $1 \le k \le n$ nunca são 0, e o
segmento `.data` começa com zeros.

```text
stirling_memo(n, k, kind):
    if n = k: return 1
    if k <= 0 or n < k: return 0
    if table[n][k] = 0:
        factor = n - 1 no primeiro tipo, k no segundo
        table[n][k] = stirling_memo(n - 1, k, kind) * factor + stirling_memo(n - 1, k - 1, kind)
    return table[n][k]
```

### Custo

O programa pede cada um dos $N(N+1)/2$ valores uma vez. Cada um dos $N(N-1)/2$ valores com $k < n$ é calculado
uma vez, em qualquer ordem em que venham, e faz duas chamadas quando é. Isso dá

$$
\frac{N(N+1)}{2} + 2 \cdot \frac{N(N-1)}{2} = \frac{N(3N - 1)}{2}
$$

chamadas: 145 para 10 linhas. A profundidade da pilha continua em $N - 1$ quadros, já que os programas começam
da última linha. Laços que enchem a tabela da linha 1 para baixo não fazem chamada nenhuma, e não precisam de
pilha para os valores: cada um já está lá quando a linha seguinte o pede. Contadas nos traços de memória, para
o segundo tipo com valores de 64 bits e com a impressão incluída, as instruções são:

| Linhas | recursão simples | memoizada | laços |
|---:|---:|---:|---:|
| 4 | 2322 | 2120 | 1398 |
| 8 | 30816 | 8972 | 5182 |
| 12 | 455278 | 22544 | 13286 |

Com quatro linhas, lembrar quase não compensa: a tabela custa mais ou menos o que poupa.

### No código

A tabela fica em `triangle`, em [lib/table.s](../stirling-triangles/lib/table.s), com 32 lugares de 8 bytes
por linha, para que o endereço de $(n, k)$ não precise de multiplicação:
$`\text{triangle} + 256\,n + 8\,k`$, dois deslocamentos e duas somas. Os lugares depois do fim de uma linha nunca
são usados; o preço é uma tabela de 6912 bytes para no máximo 351 valores.

## Inteiros de 64 bits em registradores de 32

A linha 13 do primeiro tipo ainda cabe numa palavra com sinal, e a linha 14 não: $c(14, 1) = 13!$ passa de
$2^{32}$. No RV32, um número de 64 bits ocupa dois registradores. A convenção de chamada o passa como um par,
com a palavra baixa no registrador de número menor: um argumento em `a0` e `a1`, um resultado em `a0` e `a1`.

### Multiplicar e somar

As duas recorrências precisam de $x m + y$, com $x$ e $y$ de 64 bits e $m$ pequeno. Escreva
$x = x_1 2^{32} + x_0$. Então

```math
x m = x_0 m + (x_1 m)\,2^{32} .
```

O produto $x_0 m$ tem até 64 bits. A extensão M dá a palavra baixa dele com `mul` e a alta com `mulhu`, a
versão sem sinal. Do produto $x_1 m$ só interessa a palavra baixa, porque o resto passa do bit 64. O RISC-V não
tem flag de vai-um, então o vai-um de uma soma se acha por uma comparação: uma soma de palavras sem sinal deu a
volta se, e só se, ficou menor do que uma das parcelas.

```text
mulhu   t0, a0, a2              # t0 = a palavra alta de x0 * m
mul     a1, a1, a2
add     a1, a1, t0              # a1 = a palavra alta de x * m
mul     a0, a0, a2              # a0 = a palavra baixa de x * m
add     a0, a0, a3              # mais a palavra baixa de y
sltu    t0, a0, a3              # t0 = 1 quando essa soma teve vai-um
add     a1, a1, a4
add     a1, a1, t0
```

### Exemplo resolvido: c(14, 2)

$`c(14, 2) = 13\,c(13, 2) + c(13, 1)`$, com $c(13, 2) = \texttt{0x58995180}$ e
$c(13, 1) = 12! = \texttt{0x1c8cfc00}$.

| Passo | Valor |
|---|---|
| `mulhu`: palavra alta de `0x58995180` × 13 | 4 |
| `mul`: palavra baixa | `0x7fc92380` |
| mais `0x1c8cfc00` | `0x9c561f80`, que não é menor que `0x1c8cfc00`: sem vai-um |
| palavra alta | 4 + 0 + 0 = 4 |

O resultado é `0x4_9c561f80`, que é 19.802.759.040.

### Imprimir 64 bits

O simulador imprime inteiros de 32 bits com sinal, então os programas escrevem os dígitos eles mesmos. Os
dígitos de um número são os restos de divisões por 10, começando pelo último dígito. O `divu` divide 32 bits
por 32 bits, e o número tem 64, então a divisão é feita em três pedaços, como na divisão longa à mão: a palavra
alta, depois os 16 bits de cima da palavra baixa, depois os 16 de baixo. Cada resto é no máximo 9, então o
resto e os 16 bits seguintes formam um número abaixo de $10 \cdot 2^{16}$, que cabe num registrador.

Para 19.802.759.040, os pedaços são 4, 40022 e 8064:

| Pedaço | Dividido por 10 | Quociente | Resto |
|---|---|---:|---:|
| palavra alta | 4 | 0 | 4 |
| metade de cima da palavra baixa | $4 \cdot 65536 + 40022 = 302166$ | 30216 | 6 |
| metade de baixo da palavra baixa | $6 \cdot 65536 + 8064 = 401280$ | 40128 | **0** |

O último dígito é 0, e o quociente é $30216 \cdot 65536 + 40128 = 1{.}980{.}275{.}904$, como deve ser.

### Até onde vão 64 bits

O maior valor da linha 21 do primeiro tipo e o da linha 26 do segundo ficam entre $2^{63}$ e $2^{64}$: só cabem
porque os números não têm sinal. A linha 22 tem $21!$, acima de $2^{65}$, e a linha 27 do segundo tipo também
não cabe. Os programas param aí, e a recursão simples para em 16 linhas, por causa do tempo.

## Erros comuns

- **Testar os casos base na ordem errada.** Com $n = k = 0$, a resposta é 1. Uma rotina que testa $k = 0$
  primeiro devolve 0.
- **Não testar $k > n$.** Sem esse teste, $S(0, 1)$ chama $S(-1, 1)$, e assim por diante até a pilha acabar.
- **Guardar o primeiro resultado num registrador `t` ou `a`.** A segunda chamada pode mudá-lo. O lugar dele é
  um registrador `s`, salvo no quadro.
- **`mulh` no lugar de `mulhu`.** Os dois diferem assim que a palavra baixa tem o bit de cima ligado, o que
  aqui quer dizer qualquer valor cuja metade baixa seja $2^{31}$ ou mais.
- **Procurar o vai-um depois de mudar a parcela.** `sltu t0, a0, a3` compara a soma com uma parcela que ainda
  tem de estar em `a3`.
- **Uma marca de "não calculado" que pode ser um resultado.** Com a coluna $k = 0$ na tabela, o 0 seria as duas
  coisas.

## Confira

1. Quantas chamadas leva $S(5, 2)$, e quantos quadros há na pilha no ponto mais fundo?
2. `stirling1` multiplica por $n - 1$ e `stirling2` por $k$. Que registrador de cada uma guarda o fator, e por
   que nenhuma precisa de um quadro maior que o da outra?
3. Rode `printf '2\n1\n11\n' | ./run computer-organization/stirling-triangles run` e confira o número de
   chamadas com a fórmula para 11 linhas. Quanto levariam 12 linhas?
4. Ache o dígito seguinte de 19.802.759.040, a partir do quociente 1.980.275.904.

## Referências

- GRAHAM, Ronald L.; KNUTH, Donald E.; PATASHNIK, Oren. Concrete mathematics: a foundation for computer
  science. 2nd ed. Reading: Addison-Wesley, 1994. Para os números de Stirling dos dois tipos, as recorrências
  deles e as identidades entre os dois triângulos.
- PATTERSON, David A.; HENNESSY, John L. Computer organization and design RISC-V edition: the hardware
  software interface. 2nd ed. Morgan Kaufmann/Elsevier, 2021. Para as chamadas de procedimento, a pilha, e a
  multiplicação e a divisão de inteiros no RISC-V.
- RISC-V International. The RISC-V unprivileged ISA, versão 20260120. Para `mul`, `mulhu`, `divu` e `remu`.
- RISC-V International. RISC-V ELF psABI, "RISC-V Calling Conventions". Para os registradores de um valor de
  64 bits.
- OEIS Foundation. The On-Line Encyclopedia of Integer Sequences, A132393, A008277 e A000110. Para as primeiras
  linhas dos dois triângulos e os números de Bell.

Veja as [referências de organização de computadores](../../docs/references/computer-organization.md).
