[English](README.md) · **Português**

# Circuitos lógicos

Dois decodificadores levados da tabela verdade a um circuito de portas que abre no Logisim Evolution: um transforma uma
letra em ASCII numa cela braille e o outro transforma quatro bits num dígito de um display de sete segmentos. Cada passo
do caminho está aqui: a expressão, os mapas de Karnaugh, as portas antes e depois deles, e os vetores de teste por que o
circuito simulado tem que passar. O conversor de ASCII para braille recria de memória um projeto anterior.

| | |
|---|---|
| Área | [Organização de computadores](../README.pt-BR.md) |
| Linguagem e ferramentas | Logisim Evolution 5.1.0, Java 25, JUnit |
| Roda em | `java` |

## O que pede

Dois circuitos combinacionais, cada um com:

- a tabela verdade, com as entradas cuja saída não importa;
- a expressão booleana que a tabela dá, e uma simplificada, achada com mapas de Karnaugh;
- um circuito de portas com entradas e saídas com nome, num arquivo do Logisim Evolution;
- um arquivo de vetores de teste com a tabela verdade inteira, por que o circuito simulado passa.

| Arquivo | Entradas | Saídas |
|---|---|---|
| [`circuits/braille.circ`](circuits/braille.circ) | de `b5` a `b1`, os cinco bits baixos de uma letra em ASCII | de `dot1` a `dot6`, 1 para um ponto em relevo, e seis LEDs que mostram a cela |
| [`circuits/seven-segment.circ`](circuits/seven-segment.circ) | de `d3` a `d0`, um número em quatro bits | de `a` a `g`, 1 para um segmento aceso, e um display |
| [`circuits/majority.circ`](circuits/majority.circ) | `a`, `b`, `c` | `m`, 1 quando duas ou mais entradas são 1; um circuito pequeno de aquecimento |

[`vectors/`](vectors/) tem o arquivo de vetores de teste de cada um.

## Como rodar

### Em container

Da raiz do repositório (veja no [guia de execução](../../docs/running.pt-BR.md) a primeira configuração):

```sh
./run computer-organization/logic-circuits test     # simula os circuitos e confere os circuitos, os mapas e este arquivo
./run computer-organization/logic-circuits demo     # uma sessão com roteiro, sem entrada
./run computer-organization/logic-circuits run      # a lista de comandos
./run computer-organization/logic-circuits run write coffee   # uma palavra em braille, pelo circuito
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos.

### Na janela do simulador

O [Logisim Evolution](https://github.com/logisim-evolution/logisim-evolution/releases/tag/v5.1.0) é um jar só:

```sh
java -jar logisim-evolution-5.1.0-all.jar circuits/braille.circ
```

Com a ferramenta de testar valores, a mão, um clique numa entrada muda o valor dela, e os fios e os LEDs acompanham. Para
rodar os vetores de teste, abra *Simulate → Test vector*, escolha *Load Vector* e pegue o arquivo de `vectors/` com o nome
do circuito. O mesmo teste tem um comando, que precisa de uma tela; nele o último circuito se chama `seven_segment`,
porque o simulador não aceita hífen num nome:

```sh
java -jar logisim-evolution-5.1.0-all.jar --test-vector braille vectors/braille.txt circuits/braille.circ
```

### Nativo

O Logisim Evolution vem no jar acima, e `LOGISIM_JAR` diz onde ele está. Nesta pasta:

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | JDK 25 e o jar | `sh build.sh && LOGISIM_JAR=/caminho/do.jar sh demo.sh` |
| macOS | JDK 25 e o jar | `sh build.sh && LOGISIM_JAR=/caminho/do.jar sh demo.sh` |
| Windows | WSL, com os requisitos do Linux | `sh build.sh && LOGISIM_JAR=/caminho/do.jar sh demo.sh` |

O `sh test.sh` também precisa de `JUNIT_JAR`, o caminho do jar JUnit Platform Console Standalone. Os comandos desta tabela
e os da janela não foram rodados nativamente; todo o resto foi rodado no container.

### Exemplo

As letras vêm das saídas de `circuits/braille.circ`, lidas do simulador. Os círculos cheios são os pontos em relevo.

<!-- generated: run write Free coffee -->

```text
$ ./run computer-organization/logic-circuits run write Free coffee
● ●   ● ·   ● ·   ● ·   · ·   ● ●   ● ·   ● ●   ● ●   ● ·   ● ·
● ·   ● ●   · ●   · ●   · ·   · ·   · ●   ● ·   ● ·   · ●   · ●
· ·   ● ·   · ·   · ·   · ·   · ·   ● ·   · ·   · ·   · ·   · ·
F     r     e     e           c     o     f     f     e     e

