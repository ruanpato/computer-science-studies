[English](README.md) · **Português**

# Sistemas digitais

Circuitos combinacionais em VHDL: conversores entre binário e código Gray, e somadores que calculam os
carries antecipadamente (carry lookahead) em vez de propagá-los de bit em bit.

| | |
|---|---|
| Área | [Organização de computadores](../README.pt-BR.md) |
| Linguagem e ferramentas | VHDL-2008 (`bit` e `std_logic`), GHDL |
| Roda em | `vhdl` |

## Conteúdo

Cada arquivo tem uma entidade e leva o nome dela.

### gray-code-converters

| Entidade | Portas | O que faz |
|---|---|---|
| `binary_to_gray` | entrada `binary(3:0)`; saída `gray(3:0)` | converte um número binário de 4 bits para código Gray: cada bit Gray é o XOR de dois bits binários vizinhos |
| `gray_to_binary` | entrada `gray(3:0)`; saída `binary(3:0)` | converte de volta: cada bit binário é o XOR dos bits Gray do mais alto até ele |
| `binary_to_gray_tb`, `gray_to_binary_tb` | nenhuma | testbenches que percorrem as 16 entradas, uma a cada 10 ns, e conferem cada saída |

### eight-bit-adder

| Entidade | Portas | O que faz |
|---|---|---|
| `generate_propagate_8` | entrada `x(3:0)`, `y(3:0)`; saída `gen(3:0)`, `prop(3:0)` | os sinais de geração (`x and y`) e de propagação (`x xor y`) de cada bit |
| `lookahead_unit_8` | entrada `x(3:0)`, `y(3:0)`, `carry_in`; saída `carry(3:1)`, `carry_out` | a unidade de carry lookahead: cada carry de um bloco de 4 bits calculado direto da geração, da propagação e do carry de entrada |
| `adder_4_bits` | entrada `x(3:0)`, `y(3:0)`, `carry_in`; saída `sum(3:0)`, `carry_out` | um somador de 4 bits construído sobre `lookahead_unit_8` |
| `adder_8_bits` | entrada `x(7:0)`, `y(7:0)`, `carry_in`; saída `sum(7:0)`, `carry_out` | um somador de 8 bits: dois blocos de 4 bits, com o carry do primeiro entrando no segundo |
| `adder_8_bits_tb` | nenhuma | um testbench com dez pares de operandos, um a cada 11 ns, e carry de entrada a partir de 77 ns, que confere cada soma |

### four-bit-adder

| Entidade | Portas | O que faz |
|---|---|---|
| `generate_propagate` | entrada `x(3:0)`, `y(3:0)`; saída `gen(3:0)`, `prop(3:0)` | os sinais de geração e de propagação de cada bit |
| `lookahead_adder` | entrada `x(3:0)`, `y(3:0)`, `carry_in`; saída `sum(3:0)`, `group_generate`, `group_propagate` | um somador de 4 bits com carry lookahead que também dá a geração e a propagação do bloco inteiro, para encadear blocos |
| `lookahead_adder_tb` | nenhuma | um testbench com doze pares de operandos, que confere a soma e as duas saídas do bloco |

## Como rodar

A pasta é um trabalho só: `test.sh` analisa cada projeto como VHDL-2008, com todo aviso tratado como erro,
elabora, roda os testbenches e compara cada forma de onda com uma tabela em `expected/`.

Em container, na raiz do repositório:

```sh
./run computer-organization/digital-systems test
```

As formas de onda são gravadas em `build/` como arquivos VCD e GHW, que o GTKWave abre. Uma à mão, nesta
pasta:

```sh
ghdl -a --std=08 eight-bit-adder/*.vhd
ghdl --elab-run --std=08 adder_8_bits_tb --stop-time=120ns --assert-level=error --vcd=adder.vcd
vcd-table adder.vcd        # na imagem vhdl; ou: gtkwave adder.vcd
```

Nativo, com o GHDL instalado:

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | `ghdl` do gerenciador de pacotes | `sh test.sh` (precisa também do `vcd-table`, de `containers/vhdl/`, no `PATH`) |
| macOS | GHDL da página de versões dele | os comandos `ghdl` de cima |
| Windows | WSL, com os requisitos do Linux | `sh test.sh` |

Os comandos foram conferidos dentro do container, e não de forma nativa em nenhum sistema.

## Conceitos

- **Código Gray.** Dois números seguidos diferem em um bit. Cada bit Gray é o XOR de um bit binário com
  o de cima, e cada bit binário é o XOR dos bits Gray do topo até ele, então um conversor desfaz o outro.
- **Gera e propaga.** O bit $i$ de $x + y$ gera um vai-um quando $g_i = x_i y_i = 1$ e passa adiante o
  vai-um que chega quando $p_i = x_i \oplus y_i = 1$, então $c_{i+1} = g_i + p_i c_i$.
- **Antecipação de vai-um.** Expandindo essa equação, cada vai-um de um bloco de 4 bits vira uma soma de
  produtos de $g$, $p$ e do vai-um de entrada, então todos ficam prontos depois do mesmo número de portas,
  em vez de se propagarem de bit em bit. O somador de oito bits junta dois desses blocos, e entre eles o
  vai-um se propaga; o `lookahead_adder` dá os sinais de grupo $G$ e $P$ que um segundo nível de
  antecipação usaria.

A explicação completa está em [circuitos combinacionais](../notes/combinational-circuits.pt-BR.md) e
[antecipação de vai-um](../notes/carry-lookahead.pt-BR.md). Circuitos com memória estão em
[circuitos sequenciais](../sequential-circuits/README.pt-BR.md), ao lado de um somador cujo vai-um se propaga. O
caminho de uma tabela verdade às equações está em [circuitos lógicos](../logic-circuits/README.pt-BR.md).

## Testes

- **Testbenches que se conferem.** Cada testbench tem um processo `check` que espera as entradas mudarem
  e confere as saídas 1 ns depois: o código Gray de cada entrada binária e a volta; `carry_out & sum` do
  somador de 8 bits contra a soma inteira de `x`, `y` e `carry_in`; e a soma do `lookahead_adder` módulo
  16, o seu `group_generate` (o bloco gera um carry sozinho) e o seu `group_propagate` (`x xor y` é só de
  uns). `test.sh` para uma simulação na primeira asserção que falha e mostra a mensagem dela, como
  `1111 + 1111 + 0 gave 1010`.
- **Tabelas das formas de onda.** `expected/` guarda, para cada testbench, os valores dos seus sinais a cada
  instante em que um deles muda, como o `vcd-table` os imprime; uma diferença aparece como um diff.

## Limitações

- `generate_propagate_8` e `lookahead_unit_8` trabalham com blocos de 4 bits; o 8 nos nomes é o do somador
  de 8 bits a que pertencem.
- `lookahead_adder` não tem carry de saída: ele dá `group_generate` e `group_propagate` para uma unidade de
  segundo nível, que a pasta não tem.
- Uma entrada que não muda, como o último par do `adder_8_bits_tb`, que repete o anterior, não é conferida
  de novo.

## Referências

- ASHENDEN, Peter J. The student's guide to VHDL. 2nd ed. Morgan Kaufmann, 2008.
- D'AMORE, Roberto. VHDL: descrição e síntese de circuitos digitais. LTC, 2005.
- PATTERSON, David A.; HENNESSY, John L. Organização e projeto de computadores. 3. ed. Campus, 2005.

Veja as [referências de organização de computadores](../../docs/references/computer-organization.md).
