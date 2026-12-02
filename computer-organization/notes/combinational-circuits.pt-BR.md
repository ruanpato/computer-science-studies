[English](combinational-circuits.md) · **Português**

# Circuitos combinacionais

Um circuito combinacional calcula as suas saídas só a partir das entradas: ele não tem memória, então as
mesmas entradas dão sempre as mesmas saídas, depois do tempo que os sinais levam para atravessar as suas
portas. Conversores de código e somadores são os primeiros circuitos desse tipo que a maioria das pessoas
constrói, e eles mostram como uma equação booleana vira uma descrição em VHDL que um simulador pode
conferir.

**Antes de ler:** números binários e as operações AND, OR e NOT.
**Neste repositório:** [sistemas digitais](../digital-systems/README.pt-BR.md), os conversores de código Gray
e os somadores em VHDL; [circuitos sequenciais](../sequential-circuits/README.pt-BR.md), um somador de 6 bits
em complemento de dois.

## Funções booleanas e XOR

Um circuito combinacional com $n$ entradas é uma função booleana: uma tabela com $2^n$ linhas, uma por
combinação das entradas, que dá cada saída. Um circuito é um jeito de calcular essa tabela com portas; a
mesma tabela tem muitos circuitos.

A porta que mais aparece nesta área é o OU exclusivo, XOR, escrito $\oplus$: a saída dela é 1 quando
exatamente uma das suas duas entradas é 1.

| $a$ | $b$ | $a \oplus b$ | $a \cdot b$ (AND) |
|---|---|---|---|
| 0 | 0 | 0 | 0 |
| 0 | 1 | 1 | 0 |
| 1 | 0 | 1 | 0 |
| 1 | 1 | 0 | 1 |

Dois fatos sobre o XOR fazem a maior parte do trabalho abaixo:

- $a \oplus b$ é o último bit de $a + b$, e $a \cdot b$ é o vai-um dessa soma.
- O XOR desfaz a si mesmo: $(a \oplus b) \oplus b = a$, porque $b \oplus b = 0$.

Uma cadeia $a_1 \oplus a_2 \oplus \dots \oplus a_k$ é 1 quando um número ímpar dos $a_i$ é 1: ela é a
paridade da cadeia.

### Em VHDL

Uma arquitetura de fluxo de dados escreve cada saída como uma expressão das entradas, com `<=`. O simulador
calcula a expressão de novo toda vez que uma das suas entradas muda, que é como um circuito combinacional
se comporta. Os projetos daqui usam dois tipos para um fio: `bit`, que só é `'0'` ou `'1'`, e
`std_logic`, da biblioteca `ieee`, que também tem valores como `'U'` (não inicializado) e `'X'`
(desconhecido).

## Código Gray

Em binário, passar de um número para o seguinte pode mudar muitos bits de uma vez: de 7 (`0111`) para 8
(`1000`) os quatro mudam. Um circuito ou um sensor que lê os bits enquanto eles mudam pode ver um valor que
não é nenhum dos dois. No código Gray, dois números consecutivos diferem em exatamente um bit, então uma
leitura no meio de uma mudança é sempre um dos dois valores.

### Como funciona

Para um número binário de 4 bits $b_3 b_2 b_1 b_0$, o código Gray $g_3 g_2 g_1 g_0$ mantém o bit mais alto e
troca cada um dos outros bits pelo XOR dele com o bit acima:

$$
g_3 = b_3, \qquad g_i = b_{i+1} \oplus b_i \quad (i = 2, 1, 0)
$$

Na volta, cada bit binário é o XOR de todos os bits Gray, do mais alto até ele, isto é, a paridade desses
bits:

$$
b_3 = g_3, \qquad b_i = g_3 \oplus g_2 \oplus \dots \oplus g_i
$$

A segunda fórmula desfaz a primeira: $g_3 \oplus g_2 = b_3 \oplus (b_3 \oplus b_2) = b_2$, e assim por
diante para baixo, porque o XOR desfaz a si mesmo.

### Exemplo resolvido