⠋⠗⠑⠑⠀⠉⠕⠋⠋⠑⠑
```

<!-- end -->

## Aquecimento: a maioria de três

Três amigos votam na pizza, e a saída é 1 quando dois ou mais dizem sim. A tabela tem quatro linhas com 1:

<!-- generated: rows majority -->

| Linha | a | b | c | m |
|---|---|---|---|---|
| 0 | 0 | 0 | 0 | 0 |
| 1 | 0 | 0 | 1 | 0 |
| 2 | 0 | 1 | 0 | 0 |
| 3 | 0 | 1 | 1 | 1 |
| 4 | 1 | 0 | 0 | 0 |
| 5 | 1 | 0 | 1 | 1 |
| 6 | 1 | 1 | 0 | 1 |
| 7 | 1 | 1 | 1 | 1 |

<!-- end -->

Ler a tabela linha a linha dá um produto para cada 1, com todas as entradas nele:

$$
m = \overline{a} b c + a \overline{b} c + a b \overline{c} + a b c
$$

No mapa de Karnaugh as colunas vão 00, 01, 11, 10, para que vizinhas difiram numa entrada só. Dois vizinhos com 1 são um
produto sem aquela entrada. Em cada casa, as letras depois do valor são os grupos que a pegam:

<!-- generated: run map majority m -->

```text
$ ./run computer-organization/logic-circuits run map majority m
    b c
a   00      01      11      10
0   0       0       1 C     0
1   0       1 B     1 ABC   1 A

A  a b            2 cells
B  a c            2 cells
C  b c            2 cells

m = a b + a c + b c
```

<!-- end -->

O apóstrofo, no texto do programa, é a barra das fórmulas: `a'` é $\overline{a}$. A casa do meio está nos três grupos, e
isso pode: um grupo pode pegar casas que outros já têm. O circuito:

<!-- generated: diagram majority -->

```mermaid
flowchart LR
    p0["AND: a b"]
    in_a([a]) --> p0
    in_b([b]) --> p0
    p1["AND: a c"]
    in_a([a]) --> p1
    in_c([c]) --> p1
    p2["AND: b c"]
    in_b([b]) --> p2
    in_c([c]) --> p2
    p0 & p1 & p2 --> or_0{{OR}}
    or_0 --> out_0([m])
```

<!-- end -->

## Circuito 1: de ASCII para braille

Uma cela braille tem seis lugares para pontos, numerados de 1 a 3 descendo pelo lado esquerdo e de 4 a 6 pelo direito.

### De onde vêm as cinco entradas

O ASCII tem sete bits, que a RFC 20 numera de `b7`, o mais alto, a `b1`:

| Caracteres | `b7` `b6` | de `b5` a `b1` |
|---|---|---|
| letras maiúsculas | 10 | o lugar da letra no alfabeto, de 1 a 26 |
| letras minúsculas | 11 | o mesmo lugar |
| espaço | 01 | 00000 |

Os dois bits altos só separam uma maiúscula de uma minúscula, e as duas têm a mesma cela. Cinco bits bastam para as 26
letras e o espaço, e quatro não, porque têm 16 valores. Por isso o circuito lê de `b5` a `b1`.

O que ele não lê tem um preço: todo caractere ASCII tem cinco bits baixos, e o circuito toma o `!`, que é 0100001, pela
letra `a`. Quem o usa dá a ele só letras e espaços, e o comando `write` recusa o resto. Uma letra maiúscula dá a cela da
minúscula; o braille marca a maiúscula com outra cela antes dela, que é um segundo símbolo e não uma saída deste circuito.

Os valores de 27 a 31 não são de nenhuma letra, então a tabela não pede nada ali: cada saída é um $x$, um "tanto faz".

### Tabela verdade

<details>
<summary>As 27 linhas com uma letra ou um espaço</summary>

<!-- generated: rows braille -->

