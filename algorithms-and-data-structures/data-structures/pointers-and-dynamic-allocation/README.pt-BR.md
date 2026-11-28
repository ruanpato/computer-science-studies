[English](README.md) · **Português**

# Ponteiros e alocação dinâmica

Quatro programas que alocam vetores com `malloc` e `realloc`, percorrem-nos com aritmética de ponteiros e
imprimem onde cada elemento fica na memória.

| | |
|---|---|
| Área | [Estruturas de dados](../README.pt-BR.md) |
| Linguagem e ferramentas | C11; GCC, Make e Valgrind |
| Roda em | `c-cpp` |

## O que pede

| Arquivo | O que faz |
|---|---|
| `character_addresses.c` | Lê um tamanho e essa quantidade de caracteres num vetor alocado, e imprime a posição, o endereço e o valor de cada um. |
| `student_records.c` | Aloca um vetor de registros de alunos (nome, endereço, número) do tamanho que lê, preenche-o e imprime cada registro com o seu endereço. |
| `growing_array.c` | Lê inteiros até um 0, aumentando o vetor em cinco posições com `realloc` cada vez que ele enche. |
| `join_arrays.c` | Lê dois vetores de inteiros, cada um terminado por um 0 e aumentado com `realloc`, e copia os dois num terceiro. |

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
| Linux | `gcc` e `make` do gerenciador de pacotes | `make build/pointers-and-dynamic-allocation/character_addresses && build/pointers-and-dynamic-allocation/character_addresses` |
| macOS | Xcode Command Line Tools (`xcode-select --install`) | `make build/pointers-and-dynamic-allocation/character_addresses && build/pointers-and-dynamic-allocation/character_addresses` |
| Windows | WSL, com os requisitos do Linux | `make build/pointers-and-dynamic-allocation/character_addresses && build/pointers-and-dynamic-allocation/character_addresses` |

Os comandos nativos foram conferidos no Linux, dentro do container, e não no macOS nem no Windows.

### Exemplos

Cada comando compila o programa e o roda com uma entrada gravada, na pasta da área. As saídas foram tiradas
com `TERM=dumb`, em que os menus não limpam a tela; `grep`, `sed`, `head` e `tail` só escolhem as linhas que
mostram o resultado.

`character_addresses.c`:

```text
$ make -s build/pointers-and-dynamic-allocation/character_addresses && printf '3\na\nb\nc\n' | build/pointers-and-dynamic-allocation/character_addresses
Type the length of vector: Position[0], Address[0x5f2ae16eb2c0], Value[a].
Position[1], Address[0x5f2ae16eb2c1], Value[b].
Position[2], Address[0x5f2ae16eb2c2], Value[c].
```

`student_records.c`:

```text
$ make -s build/pointers-and-dynamic-allocation/student_records && build/pointers-and-dynamic-allocation/student_records < tests/pointers-and-dynamic-allocation/student_records/two-students.in | tail -n 5
|Position [1].
Address(pointer) [0x5e407f05f35c].
|->Name: Grace Bytes
|->Student address: Null Pointer Avenue, 404
|-> Student id: 42
```

`growing_array.c`:

```text
$ make -s build/pointers-and-dynamic-allocation/growing_array && build/pointers-and-dynamic-allocation/growing_array < tests/pointers-and-dynamic-allocation/growing_array/grows-past-five.in | tail -n 8
->---> 3 [7]Type a different integer(0 to stop).
->Position[0], Address[0x5f6ec5c822e0], Value[1].
Position[1], Address[0x5f6ec5c822e4], Value[2].
Position[2], Address[0x5f6ec5c822e8], Value[3].
Position[3], Address[0x5f6ec5c822ec], Value[4].
Position[4], Address[0x5f6ec5c822f0], Value[5].
Position[5], Address[0x5f6ec5c822f4], Value[6].
Position[6], Address[0x5f6ec5c822f8], Value[7].
```

`join_arrays.c`:

```text
$ make -s build/pointers-and-dynamic-allocation/join_arrays && build/pointers-and-dynamic-allocation/join_arrays < tests/pointers-and-dynamic-allocation/join_arrays/two-arrays.in | tail -n 7
->v3[0] = 1
v3[1] = 2
v3[2] = 3
v3[3] = 4
v3[4] = 5
v3[5] = 3
v3[6] = 9
```

## Conceitos

Um vetor alocado com `malloc` é um bloco de elementos consecutivos; `v + i` é o endereço do elemento `i`, e
`*(v + i)` o valor dele. O `realloc` dá um bloco maior e copia nele os elementos antigos quando não consegue
aumentar o bloco no lugar, então o endereço do vetor pode mudar. `growing_array.c` cresce de cinco em cinco
posições, então ler $n$ valores pode copiar $5 + 10 + \dots$, cerca de $\frac{n^2}{10}$ elementos; dobrar o
tamanho copiaria menos de $2n$.

```mermaid
flowchart LR
    p["v (ponteiro)"] --> a0
    subgraph heap ["bloco do malloc"]
        a0["v[0]"] --- a1["v[1]"] --- a2["v[2]"] --- a3["v[3]"] --- a4["v[4]"]
    end
    a4 -.->|"cheio: realloc para 10"| b["bloco novo com v[0..9]"]
```

### Complexidade

| Operação | Melhor | Médio | Pior | Espaço extra |
|---|---|---|---|---|
| Ler e imprimir $n$ valores (`character_addresses`, `student_records`) | $\Theta(n)$ | $\Theta(n)$ | $\Theta(n)$ | $\Theta(n)$ |
| Ler $n$ valores, crescendo de 5 em 5 (`growing_array`) | $\Theta(n)$ | $O(n^2)$ | $O(n^2)$ | $\Theta(n)$ |
| Copiar dois vetores num terceiro (`join_arrays`) | $\Theta(n_1 + n_2)$ | $\Theta(n_1 + n_2)$ | $\Theta(n_1 + n_2)$ | $\Theta(n_1 + n_2)$ |

$n$ é o número de elementos. No melhor caso o `realloc` mantém o bloco no lugar, sem copiar; no pior, copia
todos os elementos a cada vez.

A explicação completa está em [Estruturas lineares](../../notes/linear-structures.pt-BR.md), que acompanha
passo a passo o crescimento do vetor de `growing_array.c`.

## Testes

Cada caso roda o programa com uma entrada gravada em `tests/pointers-and-dynamic-allocation/`, compara o que
ele imprime com a saída gravada e o roda no Valgrind; o [README da área](../README.pt-BR.md#testes) descreve
como.

- `character_addresses/three-characters`: lê três caracteres e os imprime com os seus endereços.
- `student_records/two-students`: preenche e imprime dois registros fictícios de alunos.
- `growing_array/grows-past-five`: digita sete valores, então o vetor cresce uma vez.
- `growing_array/zero-first`: termina logo com um 0 e não imprime nada.
- `join_arrays/two-arrays`: junta cinco valores, que fazem o primeiro vetor crescer, com dois.

```sh
./run algorithms-and-data-structures/data-structures test
```

## Limitações

- `join_arrays.c` escreve o segundo vetor depois do primeiro e mantém os valores repetidos, embora a função
  dele se chame `array_union`.
- Os endereços mudam de uma execução para outra; os testes os imprimem como `0xADDRESS`.
- Os programas leem com `scanf` e não conferem o que ele devolve, então uma entrada que não é número dá
  resultados sem sentido.

## Referências

- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. Elsevier, 2012. Veja as [referências de algoritmos e estruturas de dados](../../../docs/references/algorithms-and-data-structures.md).
- ZIVIANI, N. Projeto de algoritmos com implementações em Pascal e C. 2. ed. Thomson, 2004. Veja as [referências de algoritmos e estruturas de dados](../../../docs/references/algorithms-and-data-structures.md).