Binário `0110` (6) para Gray:

| Bit | Fórmula | Valor |
|---|---|---|
| $g_3$ | $b_3$ | 0 |
| $g_2$ | $b_3 \oplus b_2 = 0 \oplus 1$ | 1 |
| $g_1$ | $b_2 \oplus b_1 = 1 \oplus 1$ | 0 |
| $g_0$ | $b_1 \oplus b_0 = 1 \oplus 0$ | 1 |

Então 6 é `0101` em código Gray. O 7 (`0111`) dá `0100`, que difere de `0101` só em $g_0$. A volta a partir
de `0101`: $b_3 = 0$, $b_2 = 0 \oplus 1 = 1$, $b_1 = 0 \oplus 1 \oplus 0 = 1$,
$b_0 = 0 \oplus 1 \oplus 0 \oplus 1 = 0$, que é `0110` de novo.

### Custo

O conversor para código Gray tem $n - 1$ portas XOR lado a lado, então o atraso dele é de uma porta,
qualquer que seja $n$. O conversor de volta, escrito como acima, precisa de uma cadeia: $b_0$ depende de
todos os $n$ bits Gray, então ele espera $n - 1$ portas XOR, uma depois da outra, a menos que elas sejam
arranjadas como uma árvore, de profundidade $\lceil \log_2 n \rceil$.

### No código

[`binary_to_gray.vhd`](../digital-systems/gray-code-converters/binary_to_gray.vhd) escreve a primeira fórmula
um bit por linha, de `gray(3) <= binary(3);` até `gray(0) <= binary(1) xor binary(0);`, e
[`gray_to_binary.vhd`](../digital-systems/gray-code-converters/gray_to_binary.vhd) escreve a segunda, até
`binary(0) <= gray(3) xor gray(2) xor gray(1) xor gray(0);`. Os testbenches deles percorrem as 16 entradas
e conferem cada saída com uma asserção.

## Somar bits

Um **meio somador** soma dois bits $a$ e $b$: o bit da soma é $a \oplus b$ e o vai-um é $a \cdot b$. Um
**somador completo** também recebe o vai-um $c$ do bit à sua direita:

$$
s = a \oplus b \oplus c, \qquad c_{\text{out}} = a \cdot b + c \cdot (a \oplus b)
$$

A soma é a paridade das três entradas. O vai-um é 1 quando os dois bits são 1, ou quando exatamente um
deles é 1 e chega um vai-um.

### Exemplo resolvido

| $a$ | $b$ | $c$ | $a \oplus b$ | $s$ | $c_{\text{out}}$ |
|---|---|---|---|---|---|
| 1 | 0 | 1 | 1 | 0 | 1 |
| 1 | 1 | 0 | 0 | 0 | 1 |
| 0 | 1 | 0 | 1 | 1 | 0 |

A primeira linha é $1 + 0 + 1 = 2$, binário `10`: soma 0, vai-um 1.

### Somadores com propagação de vai-um (ripple-carry)

Pôr $n$ somadores completos lado a lado, cada um recebendo o vai-um que sai do que está à sua direita, dá
um somador de $n$ bits. Ele é pequeno, mas lento: o vai-um que entra no bit $i$ só é conhecido depois do
vai-um que entra no bit $i - 1$, então o último bit da soma espera um vai-um que atravessou todos os bits
antes dele. Contando cada porta AND, OR e XOR como um atraso, o vai-um acrescenta dois atrasos por bit, e o
atraso cresce linearmente com $n$:

$$
T_{\text{ripple}}(n) = \Theta(n)
$$

O [`signed_adder.vhd`](../sequential-circuits/signed-adder/signed_adder.vhd), de 6 bits, propaga assim. Os
somadores do trabalho de sistemas digitais não: eles calculam cada vai-um de um bloco
de 4 bits direto das entradas, que é o assunto da
[antecipação de vai-um (carry lookahead)](carry-lookahead.pt-BR.md). A soma de cada bit continua sendo a
soma do somador completo: `sum(1) <= x(1) xor y(1) xor carry(1);` em
[`adder_4_bits.vhd`](../digital-systems/eight-bit-adder/adder_4_bits.vhd).

