[English](README.md) · **Português**

# Soluções do URI Online Judge em C

Soluções em C para problemas do URI Online Judge, hoje beecrowd, escritas no treino para competições de
programação. Cada arquivo tem o número do seu problema no nome.

| | |
|---|---|
| Área | Programação competitiva |
| Linguagem e ferramentas | C11; GCC, Make, clang-format e Valgrind |
| Roda em | `c-cpp` |

## Organização

- `<problema>.c`: a solução; alguns nomes têm uma palavra depois do número (`1050DDD.c`, `1052Month.c`).
- `in/<problema>in<n>`: uma entrada para a solução, numerada a partir de 0.
- `out/<problema>out<n>`: a saída que a solução imprime para a entrada de mesmo número.
- `known-warnings.txt` e `known-memory-errors.txt`: arquivos que podem compilar com avisos, e problemas que
  podem falhar no Valgrind; as duas listas estão vazias.

## As soluções de 2016

| Problema | Nome | Linguagem | Entrada e saída gravadas | Observações |
|---|---|---|---|---|
| 1050 | DDD | C | sim | |
| 1052 | Month | C | sim | |
| 1059 | Even Numbers | C | sim (sem entrada) | |
| 1064 | Positives and Average | C | sim | |
| 1065 | Even Between Five Numbers | C | sim | |
| 1067 | Odd Numbers | C | sim | |
| 1078 | Multiplication Table | C | sim | |
| 1115 | S Sequence | C | sim (sem entrada) | o programa soma 1/1 + 1/2 + ... + 1/100; o número no nome do arquivo não foi conferido no juiz |
| 1145 | Logical Sequence 2 | C | sim | |
| 1150 | Exceeding Z | C | sim | |
| 1151 | Easy Fibonacci | C | sim | |
| 1153 | Simple Factorial | C | sim | imprime também cada fator antes do fatorial |
| 1165 | Prime Number | C | sim | |

Os nomes são os que estão nos comentários das soluções (e no nome dos arquivos de 1050 e 1052). Não foram
conferidos no site do juiz.

A pasta também tem as soluções posteriores 1024, 1234, 1235, 1238, 1239, 1241, 1272, 1437, 1930, 1987, 2242,
2252, 2766 e 2808, cada uma com pelo menos uma entrada e a saída gravada. `in/1120in0` e `in/2004in0` são
entradas de problemas que não têm solução nesta pasta.

O que uma solução imprime é o formato de saída que o problema pede, então as palavras impressas, como
`valores pares` ou `VALIDO`, ficam em português quando o problema é em português; os nomes no código
estão em inglês.

## Como rodar

`make` compila todas as soluções em `build/` com `-Wall -Wextra -Wpedantic` e para em qualquer aviso, e
`make test` também roda cada solução que tem saída gravada, compara o que ela imprime com essa saída e,
quando o Valgrind está instalado, a roda no Valgrind com a verificação de vazamentos.

Em container, na raiz do repositório:

```sh
./run competitive-programming/uri-online-judge/c test
```

Nativo, nesta pasta, com GCC (ou Clang) e Make instalados:

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | `gcc`, `make` e `valgrind` do gerenciador de pacotes | `make test` |
| macOS | Xcode Command Line Tools (`xcode-select --install`) e GNU coreutils, para o `timeout`; o Valgrind não roda nos macOS recentes, e o teste o pula quando ele falta | `make test` |
| Windows | WSL, com os requisitos do Linux | `make test` |

Uma solução com a sua entrada: `make build/1064 && build/1064 < in/1064in0`.

Os comandos nativos foram conferidos no Linux, dentro do container, e não no macOS nem no Windows.

## Limitações

- As saídas gravadas descrevem o que cada solução imprime hoje, inclusive as linhas a mais de 1153; não foram
  conferidas no juiz.
- A maior parte das soluções lê com `scanf` e não confere o que ele devolve, então uma entrada em outro
  formato que não o do problema dá resultados sem sentido.
