[English](README.md) · **Português**

# Assembly MIPS

Programas MIPS para o simulador MARS: um laço sobre dois vetores, um menu, um som MIDI e um jogo de campo
minado com campos de 5x5, 7x7 e 9x9. Eles mostram as convenções de registradores, as chamadas de sistema, o
endereçamento de vetores e matrizes na memória e rotinas chamadas com `jal`.

| | |
|---|---|
| Área | Organização de computadores |
| Linguagem e ferramentas | assembly MIPS32, MARS 4.5 |
| Roda em | `mips` |

## O que pede

- Traduzir para MIPS um laço em C que escreve `A[x] = B[x] + x` para dez elementos.
- Escrever um campo minado em MIPS: o jogador escolhe o tamanho do campo, o programa coloca as bombas com
  uma rotina pseudoaleatória, conta as bombas em volta de cada casa e lê linhas e colunas até o jogador
  abrir uma bomba ou todas as casas seguras.

## Conteúdo

| Arquivo | O que contém |
|---|---|
| [assembly-exercises/for_loop.s](assembly-exercises/for_loop.s) | o laço `A[x] = B[x] + x` sobre dois vetores de dez palavras |
| [assembly-exercises/menu.s](assembly-exercises/menu.s) | um primeiro menu do campo minado, que mostra os tamanhos do campo |
| [assembly-exercises/midi.s](assembly-exercises/midi.s) | toca um som MIDI com a syscall 31 |
| [assembly-exercises/README.md](assembly-exercises/README.md) | anotações em português sobre os formatos de instrução e as convenções de registradores |
| [minesweeper/main.s](minesweeper/main.s) | o jogo de campo minado |
| [c-versions/](c-versions/README.pt-BR.md) | versões em C do exercício de vetor e do jogo, um trabalho à parte |
| [tests/](tests/) | as entradas gravadas, as saídas esperadas e o script que as compara |

Cada rotina tem um cabeçalho com os registradores que lê, deixa e altera.

## Como rodar

### Em contêiner

Da raiz do repositório (veja o [guia de execução](../../docs/running.pt-BR.md) para a primeira configuração):

```sh
./run computer-organization/mips test     # roda cada programa no MARS e compara a saída
./run computer-organization/mips shell    # abre um shell na imagem mips
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. No shell, `mars minesweeper/main.s`
joga o jogo: digite a, b ou c para o tamanho, uma semente para as bombas e depois uma linha e uma coluna por
jogada.

### Nativamente

O MARS é um programa Java: instale o Java 8 ou mais novo e baixe o `Mars4_5.jar`; depois, nesta pasta:

| Sistema | Requisitos | Rodar |
|---|---|---|
| Linux | um Java do gerenciador de pacotes | `java -jar Mars4_5.jar nc minesweeper/main.s` |
| macOS | um Java | `java -jar Mars4_5.jar nc minesweeper/main.s` |
| Windows | um Java | `java -jar Mars4_5.jar nc minesweeper/main.s` |

Sem o `nc`, o MARS abre a janela dele, onde o programa pode ser montado e rodado passo a passo. Os comandos
foram conferidos dentro do contêiner, e não de forma nativa em nenhum sistema.

### Exemplo

```text
$ mars minesweeper/main.s < tests/input/minesweeper-outside-the-field.in
Enter the size you want the matrix to have
a) 5x5
b) 7x7
c) 9x9
-> 5

Entre com a semente da funcao Rand:
...
Enter the column (1 to n):
->
Invalid option!
```

## Testes

O `tests/run-tests.sh` roda cada programa no MARS, sem a janela, e compara o que ele imprime com
`tests/expected/`:

- `for-loop`: as dez palavras do vetor A depois do laço, despejadas pelo MARS;
- `midi` e `menu`: o que eles imprimem;
- `minesweeper-*`: uma partida gravada por arquivo de `tests/input/`, com o tamanho, a semente e as jogadas:
  cada tamanho, uma opção que não é a, b nem c, e uma jogada fora do campo.

`sh tests/run-tests.sh --record` grava de novo os arquivos esperados depois de uma mudança intencional.

## Limitações

- `for_loop.s` e `midi.s` terminam depois da última instrução, sem a chamada de sistema de saída.
- `menu.s` lê a opção com a syscall 8 e tamanho 1, que não lê nenhum caractere, então a escolha que ele
  imprime sai vazia; ele não segue para um jogo.
- No campo minado, uma opção diferente de a, b e c joga o campo 5x5.
- `check_move` lê a casa antes de conferir os limites, e cada jogada inválida deixa uma palavra na pilha.
- Nas partidas 5x5 com semente 7, a casa da linha 1, coluna 1 mostra 9 e o jogo continua; a jogada seguinte
  termina a partida. A causa não foi encontrada.
- A pergunta pela semente está em português: ela é da rotina que veio com a tarefa.

## Créditos

- `minesweeper/main.s`: The starter code came with the assignment.
