[English](README.md) · **Português**

# Técnicas avançadas de programação

Soluções em C++, e uma em Python, para problemas do URI Online Judge, hoje beecrowd, e do UVa Online Judge, em
doze listas sobre estruturas de dados, algoritmos gulosos, programação dinâmica, grafos, fluxos e teoria dos
números, e anotações de nove aulas. O README de cada lista diz o que os seus problemas pedem e como são
resolvidos; para os da lista 2 e para 1391, 1602 e 1634, o índice de técnicas dá a técnica.

| | |
|---|---|
| Área | Algoritmos e estruturas de dados |
| Linguagem e ferramentas | C++17 e Python 3; GCC, Make, clang-format, Valgrind e ruff |
| Roda em | `c-cpp` |

## Conteúdo

Cada arquivo tem no nome o seu juiz e o número do seu problema, como `uri_1215.cpp` ou `uva_10284.cpp`.

| Pasta | Assunto | Problemas resolvidos | Ainda não resolvidos |
|---|---|---|---|
| [lesson-01](lesson-01/) | uma fila de prioridade | 1633 | |
| [lesson-02](lesson-02/) | uma árvore de Fenwick (binary indexed tree) | 1804 | |
| [lesson-03](lesson-03/) a [lesson-08](lesson-08/) | anotações: árvores geradoras, caminhos mínimos, fluxos, programação dinâmica, vetores de sufixos, geometria | | |
| [lesson-09](lesson-09/) | fecho convexo | | 109, um rascunho |
| [list-01](list-01/) | ad hoc | 1107, 1266, 1467, 1578, 2066, 161, 573, 10284, 11221, 11498 | |
| [list-02](list-02/) | conjuntos e mapas | 1215, 1851, 1861, 2018 | |
| [list-03](list-03/) | árvores de Fenwick e união e busca | 1112, 1477, 1587, 1835, 1215 (na list-02), 2018 (na list-02) | |
| [list-04](list-04/) | backtracking, guloso, divisão e conquista | 1843, 183, 10026 | |
| [list-05](list-05/) | programação dinâmica | 1203, 1210, 1475, 1838, 2017, 10131 | |
| [list-06](list-06/) | BFS, DFS e Dijkstra | 1298, 1706, 1908, 1910, 1954, 1955, 10765 | |
| [list-07](list-07/) | grafos | 1174, 10147, 10369, 10600 | |
| [list-08](list-08/) | Dijkstra, Bellman-Ford, Floyd-Warshall | 1148, 1391, 1423, 1655, 1972 | |
| [list-09](list-09/) | Ford-Fulkerson, emparelhamento bipartido, fluxos | 11380 | 1362, 1447, 1490, 2014, 2914 |
| [list-10](list-10/) | | | 1323, 1474, 1580, 1687, 1839, 1475 |
| [list-11](list-11/) | | 1602, 1634 | 1356, 1904 |
| [list-12](list-12/) | | | 1127, 1284, 1406, 1491, 1859, 1904 |

- Um problema resolvido tem o seu arquivo na pasta da lista, e um problema de duas listas tem um arquivo só,
  em uma delas.
- Os arquivos dos problemas ainda não resolvidos são esboços: um `main` que devolve na hora, ou um arquivo que
  não compila. O Makefile tira estes últimos da compilação pelo nome, com o `uva_109.cpp`, um rascunho de
  fecho convexo que chama funções que não define.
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

- A tabela acima dá os problemas que ainda não foram resolvidos.
- As soluções leem a entrada como o problema a dá e não a conferem.
- As soluções com um `reference.py` não foram enviadas aos juízes. As saídas delas batem com a força bruta em
  entradas pequenas e com as regras do texto, o que não é o mesmo que serem aceitas. Onde um texto deixa uma
  regra em aberto, o README da lista diz que leitura a solução faz. As saídas gravadas das outras dizem o que
  elas imprimem hoje; não foram conferidas nos juízes.