| Linha | Letra | b5 | b4 | b3 | b2 | b1 | dot1 | dot2 | dot3 | dot4 | dot5 | dot6 | Cela |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | espaço | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | ⠀ |
| 1 | a | 0 | 0 | 0 | 0 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | ⠁ |
| 2 | b | 0 | 0 | 0 | 1 | 0 | 1 | 1 | 0 | 0 | 0 | 0 | ⠃ |
| 3 | c | 0 | 0 | 0 | 1 | 1 | 1 | 0 | 0 | 1 | 0 | 0 | ⠉ |
| 4 | d | 0 | 0 | 1 | 0 | 0 | 1 | 0 | 0 | 1 | 1 | 0 | ⠙ |
| 5 | e | 0 | 0 | 1 | 0 | 1 | 1 | 0 | 0 | 0 | 1 | 0 | ⠑ |
| 6 | f | 0 | 0 | 1 | 1 | 0 | 1 | 1 | 0 | 1 | 0 | 0 | ⠋ |
| 7 | g | 0 | 0 | 1 | 1 | 1 | 1 | 1 | 0 | 1 | 1 | 0 | ⠛ |
| 8 | h | 0 | 1 | 0 | 0 | 0 | 1 | 1 | 0 | 0 | 1 | 0 | ⠓ |
| 9 | i | 0 | 1 | 0 | 0 | 1 | 0 | 1 | 0 | 1 | 0 | 0 | ⠊ |
| 10 | j | 0 | 1 | 0 | 1 | 0 | 0 | 1 | 0 | 1 | 1 | 0 | ⠚ |
| 11 | k | 0 | 1 | 0 | 1 | 1 | 1 | 0 | 1 | 0 | 0 | 0 | ⠅ |
| 12 | l | 0 | 1 | 1 | 0 | 0 | 1 | 1 | 1 | 0 | 0 | 0 | ⠇ |
| 13 | m | 0 | 1 | 1 | 0 | 1 | 1 | 0 | 1 | 1 | 0 | 0 | ⠍ |
| 14 | n | 0 | 1 | 1 | 1 | 0 | 1 | 0 | 1 | 1 | 1 | 0 | ⠝ |
| 15 | o | 0 | 1 | 1 | 1 | 1 | 1 | 0 | 1 | 0 | 1 | 0 | ⠕ |
| 16 | p | 1 | 0 | 0 | 0 | 0 | 1 | 1 | 1 | 1 | 0 | 0 | ⠏ |
| 17 | q | 1 | 0 | 0 | 0 | 1 | 1 | 1 | 1 | 1 | 1 | 0 | ⠟ |
| 18 | r | 1 | 0 | 0 | 1 | 0 | 1 | 1 | 1 | 0 | 1 | 0 | ⠗ |
| 19 | s | 1 | 0 | 0 | 1 | 1 | 0 | 1 | 1 | 1 | 0 | 0 | ⠎ |
| 20 | t | 1 | 0 | 1 | 0 | 0 | 0 | 1 | 1 | 1 | 1 | 0 | ⠞ |
| 21 | u | 1 | 0 | 1 | 0 | 1 | 1 | 0 | 1 | 0 | 0 | 1 | ⠥ |
| 22 | v | 1 | 0 | 1 | 1 | 0 | 1 | 1 | 1 | 0 | 0 | 1 | ⠧ |
| 23 | w | 1 | 0 | 1 | 1 | 1 | 0 | 1 | 0 | 1 | 1 | 1 | ⠺ |
| 24 | x | 1 | 1 | 0 | 0 | 0 | 1 | 0 | 1 | 1 | 0 | 1 | ⠭ |
| 25 | y | 1 | 1 | 0 | 0 | 1 | 1 | 0 | 1 | 1 | 1 | 1 | ⠽ |
| 26 | z | 1 | 1 | 0 | 1 | 0 | 1 | 0 | 1 | 0 | 1 | 1 | ⠵ |

<!-- end -->

</details>

As letras de `a` a `j` usam os quatro pontos de cima. De `k` a `t` são as mesmas dez com o ponto 3, e `u`, `v`, `x`, `y` e
`z` são de `a` a `e` com os pontos 3 e 6. O `w` está fora da sequência, porque o alfabeto francês de Louis Braille não o
usava, e essa única letra abre um buraco no mapa do ponto 3.

### Mapas de Karnaugh

Cinco entradas fazem 32 casas, que vão em dois mapas de 16, um para cada valor de `b5`. Uma casa de um mapa também é vizinha
da casa no mesmo lugar do outro, já que só `b5` muda entre elas. O ponto 3 está em relevo de `k` a `z`, menos no `w`:

<!-- generated: run map braille dot3 -->

```text
$ ./run computer-organization/logic-circuits run map braille dot3
b5 = 0
        b2 b1
b4 b3   00      01      11      10
00      0       0       0       0
01      0       0       0       0
11      1 D     1 D     1 DE    1 D
10      0       0       1 E     0

b5 = 1
        b2 b1
b4 b3   00      01      11      10
00      1 ABC   1 AB    1 A     1 AC
01      1 BC    1 B     0       1 C
11      x BCD   x BD    x DE    x CD
10      1 ABC   1 AB    x AE    1 AC

A  b5 b3'         8 cells
B  b5 b2'         8 cells
C  b5 b1'         8 cells
D  b4 b3          8 cells
E  b4 b2 b1       4 cells

dot3 = b5 b3' + b5 b2' + b5 b1' + b4 b3 + b4 b2 b1
```

