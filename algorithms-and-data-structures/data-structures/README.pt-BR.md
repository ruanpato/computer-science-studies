[English](README.md) · **Português**

# Estruturas de dados

Programas em C sobre ponteiros e alocação dinâmica, pilhas, filas, listas encadeadas, ordenação, busca,
hashing, heaps e árvores, a maior parte com um menu ou comandos no terminal.

| | |
|---|---|
| Área | Algoritmos e estruturas de dados |
| Linguagem e ferramentas | C11, e Python para os gráficos; GCC, Make, clang-format e Valgrind |
| Roda em | `c-cpp` |

## Conteúdo

O README de cada pasta explica a estrutura dela com um diagrama, dá a complexidade de cada operação, mostra
cada programa rodando com uma entrada gravada e diz o que os testes dela cobrem.

| Pasta | Arquivo | O que faz |
|---|---|---|
| [pointers-and-dynamic-allocation](pointers-and-dynamic-allocation/) | `character_addresses.c` | lê caracteres num vetor alocado e imprime posição, endereço e valor de cada um |
| | `student_records.c` | aloca um vetor de registros de alunos (nome, endereço, número) e imprime cada um com o seu endereço |
| | `growing_array.c` | aumenta um vetor de inteiros com `realloc` até ser digitado 0 |
| | `join_arrays.c` | lê dois vetores de inteiros e junta os dois num terceiro |
| [stack](stack/) | `reverse_words.c` | inverte cada palavra de uma frase com uma pilha de caracteres |
| | `product_stack.c` | uma pilha de produtos num vetor, com menu para empilhar, desempilhar e listar |
| [singly-linked-list](singly-linked-list/) | `sorted_integers.c` | uma lista ordenada de inteiros: insere valores, remove alguns e imprime |
| | `product_list.c` | uma lista de produtos, com menu para inserir, remover e listar |
| [doubly-linked-list](doubly-linked-list/) | `doubly_linked_list.c` | uma lista duplamente encadeada de produtos, com menu para inserir, remover e listar |
| [circular-linked-list](circular-linked-list/) | `circular_list.c` | uma lista circular de inteiros: inserção, remoção e impressão de um conjunto fixo de valores |
| [queue-and-deque](queue-and-deque/) | `queues.c` | uma fila e um deque de nomes em vetores circulares, desenhados depois de cada comando; as estruturas estão em `circular_array.c`, `queue.c` e `deque.c` |
| [heap](heap/) | `priority_queue.c` | uma lista de tarefas sobre um heap binário de mínimo, desenhado como árvore depois de cada comando; o heap e o heapsort estão em `heap.c` |
| | `heap_costs.c` | conta as comparações de cada operação do heap |
| [sorting](sorting/) | `product_sorting.c` | uma lista duplamente encadeada de produtos, digitados ou gerados ao acaso, ordenada por inserção ou seleção pelo código ou pelo preço, e depois buscada por busca binária |
| [sorting-bench](sorting-bench/) | `sorting_bench.c` | [conta as comparações e mede os tempos](sorting-bench/README.pt-BR.md) de nove ordenações em entradas crescentes de quatro tipos, e o `charts.py` os desenha; a inserção, a seleção, o merge sort e o quick sort estão em `sorts.c` |
| [binary-search](binary-search/) | `binary_search.c` | lê dez valores, mantém-nos ordenados por inserção e acha a posição de um valor por busca binária |
| [hashing](hashing/) | `hash_table.c` | uma tabela hash de inteiros com oito posições e encadeamento, com menu para inserir, buscar e listar |
| [binary-search-tree](binary-search-tree/) | `binary_search_tree.c` | uma árvore binária de busca: insere, remove, insere ao acaso e imprime em ordem, pré-ordem e pós-ordem |
| [avl-tree](avl-tree/) | `avl_tree.c` | uma árvore AVL: insere, remove e imprime cada nó com o seu fator de balanceamento |
| [red-black-tree](red-black-tree/) | `red_black_set.c` | um conjunto de números inteiros numa árvore rubro-negra, desenhada depois de cada comando; a árvore está em `red_black_tree.c` |
| | `tree_comparison.c` | compara as alturas e as rotações da árvore AVL, da rubro-negra e da árvore B para as mesmas chaves |
| [b-tree](b-tree/) | `b_tree_index.c` | um índice sobre uma árvore B, com os nós mostrados nível por nível depois de cada comando; a árvore está em `b_tree.c` |
| [domino-game](domino-game/) | `main.c`, `domino.c`, `piece_list.c` | [uma partida de dominó contra o computador](domino-game/README.pt-BR.md), com as peças em listas duplamente encadeadas |

[common](common/) tem o que os programas de comandos compartilham: a leitura dos comandos, as cores e o desenho de
uma árvore.

A explicação completa está em cinco textos: [Estruturas lineares](../notes/linear-structures.pt-BR.md), sobre
vetores, pilhas e listas encadeadas; [Filas e heaps](../notes/queues-and-heaps.pt-BR.md), sobre vetores circulares,
heaps e heapsort; [Ordenação e busca](../notes/sorting-and-searching.pt-BR.md), sobre
quatro ordenações, a busca binária e o hashing; [Árvores de busca](../notes/search-trees.pt-BR.md), sobre
árvores binárias de busca e árvores AVL; e [Árvores balanceadas](../notes/balanced-trees.pt-BR.md), sobre árvores
rubro-negras e árvores B.

## Como rodar

A pasta é um trabalho só. `make` compila todos os programas em `build/` com `-Wall -Wextra -Wpedantic` e
para em qualquer aviso, e `make test` roda os testes descritos abaixo.

Em container, na raiz do repositório:

