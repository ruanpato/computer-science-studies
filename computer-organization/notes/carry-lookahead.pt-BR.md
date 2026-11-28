[English](carry-lookahead.md) · **Português**

# Antecipação de vai-um (carry lookahead)

Um somador com propagação de vai-um (ripple-carry) espera cada vai-um atravessar todos os bits antes dele.
Um somador com antecipação de vai-um calcula cada vai-um de um bloco direto das entradas, com um número fixo
de portas, então os vai-uns de todos os bits saem juntos. É o exemplo clássico de gastar mais portas para
deixar um circuito mais rápido.

**Antes de ler:** o XOR, o somador completo e o somador ripple-carry, em
[circuitos combinacionais](combinational-circuits.pt-BR.md).
**Neste repositório:** [sistemas digitais](../digital-systems/README.pt-BR.md): o somador de quatro bits com
antecipação de vai-um e o somador de oito bits feito de dois blocos com antecipação de vai-um.

## Gera e propaga

Olhe um bit $i$ da soma $x + y$ e pergunte o que ele faz com o vai-um $c_i$ que chega:

- se $x_i = y_i = 1$, o bit $i$ produz um vai-um de saída, chegue o que chegar: ele **gera** um;
- se exatamente um deles é 1, o vai-um de saída é o vai-um de entrada: o bit $i$ o **propaga**;
- se os dois são 0, nenhum vai-um sai do bit $i$.

Então cada bit ganha dois sinais, calculados a partir das suas próprias entradas e de nada mais:

$$
g_i = x_i \cdot y_i, \qquad p_i = x_i \oplus y_i
$$

e o vai-um que sai do bit $i$ é

$$
c_{i+1} = g_i + p_i \cdot c_i
$$

Alguns livros definem $p_i = x_i + y_i$ (OR). As equações do vai-um continuam certas, porque quando os dois
bits são 1, $g_i$ já produz o vai-um; os projetos daqui usam XOR, para que $p_i$ seja também a primeira
metade da soma, $s_i = p_i \oplus c_i$.

### Como funciona

Substitua $c_i$ na equação do vai-um pela própria equação dele, e de novo, até sobrar só $c_0$, o vai-um
que entra no bloco. Para um bloco de 4 bits:

$$
\begin{aligned}
c_1 &= g_0 + p_0 c_0 \\
c_2 &= g_1 + p_1 g_0 + p_1 p_0 c_0 \\
c_3 &= g_2 + p_2 g_1 + p_2 p_1 g_0 + p_2 p_1 p_0 c_0 \\
c_4 &= g_3 + p_3 g_2 + p_3 p_2 g_1 + p_3 p_2 p_1 g_0 + p_3 p_2 p_1 p_0 c_0
\end{aligned}
$$

Cada termo se lê como uma frase: "um vai-um chega ao bit 3 se o bit 2 gera um, ou se o bit 1 gera um e o
bit 2 o propaga, ou ...". Cada vai-um agora é uma soma de produtos de $g$, $p$ e $c_0$: um nível de portas
AND e uma porta OR, qualquer que seja a posição do bit.

```text
for each bit i:  g[i] = x[i] and y[i];  p[i] = x[i] xor y[i]          -- uma porta
for each bit i:  c[i] = OR of the products in the equations above   -- duas portas
for each bit i:  s[i] = p[i] xor c[i]                               -- uma porta
```

### Exemplo resolvido

Um par do testbench do somador de quatro bits: $x$ = `1001` (9), $y$ = `1110` (14) e $c_0 = 1$.

| Bit $i$ | 3 | 2 | 1 | 0 |
|---|---|---|---|---|
| $x_i$ | 1 | 0 | 0 | 1 |
| $y_i$ | 1 | 1 | 1 | 0 |
| $g_i$ | 1 | 0 | 0 | 0 |
| $p_i$ | 0 | 1 | 1 | 1 |

- $c_1 = g_0 + p_0 c_0 = 0 + 1 \cdot 1 = 1$
- $c_2 = g_1 + p_1 g_0 + p_1 p_0 c_0 = 0 + 0 + 1 = 1$
- $c_3 = g_2 + p_2 g_1 + p_2 p_1 g_0 + p_2 p_1 p_0 c_0 = 0 + 0 + 0 + 1 = 1$
- $c_4 = g_3 + \dots = 1$, porque $g_3 = 1$

Os bits da soma são $s_i = p_i \oplus c_i$: $s_0 = 1 \oplus 1 = 0$, $s_1 = 1 \oplus 1 = 0$,
$s_2 = 1 \oplus 1 = 0$ e $s_3 = 0 \oplus 1 = 1$. A soma é `1000` com um vai-um de saída 1, isto é,
$16 + 8 = 24 = 9 + 14 + 1$. A tabela em
[`expected/four-bit-adder.txt`](../digital-systems/expected/four-bit-adder.txt) tem a mesma linha em 80 ns:
`80 1001 1110 1000 1 1 0`.

### Custo

