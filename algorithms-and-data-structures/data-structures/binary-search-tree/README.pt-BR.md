[English](README.md) · **Português**

# Árvore binária de busca

Uma árvore binária de busca de inteiros com um menu colorido para inserir, remover, inserir valores ao acaso e
imprimir a árvore em ordem, pré-ordem e pós-ordem.

| | |
|---|---|
| Área | [Estruturas de dados](../README.pt-BR.md) |
| Linguagem e ferramentas | C11; GCC, Make e Valgrind |
| Roda em | `c-cpp` |

## O que pede

| Arquivo | O que faz |
|---|---|
| `binary_search_tree.c` | Insere valores, ignorando os repetidos, remove um valor com qualquer número de filhos, insere valores ao acaso de 0 a 999 e imprime os três percursos. |

## Como rodar

### Em container

Na raiz do repositório (veja o [guia de execução](../../../docs/running.pt-BR.md) para a primeira
configuração):

```sh
./run algorithms-and-data-structures/data-structures test     # compila e testa a área
./run algorithms-and-data-structures/data-structures shell    # um terminal na imagem
```

Nesse terminal, cada comando dos exemplos abaixo compila um programa e o roda.

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos.

### Nativo

Em `algorithms-and-data-structures/data-structures`:

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | `gcc` e `make` do gerenciador de pacotes | `make build/binary-search-tree/binary_search_tree && build/binary-search-tree/binary_search_tree` |
| macOS | Xcode Command Line Tools (`xcode-select --install`) | `make build/binary-search-tree/binary_search_tree && build/binary-search-tree/binary_search_tree` |
| Windows | WSL, com os requisitos do Linux | `make build/binary-search-tree/binary_search_tree && build/binary-search-tree/binary_search_tree` |

Os comandos nativos foram conferidos no Linux, dentro do container, e não no macOS nem no Windows.

### Exemplos

Cada comando compila o programa e o roda com uma entrada gravada, na pasta da área. As saídas foram tiradas
com `TERM=dumb`, em que os menus não limpam a tela; `grep`, `sed`, `head` e `tail` só escolhem as linhas que
mostram o resultado.

`binary_search_tree.c`:

```text
$ make -s build/binary-search-tree/binary_search_tree && build/binary-search-tree/binary_search_tree < tests/binary-search-tree/binary_search_tree/insert-print-remove.in | sed 's/\x1b\[[0-9;]*m//g' | grep -F '[*]'
-> [*] In order: [ 20 30 40 50 60 70 80 ]
-> [*] Pre order: [ 50 30 20 40 70 60 80 ]
-> [*] Post order: [ 20 40 30 60 80 70 50 ]
-> [*] In order: [ 20 40 50 60 70 80 ]
-> [*] In order: [ 40 50 60 80 ]
-> [*] Pre order: [ 50 40 60 80 ]
-> [*] Program ended.
```

## Conceitos

Cada nó tem chaves menores na subárvore esquerda e maiores na direita, então uma busca, uma inserção ou uma
remoção percorre um caminho a partir da raiz, e o percurso em ordem imprime as chaves ordenadas. Remover um nó
com dois filhos o troca pelo maior nó da subárvore esquerda, o antecessor dele, que não tem filho direito; se
o antecessor tem um filho esquerdo, esse filho toma o lugar dele. A altura $h$ da árvore decide o custo: cerca
de $\log_2 n$ para chaves inseridas ao acaso, e $n$ para chaves inseridas em ordem.

```mermaid
flowchart TB
    n50["50"] --> n30["30"] & n70["70"]
    n30 --> n20["20"] & n40["40"]
    n70 --> n60["60"] & n80["80"]
```

### Complexidade

| Operação | Melhor | Médio | Pior | Espaço extra |
|---|---|---|---|---|
| Inserir | $\Theta(1)$ | $\Theta(\log n)$ | $\Theta(n)$ | $\Theta(h)$ |
| Remover | $\Theta(1)$ | $\Theta(\log n)$ | $\Theta(n)$ | $\Theta(h)$ |
| Percorrer (em ordem, pré ou pós-ordem) | $\Theta(n)$ | $\Theta(n)$ | $\Theta(n)$ | $\Theta(h)$ |
| Inserir $k$ valores ao acaso | $\Theta(k)$ | $\Theta(k \log (n + k))$ | $\Theta(k (n + k))$ | $\Theta(h)$ |

$n$ é o número de elementos. As funções são recursivas, então o espaço delas é a altura da árvore. O caso
médio é o de chaves inseridas em ordem aleatória; o pior é uma árvore que é um caminho.

A explicação completa está em [Árvores de busca](../../notes/search-trees.pt-BR.md), que acompanha a remoção
do teste `remove-with-predecessor-child`.

## Testes

Cada caso roda o programa com uma entrada gravada em `tests/binary-search-tree/`, compara o que ele imprime
com a saída gravada e o roda no Valgrind; o [README da área](../README.pt-BR.md#testes) descreve como.

- `binary_search_tree/insert-print-remove`: monta a árvore do diagrama, imprime os três percursos e remove o
  30, que tem dois filhos, depois o 20, que tomou o lugar dele, um 99 que não existe e o 70.
- `binary_search_tree/remove-with-predecessor-child`: remove o 50, cujo antecessor 40 tem o filho esquerdo 35.
- `binary_search_tree/random-fill`: insere oito valores ao acaso, com o relógio fixado pelos testes, e os
  imprime.
- `binary_search_tree/empty`: imprime e remove numa árvore vazia.

```sh
./run algorithms-and-data-structures/data-structures test
```

## Limitações

- Valores ao acaso que já estão na árvore não são inseridos de novo, então a árvore pode receber menos valores
  que o pedido.
- O menu usa cores ANSI, e não há opção para desligá-las.
- Os programas leem com `scanf` e não conferem o que ele devolve, então uma entrada que não é número dá
  resultados sem sentido.

## Créditos

- O código inicial veio com o trabalho.

## Referências

- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. Elsevier, 2012. Veja as [referências de algoritmos e estruturas de dados](../../../docs/references/algorithms-and-data-structures.md).
- ZIVIANI, N. Projeto de algoritmos com implementações em Pascal e C. 2. ed. Thomson, 2004. Veja as [referências de algoritmos e estruturas de dados](../../../docs/references/algorithms-and-data-structures.md).
- SANTOS, C. S.; AZEREDO, P. A. Tabelas: organização e pesquisa. Bookman, 2008. Veja as [referências de algoritmos e estruturas de dados](../../../docs/references/algorithms-and-data-structures.md).