<!-- end -->

- `A`, `B` e `C` estão só no mapa de baixo, então `b5` está nos produtos deles. Eles contornam o 0 do `w`, linha 10111:
  `b3`, `b2` e `b1` são 1 ali, e cada um dos três grupos pega um deles invertido.
- `D` e `E` estão nos mesmos lugares dos dois mapas, então `b5` não está nos produtos deles.
- Os grupos pegam as casas com `x`, que os deixam maiores. Sem elas, `D` seria só a metade de cima dele.

`./run computer-organization/logic-circuits run map braille dot1` mostra os mapas dos outros pontos. A menor soma de cada
saída:

<!-- generated: sums braille -->

| Saída | Linhas com 1 | Produtos | Expressão simplificada |
|---|---|---|---|
| `dot1` | 21 | 7 | $`b_5\, b_4 + \overline{b_5}\, b_3 + b_5\, \overline{b_3}\, \overline{b_2} + \overline{b_5}\, b_2\, b_1 + b_4\, \overline{b_2}\, \overline{b_1} + \overline{b_4}\, b_2\, \overline{b_1} + \overline{b_4}\, \overline{b_2}\, b_1`$ |
| `dot2` | 14 | 6 | $`b_5\, \overline{b_4}\, \overline{b_3} + b_5\, \overline{b_4}\, \overline{b_1} + \overline{b_4}\, b_3\, b_2 + \overline{b_5}\, b_4\, \overline{b_3}\, \overline{b_2} + \overline{b_5}\, b_4\, \overline{b_2}\, \overline{b_1} + \overline{b_5}\, \overline{b_3}\, b_2\, \overline{b_1}`$ |
| `dot3` | 15 | 5 | $`b_5\, \overline{b_3} + b_5\, \overline{b_2} + b_5\, \overline{b_1} + b_4\, b_3 + b_4\, b_2\, b_1`$ |
| `dot4` | 15 | 6 | $`b_5\, \overline{b_3}\, \overline{b_2} + b_5\, \overline{b_2}\, \overline{b_1} + b_4\, \overline{b_2}\, b_1 + \overline{b_4}\, b_2\, b_1 + \overline{b_5}\, \overline{b_4}\, b_3\, \overline{b_1} + \overline{b_5}\, b_4\, b_2\, \overline{b_1}`$ |
| `dot5` | 13 | 7 | $`b_4\, b_3\, b_2 + b_3\, b_2\, b_1 + \overline{b_5}\, \overline{b_4}\, b_3\, \overline{b_2} + \overline{b_5}\, b_4\, \overline{b_3}\, \overline{b_1} + b_5\, b_3\, \overline{b_2}\, \overline{b_1} + b_5\, \overline{b_3}\, b_2\, \overline{b_1} + b_5\, \overline{b_3}\, \overline{b_2}\, b_1`$ |
| `dot6` | 6 | 3 | $`b_5\, b_4 + b_5\, b_3\, b_2 + b_5\, b_3\, b_1`$ |

<!-- end -->

Os pontos 1, 2, 4 e 5 trazem as letras de `a` a `j`, que Louis Braille não arrumou pelos bits dos lugares delas, e por isso
os uns deles se espalham pelos mapas e as somas são longas. O ponto 6, que segue o alfabeto, fica em três produtos.

### Portas

Cada retângulo é uma porta AND com o produto dela dentro, e cada hexágono é uma porta OR. As entradas e as suas portas NOT
ficam nos nomes dos produtos, e estão desenhadas no arquivo do circuito.

<!-- generated: diagram braille -->

