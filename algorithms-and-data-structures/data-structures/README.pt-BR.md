[English](README.md) · **Português**

# Estruturas de dados

Programas em C sobre ponteiros e alocação dinâmica, pilhas, listas encadeadas, ordenação, busca, hashing e
árvores, a maior parte com um menu no terminal.

| | |
|---|---|
| Área | Algoritmos e estruturas de dados |
| Linguagem e ferramentas | C (GNU C11), GCC e Make |
| Roda em | `c-cpp` |

## Conteúdo

| Pasta | Arquivo | O que faz |
|---|---|---|
| [pointers-and-dynamic-allocation](pointers-and-dynamic-allocation/) | `T2_Exercicio1.c` | lê caracteres num vetor alocado e imprime posição, endereço e valor de cada um |
| | `T2_Exercicio2.c` | aloca um vetor de registros de alunos (nome, endereço, número) e imprime cada um com o seu endereço |
| | `T2_Exercicio3.c` | aumenta um vetor de inteiros com `realloc` até ser digitado 0 |
| | `T2_Exercicio4.c` | lê dois vetores de inteiros e monta a união deles num terceiro |
| [stack](stack/) | `Pilhas.c` | inverte cada palavra de uma frase com uma pilha de caracteres |
| | `stack.c` | uma pilha de produtos num vetor, com menu para empilhar, desempilhar e listar |
| [singly-linked-list](singly-linked-list/) | `Aula4.c` | uma lista ordenada de inteiros: insere valores, remove alguns e imprime |
| | `simpleList.c` | uma lista de produtos, com menu para inserir, remover e listar |
| [doubly-linked-list](doubly-linked-list/) | `doubleList.c` | uma lista duplamente encadeada de produtos, com menu para inserir, remover e listar |
| [circular-linked-list](circular-linked-list/) | `ListaCircular.c` | uma lista circular de inteiros: inserção, remoção e impressão de um conjunto fixo de valores |
| [sorting](sorting/) | `T6.c` | uma lista de produtos preenchida ao acaso, ordenada por inserção ou seleção pelo código ou pelo preço, e depois buscada por busca binária |
| [binary-search](binary-search/) | `T7_BuscaBinaria.c` | lê dez valores, mantém-nos ordenados por inserção e acha a posição de um valor por busca binária |
| [hashing](hashing/) | `Hash.c` | uma tabela hash de inteiros com oito posições e encadeamento, com menu para inserir, buscar e listar |
| [binary-search-tree](binary-search-tree/) | `arvBin.c` | uma árvore binária de busca: insere, remove, insere ao acaso e imprime em ordem, pré-ordem e pós-ordem |
| (esta pasta) | `ArvoreAVL-EDII-Trabalho.c` | uma árvore AVL: insere, remove e imprime cada nó com o seu fator de balanceamento |
| [domino-game](domino-game/) | `main.c`, `domino.c`, `lista.c` | [uma partida de dominó contra o computador](domino-game/README.pt-BR.md), com as peças em listas duplamente encadeadas |

## Como rodar

A pasta inteira é um trabalho só: `make` compila todos os programas em `build/`, com os avisos ligados, e
`make test` também roda cada programa uma vez com uma entrada pequena que percorre o menu até a saída, e
confere que ele termina. O dominó é compilado e não é executado.

Em container, na raiz do repositório:

```sh
./run algorithms-and-data-structures/data-structures test
```

Nativo, nesta pasta, com GCC (ou Clang) e Make instalados:

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | `gcc` e `make` do gerenciador de pacotes | `make test` |
| macOS | Xcode Command Line Tools (`xcode-select --install`) | `make test` |
| Windows | WSL, com os requisitos do Linux | `make test` |

Os comandos nativos foram conferidos no Linux, dentro do container, e não no macOS nem no Windows.

## Limitações

- Todos os programas compilam, mas nove deles com avisos do compilador, entre eles `sorting/T6.c` (9),
  `ArvoreAVL-EDII-Trabalho.c` (6) e `singly-linked-list/simpleList.c` (6).
- `sorting/T6.c` mostra quick sort e merge sort no menu, mas eles não estão implementados.
- Vários programas limpam a tela com `system("clear")` ou `system("cls")`, e os menus ficam em laço
  infinito quando a entrada acaba sem a opção de sair.
- `make test` confere que cada programa termina, não o que ele imprime.