### Números negativos em complemento de dois

Em **complemento de dois** com $n$ bits, o bit mais alto tem peso negativo:

```math
x = -x_{n-1} \, 2^{n-1} + \sum_{i=0}^{n-2} x_i \, 2^i
```

Seis bits vão de $-32$ (`100000`) a $31$ (`011111`). Para trocar o sinal de um número, inverta todos os bits e
some 1: $7$ é `000111`, os bits dele invertidos são `111000`, e mais um dá `111001`, que é
$-32 + 16 + 8 + 1 = -7$.

O mesmo somador serve às duas leituras. O peso do bit mais alto muda $2^n$ de uma para a outra, e o somador
trabalha módulo $2^n$, então ele não percebe. A subtração vem de graça: $x - y = x + \overline{y} + 1$, com o
1 entrando como o primeiro vai-um.

O que muda é como saber que o resultado não cabe. Para números sem sinal, quem diz é o vai-um que sai do
último bit. Para complemento de dois é o **overflow**: dois números do mesmo sinal cuja soma mostra o outro
sinal. Isso acontece exatamente quando o vai-um que entra no bit mais alto e o que sai dele são diferentes:

$$
\text{overflow} = c_n \oplus c_{n-1}
$$

| Soma em seis bits | Resultado | $c_6$ | $c_5$ | Overflow |
|---|---|---|---|---|
| $20 + (-7)$: `010100 + 111001` | `001101` = 13 | 1 | 1 | 0: certo, e o vai-um que sai é descartado |
| $31 + 1$: `011111 + 000001` | `100000` = $-32$ | 0 | 1 | 1: 32 não cabe |
| $-32 + (-1)$: `100000 + 111111` | `011111` = 31 | 1 | 0 | 1: $-33$ não cabe |

[`signed_adder.vhd`](../sequential-circuits/signed-adder/signed_adder.vhd) é esse somador, com um somador
completo por bit, e o testbench dele compara todas as somas de dois números de 6 bits com inteiros.

## Erros comuns

- **Ler os bits na ordem errada.** Os vetores daqui são declarados `(3 downto 0)`, então `"0110"` é
  $b_3 b_2 b_1 b_0$ e `binary(0)` é o bit mais à direita. Um vetor declarado `(0 to 3)` se lê no sentido
  contrário.
- **Esperar um atraso da simulação.** Uma descrição de fluxo de dados sem `after` não tem atrasos de porta:
  as saídas mudam no mesmo instante que as entradas. Os testbenches daqui conferem cada saída 1 ns depois de
  as entradas mudarem, o que só espera o simulador se estabilizar. Uma simulação como esta não consegue
  mostrar que um somador ripple-carry é mais lento.
- **Construir o código Gray com o XOR do bit abaixo.** Cada bit Gray usa o bit acima dele, $b_{i+1}$, e o
  bit mais alto fica como está. Usar $b_{i-1}$ dá outro código, em que números consecutivos podem diferir
  em mais de um bit.

## Teste-se

1. Por que uma leitura feita no meio de uma mudança de um contador Gray sempre dá um dos dois valores?
2. Escreva o código Gray de 8 e de 9, e confira que eles diferem em um bit.
3. Troque `gray(1) <= binary(2) xor binary(1);` para usar `binary(0)` no lugar de `binary(2)` e rode
   `./run computer-organization/digital-systems test`: qual asserção falha primeiro, e para qual entrada?

## Referências

- ASHENDEN, Peter J. The student's guide to VHDL. 2nd ed. Morgan Kaufmann, 2008. Para o próprio VHDL:
  entidades, arquiteturas, sinais e testbenches.
- D'AMORE, Roberto. VHDL: descrição e síntese de circuitos digitais. LTC, 2005. Para a descrição de
  circuitos combinacionais em VHDL, em português.

Veja as [referências de organização de computadores](../../docs/references/computer-organization.md).