```mermaid
flowchart LR
    p0["AND: b5 b4"]
    p1["AND: b5' b3"]
    p2["AND: b5 b3' b2'"]
    p3["AND: b5' b2 b1"]
    p4["AND: b4 b2' b1'"]
    p5["AND: b4' b2 b1'"]
    p6["AND: b4' b2' b1"]
    p7["AND: b5 b4' b3'"]
    p8["AND: b5 b4' b1'"]
    p9["AND: b4' b3 b2"]
    p10["AND: b5' b4 b3' b2'"]
    p11["AND: b5' b4 b2' b1'"]
    p12["AND: b5' b3' b2 b1'"]
    p13["AND: b5 b3'"]
    p14["AND: b5 b2'"]
    p15["AND: b5 b1'"]
    p16["AND: b4 b3"]
    p17["AND: b4 b2 b1"]
    p18["AND: b5 b2' b1'"]
    p19["AND: b4 b2' b1"]
    p20["AND: b4' b2 b1"]
    p21["AND: b5' b4' b3 b1'"]
    p22["AND: b5' b4 b2 b1'"]
    p23["AND: b4 b3 b2"]
    p24["AND: b3 b2 b1"]
    p25["AND: b5' b4' b3 b2'"]
    p26["AND: b5' b4 b3' b1'"]
    p27["AND: b5 b3 b2' b1'"]
    p28["AND: b5 b3' b2 b1'"]
    p29["AND: b5 b3' b2' b1"]
    p30["AND: b5 b3 b2"]
    p31["AND: b5 b3 b1"]
    p0 & p1 & p2 & p3 & p4 & p5 & p6 --> or_0{{OR}}
    or_0 --> out_0([dot1])
    p7 & p8 & p9 & p10 & p11 & p12 --> or_1{{OR}}
    or_1 --> out_1([dot2])
    p13 & p14 & p15 & p16 & p17 --> or_2{{OR}}
    or_2 --> out_2([dot3])
    p2 & p18 & p19 & p20 & p21 & p22 --> or_3{{OR}}
    or_3 --> out_3([dot4])
    p23 & p24 & p25 & p26 & p27 & p28 & p29 --> or_4{{OR}}
    or_4 --> out_4([dot5])
    p0 & p30 & p31 --> or_5{{OR}}
    or_5 --> out_5([dot6])
```

<!-- end -->

### As entradas que nenhuma letra usa

A tabela não pede nada das linhas 27 a 31, e o circuito simplificado levanta ali estes pontos:

<!-- generated: unused braille -->

| Linha | Caracteres | Pontos | Cela |
|---|---|---|---|
| 27 | `[`, `{` | 1-3-6 | ⠥ |
| 28 | `\`, `\|` | 1-3-4-5-6 | ⠽ |
| 29 | `]`, `}` | 1-3-4-6 | ⠭ |
| 30 | `^`, `~` | 1-3-5-6 | ⠵ |
| 31 | `_`, DEL | 1-3-5-6 | ⠵ |

<!-- end -->

São de novo as celas de `u`, `y`, `x` e `z`: o circuito não tem como dizer que não recebeu uma letra.

## Circuito 2: um display de sete segmentos

Os segmentos vão de `a`, no alto, no sentido do relógio até `f`, com `g` no meio:

```text
  aaa
 f   b
 f   b
  ggg
 e   c
 e   c
  ddd
```

A entrada é um dígito em quatro bits. Os dígitos são desenhados com as pernas do 6 e do 9, os segmentos `a` e `d`.

### Tabela verdade

As linhas de 10 a 15 não são dígito, então são todas $x$.

<!-- generated: rows seven-segment -->

| Linha | d3 | d2 | d1 | d0 | a | b | c | d | e | f | g |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 0 | 0 | 0 | 0 | 1 | 1 | 1 | 1 | 1 | 1 | 0 |
| 1 | 0 | 0 | 0 | 1 | 0 | 1 | 1 | 0 | 0 | 0 | 0 |
| 2 | 0 | 0 | 1 | 0 | 1 | 1 | 0 | 1 | 1 | 0 | 1 |
| 3 | 0 | 0 | 1 | 1 | 1 | 1 | 1 | 1 | 0 | 0 | 1 |
| 4 | 0 | 1 | 0 | 0 | 0 | 1 | 1 | 0 | 0 | 1 | 1 |
| 5 | 0 | 1 | 0 | 1 | 1 | 0 | 1 | 1 | 0 | 1 | 1 |
| 6 | 0 | 1 | 1 | 0 | 1 | 0 | 1 | 1 | 1 | 1 | 1 |
| 7 | 0 | 1 | 1 | 1 | 1 | 1 | 1 | 0 | 0 | 0 | 0 |
| 8 | 1 | 0 | 0 | 0 | 1 | 1 | 1 | 1 | 1 | 1 | 1 |
| 9 | 1 | 0 | 0 | 1 | 1 | 1 | 1 | 1 | 0 | 1 | 1 |

<!-- end -->

### Mapas de Karnaugh

Os sete mapas, com os seus grupos. A primeira linha e a última são vizinhas, e também a primeira coluna e a última: os
quatro cantos do mapa de `a` são um grupo, o `D`.

<!-- generated: run map seven-segment a -->

```text
$ ./run computer-organization/logic-circuits run map seven-segment a
        d1 d0
d3 d2   00      01      11      10
00      1 D     0       1 B     1 BD
01      0       1 C     1 BC    1 B
11      x A     x AC    x ABC   x AB
10      1 AD    1 A     x AB    x ABD

A  d3             8 cells
B  d1             8 cells
C  d2 d0          4 cells
D  d2' d0'        4 cells

a = d3 + d1 + d2 d0 + d2' d0'
```

<!-- end -->

<!-- generated: run map seven-segment b -->

```text
$ ./run computer-organization/logic-circuits run map seven-segment b
        d1 d0
