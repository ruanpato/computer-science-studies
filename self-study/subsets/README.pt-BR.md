[English](README.md) · **Português**

# Subconjuntos

Um programa em C que lê uma linha, guarda o conjunto das letras dela e imprime todos os subconjuntos desse
conjunto, do vazio ao conjunto inteiro, contando em binário. Ele também grava os subconjuntos num arquivo com
o nome das letras. Mostra o conjunto das partes como os números de $0$ a $2^n - 1$.

| | |
|---|---|
| Área | [Estudo por conta própria](../README.pt-BR.md) |
| Linguagem e ferramentas | C (GNU C11), GCC, Make, Valgrind (Memcheck), AddressSanitizer, clang-format |
| Roda em | `c-cpp` |

## O que pede

Dada uma linha de texto, listar todos os subconjuntos das letras que aparecem nela.

- ler uma linha da entrada padrão e imprimir o tamanho dela;
- guardar cada letra uma vez, maiúscula ou minúscula, em ordem alfabética, e imprimir esse conjunto;
- imprimir cada subconjunto do conjunto, um por linha, e gravar as mesmas linhas em `<letras>.txt` na pasta
  onde o programa roda.

## Como rodar

### Em container

Na raiz do repositório (o [guia de execução](../../docs/running.pt-BR.md) explica a preparação da primeira vez):

```sh
./run self-study/subsets test                        # compila, confere o formato e roda as conferências
echo "Ana Banana" | ./run self-study/subsets run     # roda o programa com uma linha
./run self-study/subsets shell                       # abre um terminal na imagem c-cpp
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. O programa grava o seu arquivo, `ABN.txt`
para "Ana Banana", em `self-study/subsets/`; o `./run self-study/subsets clean` apaga o `build/`, não esse
arquivo.

### Nativo

Nesta pasta:

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | `gcc` e `make` do gerenciador de pacotes; `valgrind` e `clang-format` para os testes | `make && echo "Ana Banana" \| build/subsets`, e `make test` |
| macOS | as Command Line Tools do Xcode (`xcode-select --install`) | `make && echo "Ana Banana" \| build/subsets` |
| Windows | WSL, com os requisitos do Linux | os comandos do Linux |

Os comandos foram conferidos no Linux, dentro do contêiner, e não no macOS nem no Windows.

### Exemplo

```text
$ echo "Gato" | build/subsets
4
Letters: { A G O T }
AGOT.txt
{ }
{A}
{G}
{AG}
{O}
{AO}
{GO}
{AGO}
{T}
{AT}
{GT}
{AGT}
{OT}
{AOT}
{GOT}
{AGOT}
```

A primeira linha é o tamanho da linha lida, a terceira o nome do arquivo gravado.

## Conceitos

- **O conjunto das partes.** Um conjunto de $n$ elementos tem $2^n$ subconjuntos, e cada um corresponde a um
  número de $n$ bits cujo bit $j$ diz se o elemento $j$ está nele. O programa conta de 1 a $2^n - 1$ e, para
  cada número, pega as letras cujos bits estão ligados; o conjunto vazio é impresso primeiro.
- **Um conjunto a partir de uma linha.** Um vetor de 26 marcas registra as letras que aparecem, maiúsculas ou
  minúsculas; escrever as letras marcadas em ordem dá o conjunto sem repetições.
- **Custo.** Tempo $\Theta(n \cdot 2^n)$, e uma saída do mesmo tamanho: as 26 letras dão 67108864 linhas.

A explicação completa, com um exemplo resolvido, está em
[subconjuntos, sequências e partilhas](../notes/subsets-sequences-and-shares.pt-BR.md#os-subconjuntos-de-um-conjunto-contados-em-binário).

## Testes

O `tests/run-tests.sh`, que o `make test` roda, compara com `tests/expected/`:

- `build`: a compilação com `gcc -std=gnu11 -Wall -Wextra -Wpedantic` não mostra aviso;
- `format`: o `subsets.c` segue o [.clang-format](../../.clang-format) do repositório;
- `memcheck`: sob o Memcheck, os subconjuntos de "Ana Banana" só leem memória que foi escrita;
- `long-line`: uma linha de 12000 letras fica dentro do buffer da linha, sob o AddressSanitizer;
- `all-letters`: as 26 letras e o nome do arquivo delas cabem nos seus buffers, sob o AddressSanitizer;
- `ana-banana`, `empty-line` e `gato`: para cada linha de `tests/cases/`, o que o programa imprime, o código
  de saída e o nome e o conteúdo do arquivo que ele grava, numa pasta vazia.

```sh
./run self-study/subsets test
```

Uma conferência que falha mostra a diferença entre o arquivo esperado e o que o programa imprimiu.

## Limitações

- Só contam as letras de A a Z: letras acentuadas, algarismos e espaços são pulados.
- A linha é lida até 11233 caracteres; o resto de uma linha mais longa é ignorado.
- Com $n$ letras o programa imprime $2^n$ linhas e as grava de novo no arquivo: para as 26 letras, 67108864
  linhas e cerca de 1,07 GB de cada vez.
- O arquivo é gravado na pasta onde o programa roda, e uma linha sem letra grava um arquivo chamado `.txt`.
- A função que lista os subconjuntos se chama `permutations`, embora liste subconjuntos.

## Referências

- KNUTH, D. E. The Art of Computer Programming, Volume 4A: Combinatorial Algorithms, Part 1. Addison-Wesley,
  2011.
- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. Elsevier,
  2012.

Onde e quando cada entrada foi conferida está nas
[referências de estudo por conta própria](../../docs/references/self-study.md).
