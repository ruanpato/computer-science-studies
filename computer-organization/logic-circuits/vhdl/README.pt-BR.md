[English](README.md) · **Português**

# Circuitos lógicos em VHDL

Os dois decodificadores de [circuitos lógicos](../README.pt-BR.md), de ASCII para braille e de quatro bits para um display
de sete segmentos, escritos em VHDL com as mesmas expressões simplificadas e conferidos contra os mesmos arquivos de
vetores de teste que os circuitos de portas.

| | |
|---|---|
| Área | [Organização de computadores](../../README.pt-BR.md) |
| Linguagem e ferramentas | VHDL-2008, GHDL |
| Roda em | `vhdl` |

## O que pede

Se uma descrição em VHDL e um desenho de portas são o mesmo circuito: um arquivo de vetores de teste tem que passar nos
dois.

| Entidade | Portas | O que faz |
|---|---|---|
| `braille_converter` | entrada `b(5:1)`; saída `dot(1:6)` | os cinco bits baixos de uma letra ou de um espaço em ASCII para os pontos de uma cela braille |
| `seven_segment_decoder` | entrada `d(3:0)`; saída `segment(0:6)` | um dígito para os segmentos de `a` a `g` |
| `braille_converter_tb`, `seven_segment_decoder_tb` | nenhuma; o generic `vectors` é o caminho de um arquivo | testbenches que dão cada linha do arquivo ao circuito e conferem as saídas dele |

O pacote `vector_files` lê o formato dos arquivos de vetores.

## Como rodar

Em container, da raiz do repositório:

```sh
./run computer-organization/logic-circuits/vhdl test
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos. Um circuito à mão, no shell que
`./run computer-organization/logic-circuits/vhdl shell` abre:

```sh
ghdl -a --std=08 vector_files.vhd braille_converter.vhd braille_converter_tb.vhd
ghdl --elab-run --std=08 braille_converter_tb -gvectors=../vectors/braille.txt
```

Nativo, com o GHDL instalado:

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | `ghdl` do gerenciador de pacotes | `sh test.sh` |
| macOS | GHDL da página de versões dele | `sh test.sh` |
| Windows | WSL, com os requisitos do Linux | `sh test.sh` |

Os comandos foram conferidos dentro do container, e não de forma nativa em nenhum sistema.

### Exemplo

O segundo comando acima imprime:

```text
braille_converter_tb.vhd:41:9:@32ns:(report note): 32 rows checked
```

## Conceitos

- **Uma equação por saída.** Uma atribuição concorrente como `segment(4) <= p02 or p26;` é uma porta OR com os seus fios:
  ela é calculada de novo toda vez que um deles muda.
- **Produtos compartilhados são sinais.** `p02` é $\overline{d_2} \cdot \overline{d_0}$, que três segmentos usam. No desenho
  ele é uma porta AND com três fios saindo, e aqui é um sinal com três leitores.
- **Comparar com um "tanto faz".** O operador `?=` compara com `-` como um valor que casa com 0 e com 1, e os testbenches
  leem o `x` dos arquivos de vetores como `-`.

A explicação completa está em [circuitos combinacionais](../../notes/combinational-circuits.pt-BR.md).

## Testes

O `test.sh` analisa os arquivos com todo aviso como erro, sintetiza os dois projetos e roda os testbenches nos arquivos de
[`vectors/`](../vectors/): 32 linhas para o braille e 16 para o display. Cada testbench também tem que falhar com uma cópia
do seu arquivo que tem um bit trocado, o que mostra que ele compara alguma coisa. Uma falha imprime as entradas, o que o
circuito deu e o que o arquivo pede, como `0001 gave 0110000, not 0110001`.

## Limitações

- As expressões foram copiadas à mão das da pasta de cima. Os testes as conferem nas linhas que as tabelas pedem, e não que
  elas têm os mesmos produtos.
- As portas não têm atraso, e os projetos não foram postos num dispositivo.

## Referências

- ASHENDEN, Peter J. The student's guide to VHDL. 2nd ed. Morgan Kaufmann, 2008.
- D'AMORE, Roberto. VHDL: descrição e síntese de circuitos digitais. LTC, 2005.

Veja as [referências de organização de computadores](../../../docs/references/computer-organization.md).