d3 d2   00     01     11     10
00      1 AC   1 A    1 AB   1 A
01      1 C    0      1 B    0
11      x C    x      x B    x
10      1 AC   1 A    x AB   x A

A  d2'            8 cells
B  d1 d0          4 cells
C  d1' d0'        4 cells

b = d2' + d1 d0 + d1' d0'
```

<!-- end -->

<!-- generated: run map seven-segment c -->

```text
$ ./run computer-organization/logic-circuits run map seven-segment c
        d1 d0
d3 d2   00      01      11      10
00      1 B     1 BC    1 C     0
01      1 AB    1 ABC   1 AC    1 A
11      x AB    x ABC   x AC    x A
10      1 B     1 BC    x C     x

A  d2             8 cells
B  d1'            8 cells
C  d0             8 cells

c = d2 + d1' + d0
```

<!-- end -->

<!-- generated: run map seven-segment d -->

```text
$ ./run computer-organization/logic-circuits run map seven-segment d
        d1 d0
d3 d2   00       01       11       10
00      1 C      0        1 B      1 BCD
01      0        1 E      0        1 D
11      x A      x AE     x A      x AD
10      1 AC     1 A      x AB     x ABCD

A  d3             8 cells
B  d2' d1         4 cells
C  d2' d0'        4 cells
D  d1 d0'         4 cells
E  d2 d1' d0      2 cells

d = d3 + d2' d1 + d2' d0' + d1 d0' + d2 d1' d0
```

<!-- end -->

<!-- generated: run map seven-segment e -->

```text
$ ./run computer-organization/logic-circuits run map seven-segment e
        d1 d0
d3 d2   00     01     11     10
00      1 A    0      0      1 AB
01      0      0      0      1 B
11      x      x      x      x B
10      1 A    0      x      x AB

A  d2' d0'        4 cells
B  d1 d0'         4 cells

e = d2' d0' + d1 d0'
```

<!-- end -->

<!-- generated: run map seven-segment f -->

```text
$ ./run computer-organization/logic-circuits run map seven-segment f
        d1 d0
d3 d2   00       01       11       10
00      1 D      0        0        0
01      1 BCD    1 B      0        1 C
11      x ABCD   x AB     x A      x AC
10      1 AD     1 A      x A      x A

A  d3             8 cells
B  d2 d1'         4 cells
C  d2 d0'         4 cells
D  d1' d0'        4 cells

f = d3 + d2 d1' + d2 d0' + d1' d0'
```

<!-- end -->

<!-- generated: run map seven-segment g -->

```text
$ ./run computer-organization/logic-circuits run map seven-segment g
        d1 d0
d3 d2   00      01      11      10
00      0       0       1 C     1 C
01      1 BD    1 B     0       1 D
11      x ABD   x AB    x A     x AD
10      1 A     1 A     x AC    x AC

A  d3             8 cells
B  d2 d1'         4 cells
C  d2' d1         4 cells
D  d2 d0'         4 cells

g = d3 + d2 d1' + d2' d1 + d2 d0'
```

<!-- end -->

O segmento `g` tem duas menores somas, que diferem num produto: `d1 d0'` serviria no lugar de `d2 d0'`. O circuito tem a
segunda, porque o segmento `f` já precisa dele. As expressões:

<!-- generated: sums seven-segment -->

| Saída | Linhas com 1 | Produtos | Expressão simplificada |
|---|---|---|---|
| `a` | 8 | 4 | $`d_3 + d_1 + d_2\, d_0 + \overline{d_2}\, \overline{d_0}`$ |
| `b` | 8 | 3 | $`\overline{d_2} + d_1\, d_0 + \overline{d_1}\, \overline{d_0}`$ |
| `c` | 9 | 3 | $`d_2 + \overline{d_1} + d_0`$ |
| `d` | 7 | 5 | $`d_3 + \overline{d_2}\, d_1 + \overline{d_2}\, \overline{d_0} + d_1\, \overline{d_0} + d_2\, \overline{d_1}\, d_0`$ |
| `e` | 4 | 2 | $`\overline{d_2}\, \overline{d_0} + d_1\, \overline{d_0}`$ |
| `f` | 6 | 4 | $`d_3 + d_2\, \overline{d_1} + d_2\, \overline{d_0} + \overline{d_1}\, \overline{d_0}`$ |
| `g` | 7 | 4 | $`d_3 + d_2\, \overline{d_1} + \overline{d_2}\, d_1 + d_2\, \overline{d_0}`$ |

<!-- end -->

### Portas

Um produto de um literal só, como `d3`, é um fio e não uma porta.

<!-- generated: diagram seven-segment -->

```mermaid
flowchart LR
    p0(["d3"])
    p1(["d1"])
    p2["AND: d2 d0"]
    p3["AND: d2' d0'"]
    p4(["d2'"])
    p5["AND: d1 d0"]
    p6["AND: d1' d0'"]
    p7(["d2"])
    p8(["d1'"])
    p9(["d0"])
    p10["AND: d2' d1"]
    p11["AND: d1 d0'"]
    p12["AND: d2 d1' d0"]
    p13["AND: d2 d1'"]
    p14["AND: d2 d0'"]
    p0 & p1 & p2 & p3 --> or_0{{OR}}
    or_0 --> out_0([a])
    p4 & p5 & p6 --> or_1{{OR}}
    or_1 --> out_1([b])
    p7 & p8 & p9 --> or_2{{OR}}
    or_2 --> out_2([c])
    p0 & p3 & p10 & p11 & p12 --> or_3{{OR}}
    or_3 --> out_3([d])
    p3 & p11 --> or_4{{OR}}
    or_4 --> out_4([e])
    p0 & p6 & p13 & p14 --> or_5{{OR}}
    or_5 --> out_5([f])
    p0 & p10 & p13 & p14 --> or_6{{OR}}
    or_6 --> out_6([g])
