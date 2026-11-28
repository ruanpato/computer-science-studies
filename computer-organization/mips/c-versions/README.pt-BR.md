[English](README.md) · **Português**

# Versões em C dos programas MIPS

Dois programas em C escritos junto do assembly MIPS de [computer-organization/mips](../README.pt-BR.md): o
maior valor e o índice do menor de um vetor, e o jogo de campo minado.

| | |
|---|---|
| Área | [Organização de computadores](../../README.pt-BR.md) |
| Linguagem e ferramentas | C, gcc, clang-format, Valgrind |
| Roda em | `c-cpp` |

## Conteúdo

| Arquivo | O que contém |
|---|---|
| [largest_and_smallest.c](largest_and_smallest.c) | lê um tamanho e os elementos de um vetor e imprime o maior valor e o índice do menor, guardando os dois em três casas extras no fim do vetor |
| [minesweeper.c](minesweeper.c) | o campo minado num campo 5x5, 7x7 ou 9x9: coloca bombas com `rand`, conta as bombas em volta de cada casa e lê uma linha e uma coluna por jogada até uma bomba |
| [tests/](tests/) | as entradas gravadas, as saídas esperadas, o `fixed_time.c` e o script que as compara |

## Como rodar

### Em contêiner

Da raiz do repositório (veja o [guia de execução](../../../docs/running.pt-BR.md) para a primeira configuração):

```sh
./run computer-organization/mips/c-versions test     # compila, confere o formato e compara as saídas
./run computer-organization/mips/c-versions shell    # abre um shell na imagem c-cpp
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos.

### Nativamente

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | `gcc` do gerenciador de pacotes | `gcc -Wall -Wextra -Wpedantic -o minesweeper minesweeper.c && ./minesweeper` |
| macOS | as ferramentas de linha de comando do Xcode (`xcode-select --install`) | `cc -Wall -Wextra -Wpedantic -o minesweeper minesweeper.c && ./minesweeper` |
| Windows | WSL, com os requisitos do Linux | o comando do Linux |

Os comandos foram conferidos dentro do contêiner, e não de forma nativa em nenhum sistema.

### Exemplo

```text
$ build/largest-and-smallest < tests/input/largest-and-smallest.in

Enter the size of the vector:
Enter the element of index 0:
...
Largest value: 12
Index of the smallest value: 1
```

## Conceitos

- **Uma matriz num vetor.** O campo é um vetor de $n^2$ inteiros guardado linha por linha, então a casa
  $(i, j)$ é o elemento $i \cdot n + j$, a mesma conta de endereço da versão MIPS, sem o fator 4, que o C
  aplica sozinho.
- **Vizinhos nas bordas.** A casa à esquerda do elemento $k$ só existe quando $k \bmod n \neq 0$, a da
  direita só quando $(k + 1) \bmod n \neq 0$, e a linha de cima só quando $k - n \geq 0$; sem essas
  conferências a contagem dá a volta para o outro lado do campo ou lê antes do vetor.
- **Testar um programa que sorteia.** O `rand` recebe a semente de `time`, então o teste carrega o
  `fixed_time.so`, que faz o `time` devolver 0, e sai sempre o mesmo campo.

O lado em assembly está explicado em [assembly MIPS e a convenção de chamada](../../notes/mips-calling-convention.pt-BR.md).

## Testes

O `tests/run-tests.sh` compila os dois programas com `gcc -Wall -Wextra -Wpedantic`, confere o formato com o
`clang-format` e compara com `tests/expected/`:

- `largest-and-smallest`: seis valores gravados;
- `minesweeper-all-cells`: uma partida 5x5 que abre as casas em ordem até uma bomba, com o relógio fixado
  em 0 pelo `tests/fixed_time.c`, carregado com `LD_PRELOAD`, para que o `rand` sorteie sempre o mesmo campo;
- `minesweeper-valgrind`: a mesma partida no Valgrind, que não pode achar nenhuma leitura inválida.

## Limitações

- O `place_bombs` põe cada bomba em `rand() % (n * n) + 1`, então uma bomba nunca cai na primeira casa e pode
  cair na casa `n * n`, que fica fora do campo; duas bombas podem cair na mesma casa.
- O jogo só termina numa bomba: não tem vitória e, depois do fim da entrada, continua lendo para sempre.
- Uma linha ou coluna fora do campo não é conferida.
- No macOS, o `LD_PRELOAD` não vale, então o teste do jogo sorteia outro campo e falha.
