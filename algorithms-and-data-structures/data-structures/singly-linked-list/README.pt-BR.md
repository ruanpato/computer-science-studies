[English](README.md) · **Português**

# Listas simplesmente encadeadas

Duas listas cujos nós apontam só para o seguinte: uma lista de inteiros mantida em ordem crescente, e uma
lista de produtos com menu.

| | |
|---|---|
| Área | [Estruturas de dados](../README.pt-BR.md) |
| Linguagem e ferramentas | C11; GCC, Make e Valgrind |
| Roda em | `c-cpp` |

## O que pede

| Arquivo | O que faz |
|---|---|
| `sorted_integers.c` | Lê inteiros até um 0 e insere cada um em ordem, depois lê valores para apagar até um 0, e imprime a lista. |
| `product_list.c` | Uma lista de produtos (código, nome, preço) com menu para inserir na cabeça, remover pelo código e listar. |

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
| Linux | `gcc` e `make` do gerenciador de pacotes | `make build/singly-linked-list/sorted_integers && build/singly-linked-list/sorted_integers` |
| macOS | Xcode Command Line Tools (`xcode-select --install`) | `make build/singly-linked-list/sorted_integers && build/singly-linked-list/sorted_integers` |
| Windows | WSL, com os requisitos do Linux | `make build/singly-linked-list/sorted_integers && build/singly-linked-list/sorted_integers` |

Os comandos nativos foram conferidos no Linux, dentro do container, e não no macOS nem no Windows.

### Exemplos

Cada comando compila o programa e o roda com uma entrada gravada, na pasta da área. As saídas foram tiradas
com `TERM=dumb`, em que os menus não limpam a tela; `grep`, `sed`, `head` e `tail` só escolhem as linhas que
mostram o resultado.

`sorted_integers.c`:

```text
$ make -s build/singly-linked-list/sorted_integers && echo "5 3 8 1 0 3 42 0" | build/singly-linked-list/sorted_integers
Fill the list with integers (type 0 to go on): Erase inserted values (type 0 to go on): Sorted values
1 5 8
```

`product_list.c`:

```text
$ make -s build/singly-linked-list/product_list && build/singly-linked-list/product_list < tests/singly-linked-list/product_list/insert-remove-list.in | grep -E 'Code|Product:'
|   Code: 20|
|   Product: Infinite coffee|
|   Code: 10|
|   Product: Rubber duck|
|   Code: 20|
|   Product: Infinite coffee|
```

## Conceitos

Cada nó guarda um valor e o endereço do nó seguinte, e a lista é o endereço do primeiro. Inserir ou remover na
cabeça muda um ponteiro. Em qualquer outro lugar, o programa primeiro anda da cabeça até o nó anterior ao
ponto, guardando esse nó anterior, e depois liga o nó novo depois dele ou desliga o que vem a seguir.
`sorted_integers.c` para a caminhada no primeiro valor que não é menor, o que mantém a lista ordenada.

```mermaid
flowchart LR
    head["list"] --> n1["1 | next"] --> n2["5 | next"] --> n3["8 | next"] --> null["NULL"]
```

### Complexidade

| Operação | Melhor | Médio | Pior | Espaço extra |
|---|---|---|---|---|
| Inserir em ordem (`sorted_integers`) | $\Theta(1)$ | $\Theta(n)$ | $\Theta(n)$ | $\Theta(1)$ |
| Inserir na cabeça (`product_list`) | $\Theta(1)$ | $\Theta(1)$ | $\Theta(1)$ | $\Theta(1)$ |
| Remover um valor ou um código | $\Theta(1)$ | $\Theta(n)$ | $\Theta(n)$ | $\Theta(1)$ |
| Imprimir ou listar | $\Theta(n)$ | $\Theta(n)$ | $\Theta(n)$ | $\Theta(1)$ |

$n$ é o número de elementos. Os melhores casos são um valor que vai para a cabeça, ou é achado nela. Cada nó
ocupa um valor e um ponteiro, $\Theta(n)$ para a lista.

A explicação completa está em [Estruturas lineares](../../notes/linear-structures.pt-BR.md), que acompanha
passo a passo uma inserção e uma remoção de `sorted_integers.c`.

## Testes

Cada caso roda o programa com uma entrada gravada em `tests/singly-linked-list/`, compara o que ele imprime
com a saída gravada e o roda no Valgrind; o [README da área](../README.pt-BR.md#testes) descreve como.

- `sorted_integers/insert-and-remove`: insere 5, 3, 8 e 1, apaga o 3 e um 42 que não existe, e imprime 1 5 8.
- `sorted_integers/remove-first`: apaga o valor da cabeça.
- `product_list/insert-remove-list`: lista uma lista vazia, insere dois produtos, remove um e um código que
  não existe, e lista de novo.
- `product_list/remove-from-empty`: remove um código de uma lista vazia.

```sh
./run algorithms-and-data-structures/data-structures test
```

## Limitações

- `sorted_integers.c` apaga só o primeiro nó de um valor repetido.
- `product_list.c` insere na cabeça, então lista os produtos do último inserido para o primeiro, e aceita
  códigos repetidos.
- Os programas leem com `scanf` e não conferem o que ele devolve, então uma entrada que não é número dá
  resultados sem sentido.

## Referências

- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. Elsevier, 2012. Veja as [referências de algoritmos e estruturas de dados](../../../docs/references/algorithms-and-data-structures.md).
- ZIVIANI, N. Projeto de algoritmos com implementações em Pascal e C. 2. ed. Thomson, 2004. Veja as [referências de algoritmos e estruturas de dados](../../../docs/references/algorithms-and-data-structures.md).
