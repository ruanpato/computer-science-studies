[English](README.md) · **Português**

# Lista circular encadeada

Uma lista de inteiros cujo último nó aponta de volta para o primeiro, montada a partir de um conjunto fixo de
valores, impressa, e impressa de novo depois de duas remoções.

| | |
|---|---|
| Área | [Estruturas de dados](../README.pt-BR.md) |
| Linguagem e ferramentas | C11; GCC, Make e Valgrind |
| Roda em | `c-cpp` |

## O que pede

| Arquivo | O que faz |
|---|---|
| `circular_list.c` | Insere 2, 1, 13, 37, 559, 5591 e 1123, imprime a lista, remove o 5 (que não existe) e o 5591, e imprime de novo. |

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
| Linux | `gcc` e `make` do gerenciador de pacotes | `make build/circular-linked-list/circular_list && build/circular-linked-list/circular_list` |
| macOS | Xcode Command Line Tools (`xcode-select --install`) | `make build/circular-linked-list/circular_list && build/circular-linked-list/circular_list` |
| Windows | WSL, com os requisitos do Linux | `make build/circular-linked-list/circular_list && build/circular-linked-list/circular_list` |

Os comandos nativos foram conferidos no Linux, dentro do container, e não no macOS nem no Windows.

### Exemplos

Cada comando compila o programa e o roda com uma entrada gravada, na pasta da área. As saídas foram tiradas
com `TERM=dumb`, em que os menus não limpam a tela; `grep`, `sed`, `head` e `tail` só escolhem as linhas que
mostram o resultado.

`circular_list.c`:

```text
$ make -s build/circular-linked-list/circular_list && build/circular-linked-list/circular_list
37
559
13
5591
2
1123
1

/===========================================================================================================================================================/

37
559
13
2
1123
1
```

## Conceitos

Numa lista circular nenhum nó aponta para `NULL`: a caminhada começa na cabeça e para quando volta a ela,
então imprimir é um laço `do ... while`. Cada inserção anda até o último nó, liga o novo entre ele e a cabeça,
e depois faz uma passada que troca valores vizinhos fora de ordem.

```mermaid
flowchart LR
    head["head"] --> a["37 | next"] --> b["559 | next"] --> c["13 | next"] --> d["... | next"]
    d --> a
```

### Complexidade

| Operação | Melhor | Médio | Pior | Espaço extra |
|---|---|---|---|---|
| Inserir | $\Theta(n)$ | $\Theta(n)$ | $\Theta(n)$ | $\Theta(1)$ |
| Remover um valor | $\Theta(1)$ | $\Theta(n)$ | $\Theta(n)$ | $\Theta(1)$ |
| Imprimir | $\Theta(n)$ | $\Theta(n)$ | $\Theta(n)$ | $\Theta(1)$ |

$n$ é o número de elementos. A inserção sempre anda até o último nó e faz a passada, as duas em $\Theta(n)$;
uma lista com um nó ou nenhum é o único caso em $\Theta(1)$. A remoção é mais rápida quando o valor vem logo
depois da cabeça.

A explicação completa está em [Estruturas lineares](../../notes/linear-structures.pt-BR.md), que acompanha a
lista deste programa e compara vetores e listas.

## Testes

Cada caso roda o programa com uma entrada gravada em `tests/circular-linked-list/`, compara o que ele imprime
com a saída gravada e o roda no Valgrind; o [README da área](../README.pt-BR.md#testes) descreve como.

- `circular_list/fixed-values`: monta a lista de sete valores, remove dois e a imprime antes e depois.

```sh
./run algorithms-and-data-structures/data-structures test
```

## Limitações

- Uma passada de trocas depois de cada inserção não ordena a lista: ela imprime `37 559 13 5591 2 1123 1`.
- A remoção não remove a cabeça de uma lista com mais de um nó, e o `main` não usa a cabeça que ela devolve.

## Referências

- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. Elsevier, 2012. Veja as [referências de algoritmos e estruturas de dados](../../../docs/references/algorithms-and-data-structures.md).
- ZIVIANI, N. Projeto de algoritmos com implementações em Pascal e C. 2. ed. Thomson, 2004. Veja as [referências de algoritmos e estruturas de dados](../../../docs/references/algorithms-and-data-structures.md).
