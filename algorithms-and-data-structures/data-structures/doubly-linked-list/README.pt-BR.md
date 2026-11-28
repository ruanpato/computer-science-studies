[English](README.md) · **Português**

# Lista duplamente encadeada

Uma lista de produtos cujos nós apontam para o anterior e o seguinte, com ponteiros para as duas pontas e uma
contagem, e um menu para inserir, remover e listar.

| | |
|---|---|
| Área | [Estruturas de dados](../README.pt-BR.md) |
| Linguagem e ferramentas | C11; GCC, Make e Valgrind |
| Roda em | `c-cpp` |

## O que pede

| Arquivo | O que faz |
|---|---|
| `doubly_linked_list.c` | Insere produtos no fim, recusando um código que já está na lista, remove um produto pelo código, pedindo de novo um código que não está lá, e lista do primeiro ao último. |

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
| Linux | `gcc` e `make` do gerenciador de pacotes | `make build/doubly-linked-list/doubly_linked_list && build/doubly-linked-list/doubly_linked_list` |
| macOS | Xcode Command Line Tools (`xcode-select --install`) | `make build/doubly-linked-list/doubly_linked_list && build/doubly-linked-list/doubly_linked_list` |
| Windows | WSL, com os requisitos do Linux | `make build/doubly-linked-list/doubly_linked_list && build/doubly-linked-list/doubly_linked_list` |

Os comandos nativos foram conferidos no Linux, dentro do container, e não no macOS nem no Windows.

### Exemplos

Cada comando compila o programa e o roda com uma entrada gravada, na pasta da área. As saídas foram tiradas
com `TERM=dumb`, em que os menus não limpam a tela; `grep`, `sed`, `head` e `tail` só escolhem as linhas que
mostram o resultado.

`doubly_linked_list.c`:

```text
$ make -s build/doubly-linked-list/doubly_linked_list && build/doubly-linked-list/doubly_linked_list < tests/doubly-linked-list/doubly_linked_list/insert-remove-list.in | grep -E 'Product [0-9]|Code:'
Product 1
Code: 1
Product 2
Code: 2
Product 3
Code: 3
Product 1
Code: 1
Product 2
Code: 3
Product 1
Code: 3
```

## Conceitos

Com um ponteiro para o nó anterior em cada nó e um ponteiro para o último nó na lista, inserir no fim e
desligar um nó depois de achá-lo levam um número fixo de trocas de ponteiro, e a lista pode ser percorrida nos
dois sentidos. Remover um nó é um de quatro casos: o único nó, o primeiro, o último ou um do meio; cada um
acerta os ponteiros dos vizinhos e as pontas da lista.

```mermaid
flowchart LR
    first["first"] --> a
    last["last"] --> c
    a["prev | 1 | next"] <--> b["prev | 2 | next"] <--> c["prev | 3 | next"]
```

### Complexidade

| Operação | Melhor | Médio | Pior | Espaço extra |
|---|---|---|---|---|
| Inserir no fim, depois de conferir o código | $\Theta(1)$ | $\Theta(n)$ | $\Theta(n)$ | $\Theta(1)$ |
| Remover pelo código | $\Theta(n)$ | $\Theta(n)$ | $\Theta(n)$ | $\Theta(1)$ |
| Listar | $\Theta(n)$ | $\Theta(n)$ | $\Theta(n)$ | $\Theta(1)$ |
| Liberar a lista | $\Theta(n)$ | $\Theta(n)$ | $\Theta(n)$ | $\Theta(1)$ |

$n$ é o número de elementos. Ligar o nó no fim é $\Theta(1)$; a conferência de código repetido percorre a
lista, e só é imediata com a lista vazia. Remover confere o código e depois percorre a lista inteira.

A explicação completa está em [Estruturas lineares](../../notes/linear-structures.pt-BR.md), que acompanha os
quatro casos de uma remoção.

## Testes

Cada caso roda o programa com uma entrada gravada em `tests/doubly-linked-list/`, compara o que ele imprime
com a saída gravada e o roda no Valgrind; o [README da área](../README.pt-BR.md#testes) descreve como.

- `doubly_linked_list/insert-remove-list`: lista uma lista vazia, insere três produtos com um código repetido
  recusado, remove o do meio, pede de novo um código que não existe, remove o primeiro e lista.

```sh
./run algorithms-and-data-structures/data-structures test
```

## Limitações

- Os nomes são lidos com `fgets` em 20 caracteres; um nome maior é cortado, e o resto da linha é lido como a
  resposta seguinte.
- Os preços são impressos sem casas decimais (`%.f`).
- Os programas leem com `scanf` e não conferem o que ele devolve, então uma entrada que não é número dá
  resultados sem sentido.

## Referências

- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. Elsevier, 2012. Veja as [referências de algoritmos e estruturas de dados](../../../docs/references/algorithms-and-data-structures.md).
- ZIVIANI, N. Projeto de algoritmos com implementações em Pascal e C. 2. ed. Thomson, 2004. Veja as [referências de algoritmos e estruturas de dados](../../../docs/references/algorithms-and-data-structures.md).
