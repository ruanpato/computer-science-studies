[English](README.md) · **Português**

# Programas do simulador de pipeline

O código de máquina que o [simulador de pipeline](../README.pt-BR.md) roda, em texto, e como cada programa rodou no
RARS: as contagens, os registradores e a memória no fim, e a saída. Um script monta os programas, grava as execuções e
confere se os dois ainda são os que estão nesta pasta.

| | |
|---|---|
| Área | [Organização de computadores](../../README.pt-BR.md) |
| Linguagem e ferramentas | assembly RV32IM, RARS 1.6 e `rars-trace`, Python 3, e o [compilador de Tatu](../../../compilers/back-end/README.pt-BR.md), em Go |
| Roda em | `riscv` |

## O que pede

Um modelo de pipeline precisa de programas cujo resultado se conhece sem ele. Esta pasta dá a cada programa do simulador
dois arquivos que vêm do RARS e não do simulador:

- uma imagem, com as instruções e os dados como o RARS os monta;
- um registro da execução, para comparar com o que o modelo deixa no fim.

### A imagem

```text
# load-branch: a load, and a branch on its value, taken
# Sources: computer-organization/pipeline-simulator/programs/short/load-branch.s
T 0x00400000 00a00893 100102b7 0002a303 00030663 00100393 00200e13 00300e93 00000073
```

| Parte | O que guarda |
|---|---|
| `T endereço palavras...` | instruções: o endereço da primeira palavra e até oito palavras, em hexadecimal |
| `D endereço palavras...` | dados, do mesmo jeito; o dado que nenhuma linha dá é zero |
| `#` | um comentário, até o fim da linha |

As instruções começam em `0x00400000` e não têm buracos, e o segmento de dados do RARS começa em `0x10010000`. O programa
começa na primeira instrução, com o `sp` e o `gp` do RARS, e zero nos outros registradores.

### O registro

`recorded/<nome>.txt` tem o código de saída, o número de instruções, de leituras e de escritas, um resumo (digest) dos
endereços das instruções na ordem em que rodaram e outro dos acessos a dados, os registradores no fim, as palavras da
memória que não são zero (linhas `D`), e a saída. Os resumos dizem se duas execuções fizeram o mesmo sem guardar os
acessos de cada uma.

## Conteúdo

| Arquivo | O que guarda |
|---|---|
| `short/*.s` | onze programas pequenos, escritos para o simulador; o comentário no começo de cada um calcula os ciclos dele |
| `images/*.img` | o código de máquina dos 29 programas do simulador |
| `recorded/*.txt` | como cada um rodou no RARS |
| [build_images.py](build_images.py) | escreve `images/` e `recorded/`, ou confere os dois, ou monta um programa seu |
| `build/` | o que o script faz quando confere ou monta; o Git ignora |

Os outros programas ficam nos trabalhos deles, e a lista está em [pipesim/catalog.py](../pipesim/catalog.py): os
[exercícios de RISC-V](../../riscv/README.pt-BR.md), os [triângulos de Stirling](../../stirling-triangles/README.pt-BR.md),
os percursos da matriz dos [traços](../../cache-simulator/traces/README.pt-BR.md), e seis programas em Tatu, que o `tatuc`
compila antes.

## Como rodar

### Em container

Na raiz do repositório (o [guia de execução](../../../docs/running.pt-BR.md) explica a preparação da primeira vez):

```sh
./run computer-organization/pipeline-simulator/programs test    # faz cada arquivo em build/ e compara
./run computer-organization/pipeline-simulator/programs run     # escreve images/ e recorded/ de novo
./run computer-organization/pipeline-simulator/programs run my_program.s   # monta um arquivo desta pasta
./run computer-organization/pipeline-simulator/programs shell   # um terminal com rars e rars-trace
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. O terceiro comando escreve `build/my_program.img` e
imprime o comando que o roda no simulador. Um programa em vários arquivos recebe todos, e o primeiro dá o nome.

### Nativo

O script precisa de `rars` e de `rars-trace`, que a imagem `riscv` tem, e de Go para compilar o `tatuc`. Fora do container,
o RARS sozinho monta um programa em duas listas de palavras, que viram uma imagem quando postas em linhas `T` e `D`. Com
Java e `rars1_6.jar`, nesta pasta:

| Sistema | Requisitos | Montar um programa |
|---|---|---|
| Linux | um Java do gerenciador de pacotes | `java -jar rars1_6.jar a dump .text HexText text.txt dump .data HexText data.txt short/load-use.s` |
| macOS | um Java | o mesmo |
| Windows | um Java | o mesmo |

Os comandos foram conferidos dentro do container, e não nativamente em nenhum sistema.

### Exemplo

```text
$ python3 build_images.py short/load-use.s
Wrote build/load-use.img: 5 instructions from 0x00400000.
Run it with:
  ./run computer-organization/pipeline-simulator run run programs/build/load-use.img
```

## Conceitos

- **Código de máquina.** Uma pseudoinstrução como `li` ou `bnez` vira uma ou duas instruções, e um rótulo vira uma
  distância a partir da instrução que o cita. O que o simulador conta são essas instruções.
- **Um registro independente.** O simulador e o interpretador simples do mesmo trabalho dividem o decodificador, então um
  erro nele estaria nos dois. O RARS não divide nada com eles.

A explicação completa do que os programas mostram está em
[o pipeline de cinco estágios](../../notes/pipelining.pt-BR.md).

## Testes

`build_images.py --check` compila o `tatuc`, monta os 29 programas, roda cada um no RARS e compara os dois arquivos com os
desta pasta, byte a byte. Ele também compara cada instrução da listagem do RARS, o nome e os operandos, com o que o
decodificador do simulador entende da mesma palavra. Quando um programa de outro trabalho muda, a conferência diz qual é
e deixa os arquivos novos em `build/`; o comando `run` os escreve no lugar.

```sh
./run computer-organization/pipeline-simulator/programs test
```

## Limitações

- As imagens têm os segmentos de texto e de dados. As bibliotecas e extensões do RARS, o ponto flutuante e o código que
  muda a si mesmo não cabem nelas.
- Uma execução é gravada com uma entrada, a da lista.
- A memória no fim cobre o segmento de dados e os 8 KiB do topo da pilha.
- Os resumos têm 64 bits. Eles dizem que duas execuções diferem, e não onde.

## Referências

- RARS: RISC-V Assembler and Runtime Simulator, versão 1.6. Veja as
  [referências de organização de computadores](../../../docs/references/computer-organization.md).
