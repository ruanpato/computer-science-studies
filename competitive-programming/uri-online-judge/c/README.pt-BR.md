[English](README.md) · **Português**

# Soluções do URI Online Judge em C

Soluções em C para problemas do URI Online Judge, hoje beecrowd, escritas no treino para competições de
programação. Cada arquivo tem o número do seu problema no nome.

| | |
|---|---|
| Área | Programação competitiva |
| Linguagem e ferramentas | C (GNU C11), GCC e Make |
| Roda em | `c-cpp` |

## Organização

- `<problema>.c`: a solução; alguns nomes têm uma palavra depois do número (`1050DDD.c`, `1052Month.c`).
- `in/<problema>in<n>`: uma entrada para a solução, numerada a partir de 0.
- `out/<problema>out<n>`: a saída que a solução imprime para a entrada de mesmo número.

## As soluções de 2016

| Problema | Nome | Linguagem | Entrada e saída gravadas | Observações |
|---|---|---|---|---|
| 1050 | DDD | C | sim | |
| 1052 | Month | C | sim | |
| 1059 | Even Numbers | C | sim (sem entrada) | |
| 1064 | Positives and Average | C | sim | |
| 1065 | Even Between Five Numbers | C | só a entrada | o contador começa sem valor, então a contagem sai errada |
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
2252, 2766 e 2808; há entradas para algumas delas em `in/`.

## Como rodar

`make` compila todas as soluções em `build/`, com os avisos ligados, e `make test` também roda cada solução
que tem saída gravada e compara o que ela imprime com essa saída.

Em container, na raiz do repositório:

```sh
./run competitive-programming/uri-online-judge/c test
```

Nativo, nesta pasta, com GCC (ou Clang) e Make instalados:

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | `gcc` e `make` do gerenciador de pacotes | `make test` |
| macOS | Xcode Command Line Tools (`xcode-select --install`) | `make test` |
| Windows | WSL, com os requisitos do Linux | `make test` |

Uma solução com a sua entrada: `make build/1064 && build/1064 < in/1064in0`.

Os comandos nativos foram conferidos no Linux, dentro do container, e não no macOS nem no Windows.

## Limitações

- As saídas gravadas descrevem o que cada solução imprime hoje, inclusive as linhas a mais de 1153; não foram
  conferidas no juiz.
- 1065 não tem saída gravada, porque o que ela imprime depende de uma variável que nunca recebe valor.
- Várias das soluções posteriores compilam com avisos do compilador.
