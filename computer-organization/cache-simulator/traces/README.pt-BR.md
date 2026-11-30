[English](README.md) · **Português**

# Traços de acesso à memória

Os traços que o [simulador de cache](../README.pt-BR.md) reproduz, o formato comum a eles e dois
programas RISC-V cujas execuções no RARS foram gravadas como traços. Qualquer programa deste
repositório que rode na imagem `riscv` pode ser gravado do mesmo jeito e reproduzido na cache.

| | |
|---|---|
| Área | [Organização de computadores](../../README.pt-BR.md) |
| Linguagem e ferramentas | assembly RV32I, RARS 1.6 e `rars-trace` |
| Roda em | `riscv` |

## O que pede

Um traço é a lista dos acessos à memória de uma execução de um programa, em ordem. É o que uma cache
enxerga: o programa, os dados e a saída dele não importam, só quais endereços são lidos, escritos ou
buscados. Este trabalho fixa um formato de texto simples para os traços e guarda os programas que
produzem os traços de exemplo do simulador, para que os traços possam ser gravados de novo e conferidos.

### O formato

Um acesso por linha:

```text
<tipo> <endereço> [<tamanho>]   # comentário
```

| Campo | O que contém |
|---|---|
| tipo | `I` para uma busca de instrução, `R` para uma leitura de dado, `W` para uma escrita de dado; em maiúscula ou minúscula |
| endereço | o endereço do byte, em hexadecimal com `0x` ou em decimal |
| tamanho | o número de bytes acessados; opcional, 4 quando omitido |

Tudo depois de `#` é comentário, e linhas em branco são ignoradas. Um traço gravado pelo `rars-trace`
escreve todos os campos, com oito dígitos hexadecimais:

```text
I 0x00400000 4
R 0x10010000 4
W 0x10010400 4
R 0x10010400 1
```

O `rars-trace` faz parte da imagem `riscv` (veja [containers/README.pt-BR.md](../../../containers/README.pt-BR.md)).
Ele roda um programa no RARS e escreve uma linha por acesso: as buscas de instrução do segmento de
texto, as leituras e escritas de dados e os bytes que as chamadas de sistema leem, como os caracteres
de uma string impressa.

## Conteúdo

| Arquivo | O que contém |
|---|---|
| [programs/matrix_rows.s](programs/matrix_rows.s) | preenche uma matriz 16 x 16 de palavras com $i + j$ e soma tudo, as duas coisas linha a linha |
| [programs/matrix_columns.s](programs/matrix_columns.s) | o mesmo trabalho, coluna a coluna: cada acesso fica 64 bytes depois do anterior |
| `matrix-rows.trace`, `matrix-columns.trace` | os acessos de uma execução de cada programa, gravados pelo `rars-trace` |
| `snack-drawer.trace`, `ping-pong.trace` | traços pequenos escritos à mão, com um comentário em cada acesso |
| [record.sh](record.sh) | grava de novo os traços de `programs/`, ou os confere com `--check` |
| `expected/` | o que cada programa imprime |

A matriz guarda as panquecas servidas no restaurante Sleepy Walrus, uma linha por mesa; os dois
programas imprimem `pancakes = 3840`.

## Como rodar

### Em container

Na raiz do repositório (veja o [guia de execução](../../../docs/running.pt-BR.md) para a primeira configuração):

```sh
./run computer-organization/cache-simulator/traces test    # grava cada traço em build/ e compara
./run computer-organization/cache-simulator/traces shell   # um shell com rars e rars-trace
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos. No shell, `sh record.sh` escreve os
traços de novo, e `rars-trace meu.trace meu_programa.s` grava qualquer outro programa.

### Nativo

O `rars-trace` é uma pequena classe Java compilada com o jar do RARS quando a imagem é construída; fora
do container, o RARS roda um programa mas não escreve um traço. Com Java e o `rars1_6.jar`:

| Sistema | Requisitos | Rodar um programa |
|---|---|---|
| Linux | um runtime Java do gerenciador de pacotes | `java -jar rars1_6.jar nc programs/matrix_rows.s` |
| macOS | um runtime Java | `java -jar rars1_6.jar nc programs/matrix_rows.s` |
| Windows | um runtime Java | `java -jar rars1_6.jar nc programs/matrix_rows.s` |

Os comandos foram conferidos dentro do container, e não nativamente em nenhum sistema.

### Exemplo

```text
$ sh record.sh --check
ok      matrix-columns: 3262 accesses, prints pancakes = 3840
ok      matrix-rows: 3200 accesses, prints pancakes = 3840
```

## Conceitos

- **Ordem por linhas.** O RARS, como o C, guarda uma matriz linha após linha, então o elemento $(i, j)$
  de uma matriz $n \times n$ de palavras fica em $\text{base} + 4(i \cdot n + j)$. Percorrer por linhas
  toca palavras consecutivas; percorrer por colunas salta $4n$ bytes a cada vez.
- **Localidade num traço.** As buscas de um laço repetem os mesmos poucos endereços (localidade
  temporal), e o percurso por linhas lê as quatro palavras de cada bloco de 16 bytes uma após a outra
  (localidade espacial).

A explicação completa está em [memória cache](../../notes/cache-memory.pt-BR.md).

## Testes

O `record.sh --check` roda cada programa no RARS, compara o que ele imprime com `expected/` e compara o
traço que grava com o desta pasta, byte a byte. Um programa que muda, ou um RARS que grava diferente,
faz a conferência falhar.

```sh
./run computer-organization/cache-simulator/traces test
```

## Limitações

- O RARS informa os bytes que uma chamada de sistema lê um acesso por vez, então imprimir uma string de
  11 caracteres acrescenta 12 leituras de um byte (os caracteres e o zero final) ao traço.
- O traço não tem tempo: diz em que ordem os acessos acontecem, não quando.
- O `rars-trace` grava uma execução com uma entrada; outra entrada dá outro traço.

## Referências

- PATTERSON, David A.; HENNESSY, John L. Organização e projeto de computadores. 3. ed. Rio de Janeiro:
  Campus, 2005. Veja as [referências de organização de computadores](../../../docs/references/computer-organization.md).