Contando cada porta como um atraso, e permitindo portas AND e OR com tantas entradas quantas uma equação
precisar: $g$ e $p$ levam um atraso, cada vai-um mais dois, e a soma mais um, então todo bit do bloco fica
pronto depois de quatro atrasos, contra cerca de $2n$ para o vai-um de um somador ripple-carry. O preço está
nas portas: a equação de $c_{i}$ tem $i + 1$ produtos, o último deles com $i + 1$ entradas, então o número
de portas cresce com o quadrado da largura do bloco, e portas com muitas entradas são mais lentas na
prática. Por isso os blocos são mantidos pequenos, de 4 bits, e combinados.

## Combinar blocos

Dois jeitos de construir um somador mais largo a partir de blocos de 4 bits aparecem neste repositório.

**O vai-um se propaga de bloco em bloco.** O somador de oito bits junta dois blocos de 4 bits com
antecipação de vai-um: o vai-um que sai do bloco baixo é o vai-um que entra no bloco alto. Dentro de cada
bloco os vai-uns são calculados antecipadamente; entre os blocos o vai-um se propaga, então um somador de
$n$ bits feito assim tem um atraso que cresce com $n / 4$.

**Um segundo nível de antecipação.** Um bloco também pode dar dois sinais sobre si mesmo, pelo mesmo
raciocínio de um bit:

$$
G = g_3 + p_3 g_2 + p_3 p_2 g_1 + p_3 p_2 p_1 g_0, \qquad P = p_3 p_2 p_1 p_0
$$

$G$ é 1 quando o bloco produz um vai-um de saída sozinho, e $P$ quando ele passa o vai-um de entrada por
todos os seus bits. O vai-um de saída dele é $G + P \cdot c_0$. Uma unidade de antecipação alimentada com o
$G$ e o $P$ de quatro blocos calcula os vai-uns deles com as mesmas equações de cima, um nível acima, e o
atraso cresce com $\log n$ em vez de $n$.

No exemplo resolvido, $G = 1$, porque $g_3 = 1$, e $P = 0$, porque $p_3 = 0$: a linha de 80 ns da tabela
mostra `1 0` nas colunas `group_generate` e `group_propagate`.

### No código

- [`lookahead_adder.vhd`](../digital-systems/four-bit-adder/lookahead_adder.vhd) escreve os vai-uns como
  somas de produtos dentro dos bits da soma, como em
  `sum(2) <= prop(2) xor ((carry_in and prop(0) and prop(1)) or
  (prop(1) and gen(0)) or gen(1));`, e dá `group_generate` e `group_propagate`. A pasta não tem unidade de
  segundo nível, então essas duas saídas são conferidas pelo testbench e não vão para nenhum outro lugar.
- [`lookahead_unit_8.vhd`](../digital-systems/eight-bit-adder/lookahead_unit_8.vhd) calcula de `carry(1)`
  a `carry(3)` e o `carry_out` de um bloco, e
  [`adder_8_bits.vhd`](../digital-systems/eight-bit-adder/adder_8_bits.vhd) junta dois blocos pelo sinal
  `carry_middle`.

## Erros comuns

- **Escrever as equações aninhadas.** O `lookahead_unit_8.vhd` as escreve fatoradas, como
  `carry(2) <= gen(1) or (prop(1) and (gen(0) or (prop(0) and carry_in)));`. A função é a mesma, mas,
  construída porta a porta como está escrita, essa expressão é de novo a cadeia de um somador ripple-carry;
  a forma de soma de produtos do `lookahead_adder.vhd` é a que tem profundidade fixa. Uma ferramenta de
  síntese pode reescrever qualquer uma das formas, e a simulação daqui não tem atrasos de porta, então não
  consegue distingui-las.
- **Achar que $P$ quer dizer "o bloco produz um vai-um".** $P = 1$ só diz que um vai-um de entrada
  atravessaria o bloco; com $c_0 = 0$ nenhum vai-um sai dele. Na tabela, o par `0101 + 1111` em 40 ns tem
  $G = 1$ e $P = 0$; nenhum par deste testbench tem $P = 1$.

## Teste-se

1. Por que $g_i$ e $p_i$ não dependem de nenhum vai-um?
2. Escreva o $c_4$ do exemplo resolvido a partir da equação, termo a termo, e confira que só $g_3$ o torna
   1.
3. Acrescente um par com $x \oplus y$ = `1111`, como `0101 + 1010`, ao testbench de
   `lookahead_adder_tb.vhd` e rode `./run computer-organization/digital-systems test`: o teste falha,
   porque a tabela da forma de onda agora é diferente; confira que a linha nova tem `group_propagate` = 1.

## Referências

- PATTERSON, David A.; HENNESSY, John L. Organização e projeto de computadores. 3. ed. Campus, 2005. Para
  a soma em hardware, do somador ripple-carry à antecipação de vai-um.
- D'AMORE, Roberto. VHDL: descrição e síntese de circuitos digitais. LTC, 2005. Para somadores escritos em
  VHDL.

Veja as [referências de organização de computadores](../../docs/references/computer-organization.md).
