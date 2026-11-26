[English](README.md) · **Português**

# Sistemas digitais

Circuitos combinacionais em VHDL: conversores entre binário e código Gray, e somadores que calculam os
carries antecipadamente (carry lookahead) em vez de propagá-los de bit em bit.

| | |
|---|---|
| Área | Organização de computadores |
| Linguagem e ferramentas | VHDL (VHDL-93, `bit` e `std_logic`), GHDL |
| Roda em | `vhdl` |

## Conteúdo

### gray-code-converters

| Entidade | Portas | O que faz |
|---|---|---|
| `BinToGray` | entrada `BIN(3:0)`; saída `GRAY(3:0)` | converte um número binário de 4 bits para código Gray: cada bit Gray é o XOR de dois bits binários vizinhos |
| `GrayToBin` | entrada `GRAY(3:0)`; saída `BIN(3:0)` | converte de volta: cada bit binário é o XOR dos bits Gray do mais alto até ele |
| `TBBinToGray`, `TBGrayToBin` | nenhuma | testbenches que percorrem as 16 entradas, uma a cada 10 ns |

`TBGrayToBim.vhd` é um arquivo vazio.

### eight-bit-adder

| Entidade | Portas | O que faz |
|---|---|---|
| `GAP8` | entrada `x(3:0)`, `y(3:0)`; saída `T(3:0)`, `U(3:0)` | os sinais de geração (`x and y`) e de propagação (`x xor y`) de cada bit |
| `UCL8` | entrada `x(3:0)`, `y(3:0)`, `Ci`; saída `z(3:1)`, `Ct` | a unidade de carry lookahead: cada carry de um bloco de 4 bits calculado direto da geração, da propagação e do carry de entrada |
| `SUM4Bits` | entrada `x(3:0)`, `y(3:0)`, `Ci`; saída `R(3:0)`, `Ct` | um somador de 4 bits construído sobre `UCL8` |
| `SUM8Bits` | entrada `x(7:0)`, `y(7:0)`, `Ci`; saída `R(7:0)`, `Ct` | um somador de 8 bits: dois blocos de 4 bits, com o carry do primeiro entrando no segundo |
| `TSUM8Bits` | nenhuma | um testbench com dez pares de operandos, um a cada 11 ns, e carry de entrada a partir de 77 ns |

### four-bit-adder

| Entidade | Portas | O que faz |
|---|---|---|
| `Cgp` | entrada `X(3:0)`, `Y(3:0)`; saída `M(3:0)`, `N(3:0)` | os sinais de geração (`M`) e de propagação (`N`) de cada bit |
| `UL` | entrada `X(3:0)`, `Y(3:0)`, `C`; saída `S(3:0)`, `Gen`, `Prop` | um somador de 4 bits com carry lookahead que também dá a geração e a propagação do bloco inteiro, para encadear blocos |
| `TSoma` | nenhuma | um testbench com doze pares de operandos |

O somador de 4 bits não elabora como foi escrito (veja Limitações).

## Como rodar

A pasta é um trabalho só: `test.sh` analisa e elabora cada projeto, roda os testbenches e compara cada forma
de onda com uma tabela em `expected/`. A tabela lista, a cada instante em que um sinal muda, os valores dos
sinais do testbench, e foi conferida contra as somas e o código Gray calculados à parte.

Em container, na raiz do repositório:

```sh
./run computer-organization/digital-systems test
```

As formas de onda são gravadas em `build/` como arquivos VCD e GHW, que o GTKWave abre. Uma à mão, nesta
pasta:

```sh
ghdl -a eight-bit-adder/*.vhd
ghdl --elab-run TSUM8Bits --stop-time=120ns --vcd=adder.vcd
vcd-table adder.vcd        # na imagem vhdl; ou: gtkwave adder.vcd
```

Nativo, com o GHDL instalado:

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | `ghdl` do gerenciador de pacotes | `sh test.sh` (precisa também do `vcd-table`, de `containers/vhdl/`, no `PATH`) |
| macOS | GHDL da página de versões dele | os comandos `ghdl` de cima |
| Windows | WSL, com os requisitos do Linux | `sh test.sh` |

Os comandos foram conferidos dentro do container, e não de forma nativa em nenhum sistema.

## Limitações

- `four-bit-adder` não elabora: `UL` declara o componente `Cgp` com saídas `G` e `P`, mas a entidade as
  chama de `M` e `N`; e o testbench `TSoma` declara `UL` com portas `Z`, `Cre` e `BT` que a entidade não
  tem. `test.sh` confere que os dois continuam falhando.
- `TBGrayToBim.vhd` está vazio.
- Os testbenches aplicam entradas e não conferem saídas; a comparação com `expected/` é feita pelo `test.sh`.
