[English](README.md) · **Português**

# Técnicas avançadas de programação

Soluções em C++, e uma em Python, para problemas do URI Online Judge e do UVa Online Judge, em doze listas
sobre estruturas de dados, algoritmos gulosos, grafos, fluxos e teoria dos números, e anotações de nove
aulas. A maior parte dos arquivos das listas são esboços que nunca foram preenchidos; doze soluções resolvem
o seu problema.

| | |
|---|---|
| Área | Algoritmos e estruturas de dados |
| Linguagem e ferramentas | C++17 e Python 3; GCC, Make, clang-format, Valgrind e ruff |
| Roda em | `c-cpp` |

## Conteúdo

Cada arquivo tem no nome o seu juiz e o número do seu problema, como `uri_1215.cpp` ou `uva_10284.cpp`.

| Pasta | Assunto | Soluções | Esboços | Não compilam |
|---|---|---|---|---|
| [lesson-01](lesson-01/) | uma fila de prioridade | `uri_1633.cpp`, `uri_1633_stdio.cpp` | | |
| [lesson-02](lesson-02/) | uma árvore de Fenwick (binary indexed tree) | `uri_1804.cpp` | | |
| [lesson-03](lesson-03/) a [lesson-08](lesson-08/) | anotações: árvores geradoras, caminhos mínimos, fluxos, programação dinâmica, vetores de sufixos, geometria | | | |
| [lesson-09](lesson-09/) | fecho convexo | | | `uva_109.cpp` |
| [list-01](list-01/) | ad hoc | | os dez | |
| [list-02](list-02/) | conjuntos e mapas | `uri_1215.cpp`, `uri_1851.cpp`, `uri_1861_one_map.cpp`, `uri_1861_two_maps.cpp`, `uri_2018.py` | | |
| [list-03](list-03/) | árvores de Fenwick e união e busca | | os cinco | |
| [list-04](list-04/) | backtracking, guloso, divisão e conquista | | os três | |
| [list-05](list-05/), [list-06](list-06/) | programação dinâmica; BFS, DFS e Dijkstra | | | |
| [list-07](list-07/) | grafos | | | os quatro |
| [list-08](list-08/) | Dijkstra, Bellman-Ford, Floyd-Warshall | `uri_1391.cpp` | | os outros quatro |
| [list-09](list-09/) | Ford-Fulkerson, emparelhamento bipartido, fluxos | | | os cinco |
| [list-10](list-10/) | | | os cinco | |
| [list-11](list-11/) | | `uri_1602_bitset.cpp`, `uri_1602_bool_array.cpp`, `uri_1634.cpp` | `uri_1356.cpp`, `uri_1904.cpp` | |
| [list-12](list-12/) | | | `uri_1127.cpp`, `uri_1284.cpp`, `uri_1491.cpp`, `uri_1904.cpp` | `uri_1406.cpp`, `uri_1859.cpp` |

- **Soluções** resolvem o seu problema e têm casos de teste.
- **Esboços** são um `main` que devolve na hora, mantidos como foram escritos.
- **Não compilam**: os esboços das listas 7 a 9, que não têm `main` ou começam com `int int main()`, os dois
  arquivos vazios da lista 12, e o `uva_109.cpp`, um rascunho de fecho convexo que chama funções que não
  define. O Makefile os deixa de fora da compilação pelo nome.
- Três pastas têm duas versões de um problema: `uri_1633` e `uri_1633_stdio` incluem os cabeçalhos do C++ ou
  os do C, `uri_1861_two_maps` e `uri_1861_one_map` contam com dois mapas ou com um, e `uri_1602_bitset` e
  `uri_1602_bool_array` fazem o crivo com um `bitset` ou com um vetor de `bool`.

O que uma solução imprime é o formato de saída que o problema pede, então as palavras impressas ficam em
português quando o problema é em português; os nomes no código estão em inglês.

O [índice de técnicas](../../competitive-programming/techniques/README.pt-BR.md) lista as soluções, os
esboços e os rascunhos destas listas e aulas por técnica, com os dos trabalhos do URI Online Judge.

