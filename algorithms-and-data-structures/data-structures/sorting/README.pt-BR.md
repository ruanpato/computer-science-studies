[English](README.md) · **Português**

# Ordenação de uma lista duplamente encadeada

Uma lista duplamente encadeada de produtos, digitados ou gerados ao acaso, ordenada por inserção ou por
seleção pelo código ou pelo preço, movendo nós e não valores, e depois buscada por busca binária.

| | |
|---|---|
| Área | [Estruturas de dados](../README.pt-BR.md) |
| Linguagem e ferramentas | C11; GCC, Make e Valgrind |
| Roda em | `c-cpp` |

## O que pede

| Arquivo | O que faz |
|---|---|
| `product_sorting.c` | Um menu para inserir, remover, listar nos dois sentidos, preencher com produtos ao acaso, ordenar pelos dois métodos e, depois de ordenar, achar um produto pelo código ou pelo preço. |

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
| Linux | `gcc` e `make` do gerenciador de pacotes | `make build/sorting/product_sorting && build/sorting/product_sorting` |
| macOS | Xcode Command Line Tools (`xcode-select --install`) | `make build/sorting/product_sorting && build/sorting/product_sorting` |
| Windows | WSL, com os requisitos do Linux | `make build/sorting/product_sorting && build/sorting/product_sorting` |

Os comandos nativos foram conferidos no Linux, dentro do container, e não no macOS nem no Windows.

### Exemplos

Cada comando compila o programa e o roda com uma entrada gravada, na pasta da área. As saídas foram tiradas
com `TERM=dumb`, em que os menus não limpam a tela; `grep`, `sed`, `head` e `tail` só escolhem as linhas que
mostram o resultado.

`product_sorting.c`:

```text
$ make -s build/sorting/product_sorting && build/sorting/product_sorting < tests/sorting/product_sorting/insertion-sort-by-code.in | grep -E '^Code|Sorted|found'
Code: 30
Code: 10
Code: 20
-> Sorted by code with Insertion Sort.
Code: 30
Code: 20
Code: 10
-> Product found:
Code: 10
```

A primeira listagem vai do início ao fim, antes de ordenar; a segunda, depois de ordenar, vai do fim ao
início.

## Conceitos

- **Ordenação por inserção.** Cada nó, do segundo em diante, volta trocando de lugar com o nó anterior
  enquanto é menor. A troca religa os dois nós e os vizinhos deles, num de quatro casos (na cabeça, na cauda,
  nas duas ou no meio), então os produtos nunca se movem na memória.
- **Ordenação por seleção.** Para cada posição, acha o menor nó dali até o fim e o troca com o nó daquela
  posição.
- **Busca binária numa lista.** Cada passo anda do início do intervalo até o meio dele, compara e segue com a
  metade antes ou depois do meio. Faz $O(\log n)$ comparações, mas as caminhadas somam cerca de
  $\frac{n}{2} + \frac{n}{4} + \dots$, ou seja, $\Theta(n)$ passos; num vetor, o meio estaria a um índice de
  distância.

```mermaid
flowchart LR
    subgraph before ["antes da troca"]
        p1["30"] <--> j1["10 (J)"] <--> n1["20"]
    end
    subgraph after ["depois da troca"]
        j2["10 (J)"] <--> p2["30"] <--> n2["20"]
    end
    before --> after
```

### Complexidade

| Operação | Melhor | Médio | Pior | Espaço extra |
|---|---|---|---|---|
| Inserir no fim | $\Theta(1)$ | $\Theta(1)$ | $\Theta(1)$ | $\Theta(1)$ |
| Remover pelo código | $\Theta(n)$ | $\Theta(n)$ | $\Theta(n)$ | $\Theta(1)$ |
| Ordenação por inserção | $\Theta(n^2)$ | $\Theta(n^2)$ | $\Theta(n^2)$ | $\Theta(1)$ |
| Ordenação por seleção | $\Theta(n^2)$ | $\Theta(n^2)$ | $\Theta(n^2)$ | $\Theta(1)$ |
| Busca binária | $\Theta(n)$ | $\Theta(n)$ | $\Theta(n)$ | $O(\log n)$ |

$n$ é o número de elementos. O laço de dentro da ordenação por inserção volta até a cabeça mesmo quando
nenhuma troca é necessária, então uma lista ordenada também leva $\Theta(n^2)$; a versão dos livros para no
primeiro nó que não é maior, e leva $\Theta(n)$ numa lista ordenada. A remoção segue até o fim da lista depois
de achar o código. A busca binária é recursiva, então o espaço dela é a profundidade da recursão.

A explicação completa está em [Ordenação e busca](../../notes/sorting-and-searching.pt-BR.md), que acompanha
as duas ordenações nos cinco códigos do teste `random-fill`. A [bancada de ordenação](../sorting-bench/README.pt-BR.md)
conta as comparações das duas e mede o tempo delas ao lado de outras sete ordenações.

## Testes

Cada caso roda o programa com uma entrada gravada em `tests/sorting/`, compara o que ele imprime com a saída
gravada e o roda no Valgrind; o [README da área](../README.pt-BR.md#testes) descreve como.

- `product_sorting/insertion-sort-by-code`: digita três produtos, ordena-os pelo código por inserção, lista de
  trás para a frente e acha o código 10.
- `product_sorting/selection-sort-by-price`: ordena três produtos digitados pelo preço por seleção.
- `product_sorting/random-fill`: preenche cinco produtos ao acaso, com o relógio fixado pelos testes, e os
  ordena pelo código pelos dois métodos.
- `product_sorting/search-missing-code`: busca 15, 30 e 99 numa lista ordenada.
- `product_sorting/insertion-sort-thousands`: preenche 4000 produtos ao acaso, ordena-os pelo código por
  inserção dentro dos 5 segundos que um caso pode levar e acha o código 500.
- `product_sorting/search-by-price`: ordena pelo preço e acha o produto que custa 4.
- `product_sorting/empty-and-unimplemented`: tenta as opções numa lista vazia e as que não estão
  implementadas, e depois apaga a lista.

```sh
./run algorithms-and-data-structures/data-structures test
```

## Limitações

- Quick sort e merge sort estão no menu, mas não implementados.
- A busca por preço lê um número inteiro, então só acha produtos de preço inteiro.
- Os nomes dos produtos gerados estão em português: `Nº1 gerado "aleatoriamente".`
- Os nomes são lidos com `fgets` em 20 caracteres.
- Os programas leem com `scanf` e não conferem o que ele devolve, então uma entrada que não é número dá
  resultados sem sentido.

## Referências

- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. Elsevier, 2012. Veja as [referências de algoritmos e estruturas de dados](../../../docs/references/algorithms-and-data-structures.md).
- ZIVIANI, N. Projeto de algoritmos com implementações em Pascal e C. 2. ed. Thomson, 2004. Veja as [referências de algoritmos e estruturas de dados](../../../docs/references/algorithms-and-data-structures.md).
