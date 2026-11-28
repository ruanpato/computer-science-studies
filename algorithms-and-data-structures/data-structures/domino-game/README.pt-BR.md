[English](README.md) · **Português**

# Dominó com listas encadeadas

Uma partida de dominó contra o computador, no terminal. Cada grupo de peças (cada mão, a linha na mesa e o
monte de compra) é uma lista duplamente encadeada, então o jogo é um exercício de inserir, remover e
percorrer nós de lista.

| | |
|---|---|
| Área | [Estruturas de dados](../README.pt-BR.md) |
| Linguagem e ferramentas | C11, Make |
| Roda em | `c-cpp` |

## O que pede

Um jogo de dominó para dois jogadores em que as peças ficam em listas encadeadas.

- O jogo tem as 28 peças, do duplo branco ao duplo seis; cada jogador começa com sete peças.
- Uma peça só entra na mesa numa ponta cujo número ela tenha.
- Quem não pode jogar compra do monte, ou passa a vez quando o monte acaba.
- A partida acaba quando um jogador fica sem peças ou quando ninguém pode jogar; aí ganha a mão menor.

## Como rodar

### Em container

Na raiz do repositório:

```sh
./run algorithms-and-data-structures/data-structures build    # compila todos os programas da área
./run algorithms-and-data-structures/data-structures shell    # um terminal na imagem, na pasta da área
build/domino-game/domino                                       # dentro desse terminal: jogar
```

### Nativo

Em `algorithms-and-data-structures/data-structures`, com GCC (ou Clang) e Make:

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | `gcc` e `make` do gerenciador de pacotes | `make build/domino-game/domino && build/domino-game/domino` |
| macOS | Xcode Command Line Tools | `make build/domino-game/domino && build/domino-game/domino` |
| Windows | WSL, com os requisitos do Linux | `make build/domino-game/domino && build/domino-game/domino` |

Os comandos nativos foram conferidos no Linux, dentro do container, e não no macOS nem no Windows.

### Como jogar

A cada rodada a tela mostra a mesa, as suas peças e quantas peças o computador tem. Digite os dois números
de uma peça para jogá-la, `-1 -1` para comprar do monte e `-2 -2` para passar a vez.

## Conceitos

- **Lista duplamente encadeada.** Cada peça é um nó com ponteiros para o anterior e o próximo
  (`piece_list.h`). A mesa cresce pelas duas pontas, o que uma lista duplamente encadeada faz em tempo
  constante.
- **Mover nós entre listas.** Comprar e jogar tiram um nó de uma lista e o ligam em outra.
- **A jogada do computador** (`domino.c`): ele ordena os números pela frequência com que aparecem nas peças
  que ele não vê (a sua mão e o monte), joga a primeira peça dele que encaixa na mesa nessa ordem e compra
  quando nenhuma encaixa.

A explicação completa está em [Estruturas lineares](../../notes/linear-structures.pt-BR.md), que trata das
listas duplamente encadeadas em que ficam as peças.

## Testes

Duas partidas gravadas rodam com os testes da área, com o relógio fixo para que as peças sejam
distribuídas sempre do mesmo jeito (veja o [README da área](../README.pt-BR.md#testes)): em
`draw-everything` você compra até o monte acabar e perde, e em `play-then-pass` você joga uma peça e depois
passa a vez enquanto o computador joga. As duas também rodam no Valgrind.

```sh
./run algorithms-and-data-structures/data-structures test
```

## Limitações

- A partida acaba assim que o monte fica vazio depois de uma jogada do computador, mesmo que algum jogador
  ainda pudesse jogar; aí ganha a mão menor.
- Quando o computador joga a última peça e o monte ainda tem peças, o jogo continua até o monte acabar.
- A tela é limpa com uma sequência ANSI, que um terminal sem suporte a ANSI imprime como texto.
- Entradas inválidas, como uma letra onde se espera um número, não são tratadas.
- Os testes são duas partidas inteiras; nenhum teste confere uma regra sozinha.

## Créditos

- Henrique Muniz
- Ruan Pato

## Referências

- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. Elsevier, 2012. Veja as [referências de algoritmos e estruturas de dados](../../../docs/references/algorithms-and-data-structures.md).
- ZIVIANI, N. Projeto de algoritmos com implementações em Pascal e C. 2. ed. Thomson, 2004. Veja as [referências de algoritmos e estruturas de dados](../../../docs/references/algorithms-and-data-structures.md).