```

<!-- end -->

### As entradas que não são dígito

Um $x$ é 1 quando um grupo o pega e 0 quando nenhum o pega, então o circuito também mostra algo de 10 a 15:

<!-- generated: run digits ABCDEF -->

```text
$ ./run computer-organization/logic-circuits run digits ABCDEF
 _    _    _    _    _    _
|_|  |_|  |_|  |_   |_   |_|
|_    _|   _|   _|  |_|   _|
10   11   12   13   14   15
```

<!-- end -->

O 11, o 12 e o 15 parecem um 9, o 13 um 5 e o 14 um 6, e o 10 é um 8 sem o lado direito de baixo. Um display que tem que
ficar apagado ali precisa dessas casas como zeros. Isso custa 26 portas em vez de 19, como mostra a tabela de
[quanto a simplificação economiza](#quanto-a-simplificação-economiza).

## Conceitos

- **Soma de produtos.** Uma tabela dá uma expressão com um produto para cada 1, que é certa e grande. Dois produtos que
  diferem numa entrada se juntam num só, sem ela.
- **Mapa de Karnaugh.** A tabela desenhada para que esses pares fiquem vizinhos. Um grupo tem 1, 2, 4, 8 ou 16 casas, e
  quanto maior ele é, menos literais tem o seu produto.
- **Tanto faz.** Uma casa com $x$ pode entrar num grupo que fica maior com ela, e pode ficar sozinha.
- **Implicantes primos.** Os grupos que não cabem em nenhum maior. Sempre se pode fazer uma menor soma só com eles, e é
  isso que o método de Quine e McCluskey procura, sem olhar para um desenho.

A explicação completa está em [circuitos combinacionais](../notes/combinational-circuits.pt-BR.md#mapas-de-karnaugh).

### Quanto a simplificação economiza

Uma porta conta uma vez, tenha quantas entradas tiver, então a tabela também soma as entradas de todas as portas.
"Compartilhados" quer dizer que um produto que várias saídas usam é uma porta só, como nos arquivos dos circuitos, e "com
x como 0" é um circuito cujas saídas são 0 nas linhas que não importam.

<!-- generated: gates -->

| Circuito | Produtos | NOT | AND | OR | Portas | Entradas de portas |
|---|---|---|---|---|---|---|
| `majority` | um por linha; cada saída sozinha | 3 | 4 | 1 | 8 | 19 |
| `majority` | simplificados; cada saída sozinha | 0 | 3 | 1 | 4 | 9 |
| `braille` | um por linha; cada saída sozinha | 5 | 84 | 6 | 95 | 509 |
| `braille` | simplificados, com x como 0; cada saída sozinha | 5 | 37 | 6 | 48 | 172 |
| `braille` | simplificados; cada saída sozinha | 5 | 34 | 6 | 45 | 144 |
| `braille` | um por linha; compartilhados | 5 | 26 | 6 | 37 | 219 |
| `braille` | simplificados, com x como 0; compartilhados | 5 | 30 | 6 | 41 | 149 |
| `braille` | simplificados; compartilhados | 5 | 32 | 6 | 43 | 139 |
| `seven-segment` | um por linha; cada saída sozinha | 4 | 49 | 7 | 60 | 249 |
| `seven-segment` | simplificados, com x como 0; cada saída sozinha | 4 | 26 | 7 | 37 | 103 |
| `seven-segment` | simplificados; cada saída sozinha | 3 | 16 | 7 | 26 | 61 |
| `seven-segment` | um por linha; compartilhados | 4 | 10 | 7 | 21 | 93 |
| `seven-segment` | simplificados, com x como 0; compartilhados | 4 | 15 | 7 | 26 | 71 |
| `seven-segment` | simplificados; compartilhados | 3 | 9 | 7 | 19 | 47 |

<!-- end -->

Saída por saída, a simplificação tira mais da metade das portas dos dois circuitos. Quando as saídas compartilham os
produtos, a versão do conversor lida linha a linha tem menos portas do que a simplificada: cada letra é um produto que
serve a todos os pontos dela, enquanto os mapas procuram o melhor de cada ponto sozinho. Essas portas têm cinco entradas
cada, e o circuito simplificado tem muito menos entradas no total.

## Testes

O `test.sh` confere o formato, roda os testes de unidade, compara os arquivos que o programa faz com os daqui e experimenta
os comandos. Cada teste diz em uma frase o que mostra.

- **O simulador contra os vetores e as expressões.** O `logisim --tty table` abre um circuito sem janela, experimenta todas
  as entradas e imprime a tabela verdade. Toda linha tem que concordar com o arquivo de vetores, onde `x` aceita os dois
  valores, e com as expressões simplificadas, também onde a tabela não pede nada. Uma cópia de um circuito com uma porta
  trocada tem que discordar.
- **Nenhuma soma menor.** As expressões das 14 saídas, de todas as tabelas de três entradas com 0, 1 e $x$, e de 360
  tabelas sorteadas de quatro e cinco entradas são comparadas com uma busca que não usa implicantes primos: o jeito mais
  barato de cobrir cada conjunto de uns com quaisquer produtos que caibam.
- **A tabela do alfabeto** segue o padrão das linhas do braille descrito acima.
- **Os desenhos.** Nos arquivos dos circuitos nenhum fio passa por cima de outro, e os fios só se encontram nas pontas.
- **Este arquivo.** Os mapas, as tabelas, os diagramas, as contagens e as sessões entre os comentários `generated` são feitos
  pelo programa, nos dois idiomas, e o teste falha quando um deles é diferente. O `sh update.sh` os escreve de novo.

```sh
./run computer-organization/logic-circuits test
```

## Limitações

- Os arquivos dos circuitos foram escritos pelo programa desta pasta, e não desenhados à mão no simulador. O simulador os
  simulou e os desenhou como imagens sem a janela dele; a janela mesma não foi usada.
- Cada saída é simplificada sozinha, e entre somas iguais o circuito fica com as que compartilham mais portas. Uma
  simplificação de todas as saídas juntas pode achar um circuito menor.
- "Menor" é o menor número de produtos e, depois, o de literais, com portas de quantas entradas precisarem. Uma família real
  de portas tem no máximo um certo número de entradas, e outras formas, com portas XOR ou com mais níveis, podem ser menores.
- O conversor conhece as 26 letras e o espaço: nada de dígitos, pontuação, letras com acento nem sinal de maiúscula.
- A simulação não tem atrasos, então não mostra os valores falsos e curtos que uma saída pode ter enquanto as entradas
  mudam.

## Além do enunciado

- **Um minimizador em Java** que acha as somas, os mapas e a contagem de portas, e desenha a partir deles o arquivo do
  circuito: `run map seven-segment d`, `run sums braille` e `run gates braille`.
- **Texto e dígitos pelos circuitos simulados**, no terminal: `run write free coffee` e `run digits 1990`.
- **LEDs na forma de uma cela braille e um display** ao lado das portas, nos arquivos dos circuitos.
- **A comparação de portas** antes e depois da simplificação, com e sem produtos compartilhados, e com as linhas que não
  importam mantidas em 0: `run gates seven-segment`.
- **Os mesmos dois decodificadores em [VHDL](vhdl/README.pt-BR.md)**, conferidos contra os mesmos arquivos de vetores.

## Referências

- CERF, Vint. ASCII format for network interchange. RFC 20, 1969. Os códigos dos caracteres e os nomes dos bits.
- DUXBURY SYSTEMS. Louis Braille and the braille system. Os pontos de cada letra, e por que o `w` está fora da sequência.
- KARNAUGH, Maurice. The map method for synthesis of combinational logic circuits. 1953. Os mapas.
- MCCLUSKEY, Edward J. Minimization of Boolean functions. 1956. O método do minimizador.
- HARRIS, David M.; HARRIS, Sarah L. Digital design and computer architecture. Morgan Kaufmann, 2007. Equações booleanas, portas e mapas.

Veja as [referências de organização de computadores](../../docs/references/computer-organization.md).
