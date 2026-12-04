[English](combinational-circuits.md) · **Português**

# Circuitos combinacionais

Um circuito combinacional calcula as suas saídas só a partir das entradas: ele não tem memória, então as
mesmas entradas dão sempre as mesmas saídas, depois do tempo que os sinais levam para atravessar as suas
portas. Conversores de código e somadores são os primeiros circuitos desse tipo que a maioria das pessoas
constrói, e eles mostram como uma equação booleana vira uma descrição em VHDL que um simulador pode
conferir. Dois decodificadores mostram o caminho antes da equação: de uma tabela a uma soma de produtos pequena.

**Antes de ler:** números binários e as operações AND, OR e NOT.
**Neste repositório:** [sistemas digitais](../digital-systems/README.pt-BR.md), os conversores de código Gray
e os somadores em VHDL; [circuitos lógicos](../logic-circuits/README.pt-BR.md), dois decodificadores da tabela
verdade às portas; [circuitos sequenciais](../sequential-circuits/README.pt-BR.md), um somador de 6 bits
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

## Da tabela às portas

Toda tabela tem um circuito, e o caminho até ele é mecânico. Um **literal** é uma entrada ou o inverso dela, $a$ ou
$\overline{a}$. O produto de todas as entradas que é 1 só em uma linha é o **mintermo** daquela linha: na linha 101 de três
entradas ele é $a \overline{b} c$. A soma dos mintermos das linhas com 1 é a tabela:

```math
f = \sum_{r \,:\, f(r) = 1} m_r
```

Cada produto é uma porta AND, a soma é uma porta OR, e uma porta NOT dá cada inverso. Essa **soma de produtos** é certa e
grande. O que a diminui é uma regra só, aplicada enquanto der:

```math
p\, q + p\, \overline{q} = p\, (q + \overline{q}) = p
```

Dois produtos que diferem em um literal só, invertido em um deles, se juntam num produto sem ele.

## Mapas de Karnaugh

Um mapa de Karnaugh é a tabela desenhada para que os pares que a regra junta fiquem um ao lado do outro. As linhas e as
colunas vão em código Gray, 00, 01, 11, 10, então duas casas vizinhas diferem numa entrada só.

### Como funciona

1. Escreva a tabela no mapa: 1, 0, ou $x$ onde qualquer valor serve.
2. Cubra os uns com retângulos de 1, 2, 4, 8 ou 16 casas, sem nenhum 0. Um retângulo pode passar pela borda do mapa, porque
   a última coluna difere da primeira numa entrada só, e a última linha da primeira também. Os grupos podem se sobrepor.
3. Faça cada grupo do maior tamanho que der. Um grupo de $2^k$ casas num mapa de $n$ entradas é um produto de $n - k$
   literais: as entradas que não mudam dentro dele.
4. Escolha o menor número de grupos que cobre todos os uns.