## Como rodar

A pasta é um trabalho só. O `make` compila todos os arquivos que compilam em `build/` com
`-Wall -Wextra -Wpedantic` e para em qualquer aviso, e o `make test` roda os testes abaixo.

Em container, na raiz do repositório:

```sh
./run algorithms-and-data-structures/advanced-programming-techniques test
```

Uma solução com a sua entrada, nesta pasta:
`make build/list-02/uri_1215 && build/list-02/uri_1215 < tests/list-02/uri_1215.cpp/case-1.in`.

Nativo, nesta pasta:

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | `g++`, `make`, `python3` e `valgrind` do gerenciador de pacotes | `make test` |
| macOS | Xcode Command Line Tools (`xcode-select --install`), Python 3 e GNU coreutils, para o `timeout`; o Valgrind não roda nos macOS recentes, e o teste o pula quando ele falta | `make test` |
| Windows | WSL, com os requisitos do Linux | `make test` |

Os comandos nativos foram conferidos no Linux, dentro do container, e não no macOS nem no Windows.

## Testes

O teste tem duas partes. O [run-tests.sh](run-tests.sh) roda cada solução com cada entrada de
`tests/<arquivo>/` e compara o que ela imprime com a saída gravada ao lado; uma solução em C++ roda a partir
de `build/` e também no Valgrind com a verificação de vazamentos, e a em Python com o `python3`. Cada solução
tem um caso ou mais, e as duas versões de 1633, 1861 e 1602 têm os mesmos. O `case-3` do 1215 tem uma palavra
de 264 letras e uma placa de 215 caracteres com hífens. `tests/known-warnings.txt` e
`tests/known-memory-errors.txt` estão vazios.

O [tests/stress.py](tests/stress.py) compara soluções com força bruta. Uma solução entra quando existe
`tests/<arquivo>/reference.py`: esse módulo acha a saída certa tentando tudo ou seguindo as regras do problema
passo a passo, e sorteia entradas pequenas. O script confere com ele as saídas gravadas e depois roda a
solução em 60 entradas sorteadas, sempre as mesmas para uma semente. Ele para na primeira diferença e mostra a
entrada. `--seed` e `--runs` escolhem outras entradas e mais entradas, e `--time` mede o tempo da maior
entrada dos problemas em que o tempo é apertado:

```sh
python3 tests/stress.py --seed 7 --runs 1000
python3 tests/stress.py --time
```

O que um caso imprime vai para uma pasta temporária criada pelo `mktemp`, e só a comparação lê esse
arquivo. Cada caso pode rodar por `CASE_TIMEOUT` segundos, 60 por padrão, e pelo dobro disso no Valgrind. Um
caso que passa do limite falha e roda mais uma vez, e a linha dele diz como foi a segunda execução. Com
`CASE_TIMEOUT=1` e, no lugar do `uri_1215`, um script que dorme na primeira vez que roda, e depois um que
sempre dorme:

```text
FAILED  list-02/uri_1215.cpp/case-1 (ran past the limit of 1 s; a second run took 0.11 s: the machine stalled; run the test again or raise CASE_TIMEOUT)
FAILED  list-02/uri_1215.cpp/case-2 (ran past the limit of 1 s; a second run also passed it: the program does not end)
```

Um caso que leva mais de um quarto do limite mostra o tempo, e a última linha diz qual foi o caso mais lento
a passar; no container, ele leva menos de um segundo. O `./run` não repassa o `CASE_TIMEOUT` para o
container, então defina-o num shell da imagem:

```sh
./run algorithms-and-data-structures/advanced-programming-techniques shell
CASE_TIMEOUT=120 make test
```

O `uri_2018.py` passa no `ruff check` e no `ruff format --check`, que rodam na imagem `python`; o teste deste
trabalho não os roda, porque roda na `c-cpp`.

## Limitações

- A maior parte dos problemas das listas só tem um esboço, e as listas 5 e 6 não têm código.
- As soluções leem a entrada como o problema a dá e não a conferem.
- As saídas gravadas descrevem o que cada solução imprime hoje; não foram conferidas nos juízes.
