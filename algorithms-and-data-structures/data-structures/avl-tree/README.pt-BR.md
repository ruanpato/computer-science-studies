[English](README.md) · **Português**

# Árvore AVL

Uma árvore binária de busca que se mantém balanceada com rotações, de modo que as alturas das duas subárvores
de cada nó diferem em no máximo um, com um menu para criar, inserir, remover e imprimir cada nó com o seu
fator de balanceamento.

| | |
|---|---|
| Área | [Estruturas de dados](../README.pt-BR.md) |
| Linguagem e ferramentas | C11; GCC, Make e Valgrind |
| Roda em | `c-cpp` |

## O que pede

| Arquivo | O que faz |
|---|---|
| `avl_tree.c` | Cria uma árvore a partir de uma lista de valores, insere e remove valores com rebalanceamento, e imprime os percursos em pré-ordem, em ordem e em pós-ordem com o fator de balanceamento de cada nó. |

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
| Linux | `gcc` e `make` do gerenciador de pacotes | `make build/avl-tree/avl_tree && build/avl-tree/avl_tree` |
| macOS | Xcode Command Line Tools (`xcode-select --install`) | `make build/avl-tree/avl_tree && build/avl-tree/avl_tree` |
| Windows | WSL, com os requisitos do Linux | `make build/avl-tree/avl_tree && build/avl-tree/avl_tree` |

Os comandos nativos foram conferidos no Linux, dentro do container, e não no macOS nem no Windows.

### Exemplos

Cada comando compila o programa e o roda com uma entrada gravada, na pasta da área. As saídas foram tiradas
com `TERM=dumb`, em que os menus não limpam a tela; `grep`, `sed`, `head` e `tail` só escolhem as linhas que
mostram o resultado.

`avl_tree.c`:

```text
$ make -s build/avl-tree/avl_tree && build/avl-tree/avl_tree < tests/avl-tree/avl_tree/create-ascending.in | grep sequence
Pre order sequence: 4(BF=0)2(BF=0)1(BF=0)3(BF=0)6(BF=0)5(BF=0)7(BF=0)
In order sequence: 1(BF=0)2(BF=0)3(BF=0)4(BF=0)5(BF=0)6(BF=0)7(BF=0)
Post order sequence: 1(BF=0)3(BF=0)2(BF=0)5(BF=0)7(BF=0)6(BF=0)4(BF=0)
```

## Conceitos

O fator de balanceamento de um nó é a altura da subárvore esquerda menos a altura da direita,
$BF = h_E - h_D$, e uma árvore AVL o mantém em $`\{-1, 0, 1\}`$. Depois de uma inserção ou remoção, um nó que
chega a $\pm 2$ é corrigido por uma rotação (esquerda-esquerda ou direita-direita) ou duas (esquerda-direita
ou direita-esquerda), e cada uma muda um número constante de ponteiros. A altura fica abaixo de
$1{,}45 \log_2 (n + 2)$, então um caminho a partir da raiz tem $O(\log n)$ nós.

Cada nó guarda a altura da sua subárvore, a partir da qual `balance_factor()` calcula o fator em $\Theta(1)$.

```mermaid
flowchart TB
    subgraph before ["1, 2, 3 inseridos: 1 tem BF -2"]
        b1["1"] --> b2["2"]
        b2 --> b3["3"]
    end
    subgraph after ["depois de uma rotação à esquerda no 1"]
        a2["2"] --> a1["1"] & a3["3"]
    end
    before --> after
```

### Complexidade

| Operação | Melhor | Médio | Pior | Espaço extra |
|---|---|---|---|---|
| `insert` | $\Theta(1)$ | $\Theta(\log n)$ | $\Theta(\log n)$ | $\Theta(\log n)$ |
| `remove_value` | $\Theta(1)$ | $\Theta(\log n)$ | $\Theta(\log n)$ | $\Theta(\log n)$ |
| Uma rotação | $\Theta(1)$ | $\Theta(1)$ | $\Theta(1)$ | $\Theta(1)$ |
| `update_all_bf`, depois de cada operação do menu | $\Theta(n)$ | $\Theta(n)$ | $\Theta(n)$ | $\Theta(\log n)$ |
| Imprimir os três percursos | $\Theta(n)$ | $\Theta(n)$ | $\Theta(n)$ | $\Theta(\log n)$ |
| Criar a partir de $n$ valores | $\Theta(n \log n)$ | $\Theta(n \log n)$ | $\Theta(n \log n)$ | $\Theta(n)$ |

$n$ é o número de elementos. O `main` chama `update_all_bf` depois de cada criação, inserção e remoção, e ela
visita todos os nós, então cada operação do menu custa $\Theta(n)$, embora a operação na árvore custe
$\Theta(\log n)$. As funções são recursivas; o espaço delas é a altura.

A explicação completa está em [Árvores de busca](../../notes/search-trees.pt-BR.md), que acompanha passo a
passo as rotações do teste `create-ascending`. A [árvore rubro-negra](../red-black-tree/README.pt-BR.md#a-comparação)
compara a altura e as rotações dela com as desta árvore.

## Testes

Cada caso roda o programa com uma entrada gravada em `tests/avl-tree/`, compara o que ele imprime com a saída
gravada e o roda no Valgrind; o [README da área](../README.pt-BR.md#testes) descreve como.

- `avl_tree/create-ascending`: cria a árvore de 1 a 7, que precisa de rotações à esquerda, e imprime uma
  árvore perfeita com raiz 4.
- `avl_tree/create-descending`: cria de 7 a 1, que precisa de rotações à direita, e imprime a mesma árvore.
- `avl_tree/insert-and-delete`: insere 10, 5, 15 e 3, remove o 10, a raiz, e um 42 que não existe.
- `avl_tree/create-replaces-tree`: cria uma árvore por cima de uma que tem dois valores.
- `avl_tree/create-fifteen-ascending`: cria a árvore de 1 a 15, que roda de novo em nós que rotações
  anteriores moveram, e imprime uma árvore perfeita com raiz 8.

```sh
./run algorithms-and-data-structures/data-structures test
```

## Limitações

- O campo `bf` de cada nó guarda a altura da subárvore, e não o fator de balanceamento, que
  `balance_factor()` calcula a partir das alturas dos filhos.
- Um valor que já está na árvore não é inserido de novo.
- Os programas leem com `scanf` e não conferem o que ele devolve, então uma entrada que não é número dá
  resultados sem sentido.

## Créditos

- O código inicial veio com o trabalho.

## Referências

- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. Elsevier, 2012. Veja as [referências de algoritmos e estruturas de dados](../../../docs/references/algorithms-and-data-structures.md).
- ZIVIANI, N. Projeto de algoritmos com implementações em Pascal e C. 2. ed. Thomson, 2004. Veja as [referências de algoritmos e estruturas de dados](../../../docs/references/algorithms-and-data-structures.md).
- SANTOS, C. S.; AZEREDO, P. A. Tabelas: organização e pesquisa. Bookman, 2008. Veja as [referências de algoritmos e estruturas de dados](../../../docs/references/algorithms-and-data-structures.md).