Um $x$, um **tanto faz** (don't care), é uma linha que nunca acontece ou cuja saída ninguém lê. Ele pode entrar num grupo
que fica maior com ele, e nada pede para cobri-lo. O que o circuito dá naquela linha quem decide são os grupos: é 1 quando
um deles tem a casa.

### Exemplo resolvido

O segmento `e` de um display de sete segmentos, o de baixo à esquerda, acende nos dígitos 0, 2, 6 e 8. Os quatro bits da
entrada também formam os números de 10 a 15, que não são dígito:

| $d_3 d_2$ \ $d_1 d_0$ | 00 | 01 | 11 | 10 |
|---|---|---|---|---|
| **00** | 1 (A) | 0 | 0 | 1 (A, B) |
| **01** | 0 | 0 | 0 | 1 (B) |
| **11** | $x$ | $x$ | $x$ | $x$ (B) |
| **10** | 1 (A) | 0 | $x$ | $x$ (A, B) |

- O grupo A são os quatro cantos, que são vizinhos pelas bordas. Em todos eles $d_2 = 0$ e $d_0 = 0$, e as outras duas
  entradas mudam, então o produto dele é $`\overline{d_2}\, \overline{d_0}`$.
- O grupo B é a última coluna, onde $d_1 = 1$ e $d_0 = 0$: $`d_1\, \overline{d_0}`$.

Juntos eles têm os quatro uns, então $`e = \overline{d_2}\, \overline{d_0} + d_1\, \overline{d_0}`$: dois produtos de dois
literais, onde a tabela dava quatro produtos de quatro. O circuito acende o segmento para o 10 e o 14, cujas casas estão
nos grupos, e não para o 11, o 12, o 13 e o 15.

### Mais de quatro entradas

Com cinco entradas há dois mapas de 16 casas, um para cada valor da primeira entrada, e as casas no mesmo lugar dos dois
também são vizinhas. Um grupo no mesmo lugar dos dois mapas perde a primeira entrada do seu produto. Os
[mapas do conversor para braille](../logic-circuits/README.pt-BR.md#mapas-de-karnaugh) têm grupos dos dois tipos. Com seis
entradas são quatro mapas, e o olho começa a perder grupos.

### No código

O [`KarnaughMap.java`](../logic-circuits/src/KarnaughMap.java) escreve os mapas de três a cinco entradas com os seus grupos,
e `./run computer-organization/logic-circuits run map seven-segment e` imprime o de cima.

## O método de Quine e McCluskey

A mesma busca pode ser feita sem desenho, para qualquer número de entradas. Um grupo que não cabe em nenhum maior é um
**implicante primo**. Sempre se pode fazer uma menor soma só com primos: pôr no lugar de um grupo o primo que o contém não
cobre menos e nunca custa mais literais.

### Como funciona

1. Escreva em binário as linhas com 1 e com $x$. Junte todo par que difere em um bit, com um traço no lugar desse bit, e
   repita com os resultados: dois deles se juntam quando os traços estão nos mesmos lugares e um bit difere.
2. O que não se juntou com nada é primo.
3. Faça um quadro dos primos contra as linhas com 1. As linhas com $x$ não entram nele: elas ajudaram a deixar os grupos
   grandes, e ninguém precisa cobri-las.
4. Um 1 que um único primo cobre faz dele um primo **essencial**. Pegue os essenciais, e procure entre os outros o jeito
   mais barato de cobrir o que sobra.

### Exemplo resolvido

O segmento `e` de novo, com os uns 0000, 0010, 0110 e 1000, e $x$ de 1010 a 1111. As junções terminam em cinco primos:

| Primo | Produto | Linhas | 0000 | 0010 | 0110 | 1000 |
|---|---|---|---|---|---|---|
| `-0-0` | $`\overline{d_2}\, \overline{d_0}`$ | 0, 2, 8, 10 | sim | sim | | sim |
| `--10` | $`d_1\, \overline{d_0}`$ | 2, 6, 10, 14 | | sim | sim | |
| `1--0` | $`d_3\, \overline{d_0}`$ | 8, 10, 12, 14 | | | | sim |
| `1-1-` | $`d_3\, d_1`$ | 10, 11, 14, 15 | | | | |
| `11--` | $`d_3\, d_2`$ | 12, 13, 14, 15 | | | | |

Só o `-0-0` cobre o 0000 e só o `--10` cobre o 0110, então os dois são essenciais, e juntos eles cobrem tudo. É a soma que o
mapa deu.

### Custo

Num produto, cada entrada está, está invertida ou não está, então há $3^n$ produtos de $n$ entradas, e a primeira parte pode
passar por boa parte deles. A segunda parte é o problema de cobrir um conjunto com o menor número de conjuntos dados, para o
qual não se conhece método rápido. Com cinco entradas nenhuma das duas pesa; com dezenas, os programas abrem mão da garantia
da menor soma.

### No código

O [`Minimizer.java`](../logic-circuits/src/Minimizer.java) tem a primeira parte em `primes` e a segunda em `cover`, que
experimenta, para o 1 com menos escolhas, cada primo que o cobre. Ele guarda todas as somas que empatam como menores, e o
circuito fica com as que deixam as saídas compartilharem portas. Os testes dele comparam o custo de cada soma com uma busca
que não sabe nada de primos.

A menor soma de cada saída nem sempre é o menor circuito: quando várias saídas precisam do mesmo produto, uma porta serve a
todas, e a [comparação de portas](../logic-circuits/README.pt-BR.md#quanto-a-simplificação-economiza) tem um caso em que o
circuito lido linha a linha tem menos delas.

## Somar bits

Um **meio somador** soma dois bits $a$ e $b$: o bit da soma é $a \oplus b$ e o vai-um é $a \cdot b$. Um
**somador completo** também recebe o vai-um $c$ do bit à sua direita:

$$
s = a \oplus b \oplus c, \qquad c_{\text{out}} = a \cdot b + c \cdot (a \oplus b)
$$

A soma é a paridade das três entradas. O vai-um é 1 quando os dois bits são 1, ou quando exatamente um
deles é 1 e chega um vai-um. Ele é a maioria dos três, e um mapa de Karnaugh o dá como
$a b + a c + b c$; a forma acima tem o XOR de que a soma já precisa.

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

- **Escrever as colunas de um mapa como 00, 01, 10, 11.** Vizinhas difeririam em duas entradas, e os grupos seriam produtos
  de nada. A ordem é 00, 01, 11, 10.
- **Agrupar três ou seis casas.** Um produto tem $2^k$ casas. Três uns em linha são dois grupos de dois que se sobrepõem.
- **Cobrir todo $x$.** Um $x$ entra num grupo só quando o grupo fica maior com ele; um grupo feito só de $x$ é uma porta para
  nada.

## Teste-se

1. Por que uma leitura feita no meio de uma mudança de um contador Gray sempre dá um dos dois valores?
2. Escreva o código Gray de 8 e de 9, e confira que eles diferem em um bit.
3. Troque `gray(1) <= binary(2) xor binary(1);` para usar `binary(0)` no lugar de `binary(2)` e rode
   `./run computer-organization/digital-systems test`: qual asserção falha primeiro, e para qual entrada?

4. Ponha 0 no lugar de cada $x$ no mapa do segmento `e` e agrupe os uns de novo: quantos literais tem a soma agora?
5. No mapa do segmento `c`, três grupos de oito casas cobrem nove uns. Ache os três, e depois compare com
   `./run computer-organization/logic-circuits run map seven-segment c`.

## Referências

- ASHENDEN, Peter J. The student's guide to VHDL. 2nd ed. Morgan Kaufmann, 2008. Para o próprio VHDL:
  entidades, arquiteturas, sinais e testbenches.
- D'AMORE, Roberto. VHDL: descrição e síntese de circuitos digitais. LTC, 2005. Para a descrição de
  circuitos combinacionais em VHDL, em português.

- HARRIS, David M.; HARRIS, Sarah L. Digital design and computer architecture. Morgan Kaufmann, 2007. Para equações
  booleanas, mapas de Karnaugh e blocos combinacionais.
- KARNAUGH, Maurice. The map method for synthesis of combinational logic circuits. Transactions of the American Institute of
  Electrical Engineers, Part I, v. 72, n. 5, 1953. Para os mapas, pelo autor do método.
- MCCLUSKEY, Edward J. Minimization of Boolean functions. The Bell System Technical Journal, v. 35, n. 6, 1956. Para a busca
  da menor soma sem desenho.
- QUINE, W. V. The problem of simplifying truth functions. The American Mathematical Monthly, v. 59, n. 8, 1952. Para os
  implicantes primos.

Veja as [referências de organização de computadores](../../docs/references/computer-organization.md).
