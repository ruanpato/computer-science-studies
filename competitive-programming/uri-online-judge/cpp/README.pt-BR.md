[English](README.md) · **Português**

# Soluções do URI Online Judge em C++

Soluções em C++ para problemas do URI Online Judge, hoje beecrowd, escritas no treino para competições de
programação. Cada arquivo tem o número do seu problema no nome.

| | |
|---|---|
| Área | Programação competitiva |
| Linguagem e ferramentas | C++17; GCC, Make, clang-format e Valgrind |
| Roda em | `c-cpp` |

## Organização

- `<problema>.cpp`: a solução.
- `in/<problema>in<n>`: uma entrada para a solução, numerada a partir de 0.
- `out/<problema>out<n>`: a saída que a solução imprime para a entrada de mesmo número.
- `known-warnings.txt` e `known-memory-errors.txt`: arquivos que podem compilar com avisos, e problemas que
  podem falhar no Valgrind.

## As soluções

| Problema | Nome | Entradas | Saídas gravadas | Observações |
|---|---|---|---|---|
| 1001 | Extremely Basic | 3 | 3 |  |
| 1002 | Area of a circle | 3 | 3 |  |
| 1003 | Simple Sum | 3 | 3 |  |
| 1004 | Simple product | 3 | 3 |  |
| 1005 | Average 1 | 3 | 3 |  |
| 1006 | Average 2 | 3 | 3 |  |
| 1007 | Difference | 3 | 3 |  |
| 1008 | Salary | 3 | 3 |  |
| 1009 | Salary with bonus | 3 | 3 |  |
| 1010 | Simple calculate | 3 | 3 |  |
| 1011 | Sphere | 3 | 3 |  |
| 1012 | Area | 2 | 2 |  |
| 1013 | The greatest | 2 | 2 |  |
| 1014 | Consumption | 3 | 3 |  |
| 1015 | Distance between two points | 3 | 3 |  |
| 1016 | Distance | 3 | 3 |  |
| 1017 | Fuel spent | 3 | 3 |  |
| 1018 | Banknotes | 3 | 3 |  |
| 1019 | Time conversion | 3 | 3 |  |
| 1020 | Age in days | 3 | 3 |  |
| 1021 | Banknotes and coins | 3 | 3 |  |
| 1022 | TDA Rational | 1 | 0 | lê o operador num int e imprime um que nunca recebe valor; nenhuma saída é gravada |

Os nomes são os que estão nos comentários das soluções. Não foram conferidos no site do juiz. O que uma
solução imprime é o formato de saída que o problema pede, então as palavras impressas ficam em português
quando o problema é em português; os nomes no código estão em inglês.

Soluções inacabadas, mantidas como foram escritas: 1022.

## Como rodar

`make` compila todas as soluções em `build/` com os avisos ligados e para em qualquer aviso, e `make test`
também roda cada solução que tem saída gravada e compara o que ela imprime com essa saída e, quando o Valgrind
está instalado, a roda no Valgrind com a verificação de vazamentos.

Em container, na raiz do repositório:

```sh
./run competitive-programming/uri-online-judge/cpp test
```

Nativo, nesta pasta:

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | `g++`, `make` e `valgrind` do gerenciador de pacotes | `make test` |
| macOS | Xcode Command Line Tools (`xcode-select --install`) e GNU coreutils, para o `timeout`; o Valgrind não roda nos macOS recentes, e o teste o pula quando ele falta | `make test` |
| Windows | WSL, com os requisitos do Linux | `make test` |

Uma solução com a sua entrada: `make build/1001 && build/1001 < in/1001in0`.

Os comandos nativos foram conferidos no Linux, dentro do container, e não no macOS nem no Windows.

## Limitações

- As saídas gravadas descrevem o que cada solução imprime hoje; não foram conferidas no juiz.
- As soluções leem a entrada como o problema a dá e não a conferem, então uma entrada em outro formato dá
  resultados sem sentido.