```sh
./run algorithms-and-data-structures/data-structures test     # compila tudo e roda os testes
./run algorithms-and-data-structures/data-structures demo     # toca as sessões do demo.sh, sem entrada
./run algorithms-and-data-structures/data-structures run      # mede as ordenações e desenha os gráficos
```

O `demo` toca as estruturas que têm um programa de comandos e uma execução curta da bancada de ordenação, diz o que
cada passo mostra e para no primeiro passo que não imprime o que devia. Um programa à mão, nesta pasta: `make build/hashing/hash_table && build/hashing/hash_table`.

Nativo, nesta pasta:

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | `gcc`, `make`, `python3` e `valgrind` do gerenciador de pacotes | `make test` |
| macOS | Xcode Command Line Tools (`xcode-select --install`) e GNU coreutils, para o `timeout`; o Valgrind não roda nos macOS recentes, e o teste o pula quando ele falta | `make test` |
| Windows | WSL, com os requisitos do Linux | `make test` |

Os comandos nativos foram conferidos no Linux, dentro do container, e não no macOS nem no Windows.

## Testes

O [run-tests.sh](run-tests.sh) roda cada programa com cada entrada de `tests/<programa>/` e compara o que
ele imprime com a saída gravada ao lado: `tests/stack/reverse_words/long-word.in` é uma entrada de
`build/stack/reverse_words`, e `long-word.expected` o que ele imprime. São 53 casos. Uma falha mostra o
caso, o código de saída ou as primeiras linhas da diferença.

A fila, o deque, o heap, a árvore rubro-negra, a árvore B e as ordenações da bancada têm também testes de unidade, na
pasta `tests` de cada um, descritos no README dele. O `make test` os roda depois dos casos, no Valgrind quando ele está
instalado, e depois roda os testes de ponta a ponta da bancada de ordenação e o demo.

- Os programas rodam com `TERM=dumb`, em que limpar a tela não imprime nada.
- O programa de ordenação, a árvore que insere ao acaso e o dominó alimentam o `rand()` com o relógio. O
  [tests/fixed-time.c](tests/fixed-time.c), carregado com `LD_PRELOAD`, faz o `time()` devolver sempre o
  mesmo instante, então eles sorteiam os mesmos números em toda execução.
- Os endereços que os programas de ponteiros imprimem aparecem como `0xADDRESS`.
- Quando o Valgrind está instalado, cada caso também roda nele com a verificação de vazamentos, e falha em
  qualquer erro de memória ou vazamento.

`tests/known-warnings.txt` e `tests/known-memory-errors.txt` listam arquivos que podem compilar com avisos
ou falhar no Valgrind; as duas listas estão vazias.

```sh
./run algorithms-and-data-structures/data-structures test
sh run-tests.sh --record    # nesta pasta, depois do make: grava os .expected a partir dos programas
```

## Limitações

- `circular_list.c` faz uma passada de trocas depois de cada inserção, então a lista que ele imprime não
  fica ordenada (`37 559 13 5591 2 1123 1`). A remoção dele não remove a cabeça de uma lista com mais de um
  nó.
- `join_arrays.c` escreve o segundo vetor depois do primeiro e mantém os valores repetidos.
- Em `avl_tree.c`, o campo `bf` guarda a altura de cada nó, e não o fator de balanceamento dele. Um valor
  que já está na árvore não é inserido de novo.
- `product_sorting.c` mostra quick sort e merge sort no menu, mas eles não estão implementados. A busca por
  preço lê um número inteiro, então só acha produtos de preço inteiro. Os nomes dos produtos que ele gera
  estão em português: `Nº1 gerado "aleatoriamente".`
- `hash_table.c` imprime os valores que já estão numa posição antes de acrescentar um novo nela.
- Os nomes dos produtos são lidos com `fgets` em tamanhos fixos (20 caracteres na lista duplamente
  encadeada e no programa de ordenação); um nome maior é cortado, e o resto da linha é lido como a resposta
  seguinte.
- `reverse_words.c` inverte uma palavra quando vem depois dela um espaço ou o fim da linha, então a última
  palavra de uma frase sem quebra de linha no fim fica como está.
- Os programas leem com `scanf` e não conferem o que ele devolve, então uma entrada que não é número dá
  resultados sem sentido, e um menu fica esperando uma entrada que não vem.
- Os menus limpam a tela com uma sequência ANSI, que um terminal sem suporte a ANSI imprime como texto.
- No macOS o `LD_PRELOAD` não vale, então os casos que sorteiam números dão outros números e falham.

## Créditos

- `avl-tree/avl_tree.c`: o código inicial veio com o trabalho.
- `binary-search-tree/binary_search_tree.c`: o código inicial veio com o trabalho.
- O dominó lista os créditos dele [no README dele](domino-game/README.pt-BR.md).

## Referências

- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. Elsevier, 2012. Veja as [referências de algoritmos e estruturas de dados](../../docs/references/algorithms-and-data-structures.md).
- DASGUPTA, S.; PAPADIMITRIOU, C.; VAZIRANI, U. Algoritmos. 1. ed. McGraw-Hill Brasil, 2009. Veja as [referências de algoritmos e estruturas de dados](../../docs/references/algorithms-and-data-structures.md).
- ZIVIANI, N. Projeto de algoritmos com implementações em Pascal e C. 2. ed. Thomson, 2004. Veja as [referências de algoritmos e estruturas de dados](../../docs/references/algorithms-and-data-structures.md).
- SANTOS, C. S.; AZEREDO, P. A. Tabelas: organização e pesquisa. Bookman, 2008. Veja as [referências de algoritmos e estruturas de dados](../../docs/references/algorithms-and-data-structures.md).
