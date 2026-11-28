[English](README.md) · **Português**

# Busca binária

Dez valores mantidos ordenados num vetor à medida que são lidos, e uma busca binária recursiva que acha a
posição de um valor ou diz que ele não está lá.

| | |
|---|---|
| Área | [Estruturas de dados](../README.pt-BR.md) |
| Linguagem e ferramentas | C11; GCC, Make e Valgrind |
| Roda em | `c-cpp` |

## O que pede

| Arquivo | O que faz |
|---|---|
| `binary_search.c` | Lê dez inteiros, ordenando o vetor por inserção depois de cada um, e então busca valores ou mostra o vetor por um menu. |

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
| Linux | `gcc` e `make` do gerenciador de pacotes | `make build/binary-search/binary_search && build/binary-search/binary_search` |
| macOS | Xcode Command Line Tools (`xcode-select --install`) | `make build/binary-search/binary_search && build/binary-search/binary_search` |
| Windows | WSL, com os requisitos do Linux | `make build/binary-search/binary_search && build/binary-search/binary_search` |

Os comandos nativos foram conferidos no Linux, dentro do container, e não no macOS nem no Windows.

### Exemplos

Cada comando compila o programa e o roda com uma entrada gravada, na pasta da área. As saídas foram tiradas
com `TERM=dumb`, em que os menus não limpam a tela; `grep`, `sed`, `head` e `tail` só escolhem as linhas que
mostram o resultado.

`binary_search.c`:

```text
$ make -s build/binary-search/binary_search && build/binary-search/binary_search < tests/binary-search/binary_search/search-missing.in | grep 'The value'
The value 42 is not in the vector.
The value 0 is not in the vector.
The value 10 is element 10 of the vector.
```

## Conceitos

A busca binária compara o valor com o meio de um intervalo ordenado e segue com a metade que pode contê-lo,
até achar o valor ou o intervalo ficar vazio (`fir > las`). Cada passo divide o intervalo ao meio, então um
intervalo de $n$ valores leva no máximo $\lfloor \log_2 n \rfloor + 1$ comparações: 4 para os dez valores
daqui.

O vetor fica ordenado por inserção: depois de cada valor novo, cada valor volta passando pelos maiores antes
dele. Só o valor mais novo está fora do lugar, então cada passada custa até o tamanho atual.

```mermaid
flowchart LR
    subgraph v ["v, ordenado"]
        a0["1"] --- a1["2"] --- a2["3"] --- a3["4"] --- a4["5"] --- a5["6"] --- a6["7"] --- a7["8"] --- a8["9"] --- a9["10"]
    end
    fir["fir = 0"] --> a0
    mid["mid = 4"] --> a4
    las["las = 9"] --> a9
```

### Complexidade

| Operação | Melhor | Médio | Pior | Espaço extra |
|---|---|---|---|---|
| Busca binária | $\Theta(1)$ | $\Theta(\log n)$ | $\Theta(\log n)$ | $\Theta(\log n)$ |
| Inserir um valor e ordenar de novo | $\Theta(k)$ | $\Theta(k)$ | $\Theta(k)$ | $\Theta(1)$ |
| Ler e ordenar os $n$ valores | $\Theta(n^2)$ | $\Theta(n^2)$ | $\Theta(n^2)$ | $\Theta(n)$ |
| Mostrar o vetor | $\Theta(n)$ | $\Theta(n)$ | $\Theta(n)$ | $\Theta(1)$ |

$n$ é o número de elementos. $k$ é o número de valores lidos até ali: cada passada percorre o prefixo inteiro,
mesmo quando só o último valor se move. A busca é recursiva, então o espaço dela é a profundidade da recursão;
o melhor caso acha o valor no primeiro meio.

A explicação completa está em [Ordenação e busca](../../notes/sorting-and-searching.pt-BR.md), que acompanha a
busca do 7 do teste `search-and-show`.

## Testes

Cada caso roda o programa com uma entrada gravada em `tests/binary-search/`, compara o que ele imprime com a
saída gravada e o roda no Valgrind; o [README da área](../README.pt-BR.md#testes) descreve como.

- `binary_search/search-and-show`: lê de 1 a 10 fora de ordem, acha o 7 e o 1 e mostra o vetor ordenado.
- `binary_search/search-missing`: busca 42 e 0, que não estão no vetor, e 10, o último valor.

```sh
./run algorithms-and-data-structures/data-structures test
```

## Limitações

- O programa sempre lê dez valores.
- Com valores repetidos, a busca acha um deles, nem sempre o primeiro.
- Os programas leem com `scanf` e não conferem o que ele devolve, então uma entrada que não é número dá
  resultados sem sentido.

## Referências

- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. Elsevier, 2012. Veja as [referências de algoritmos e estruturas de dados](../../../docs/references/algorithms-and-data-structures.md).
- DASGUPTA, S.; PAPADIMITRIOU, C.; VAZIRANI, U. Algoritmos. 1. ed. McGraw-Hill Brasil, 2009. Veja as [referências de algoritmos e estruturas de dados](../../../docs/references/algorithms-and-data-structures.md).
- ZIVIANI, N. Projeto de algoritmos com implementações em Pascal e C. 2. ed. Thomson, 2004. Veja as [referências de algoritmos e estruturas de dados](../../../docs/references/algorithms-and-data-structures.md).
