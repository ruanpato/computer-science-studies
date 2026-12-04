[English](README.md) · **Português**

# Média iterativa

Um vetor com as duas pontas fixas em 0 e 1, cujas casas internas são trocadas, de novo e de novo, pela média
das duas vizinhas, até os valores assentarem numa reta de 0 a 1. O vetor é dividido entre threads, e uma
barreira mantém todas as threads na mesma iteração.

| | |
|---|---|
| Área | [Sistemas operacionais](../README.pt-BR.md) |
| Linguagem e ferramentas | C (GNU C11), threads e barreiras POSIX, GCC, Make, Valgrind (Memcheck), clang-format |
| Roda em | `c-cpp` |

## O que pede

O vetor tem $n$ casas internas, que começam em 0, e duas pontas fixas: a casa $0$ vale 0 e a casa $n + 1$
vale 1. Cada iteração calcula, para toda casa interna,

$$
x_j^{(k+1)} = \frac{x_{j-1}^{(k)} + x_{j+1}^{(k)}}{2}, \qquad 1 \le j \le n
$$

a partir dos valores da iteração anterior, nunca de valores já atualizados nesta. O trabalho é dividido
entre $t$ threads, e cada uma fica com uma fatia de casas seguidas.

- o número de casas, de threads e de iterações vem da linha de comando;
- cada thread atualiza a sua fatia, e nenhuma começa uma iteração antes de todas terminarem a anterior;
- o programa imprime as $n + 2$ casas, pontas incluídas, depois da última iteração.

## Como rodar

### Em contêiner

Da raiz do repositório (veja o [guia de execução](../../docs/running.pt-BR.md) para a primeira configuração):

```sh
./run operating-systems/iterative-averaging test          # compila, confere o formato e roda as conferências
./run operating-systems/iterative-averaging run 10 4 1000 # 10 casas, 4 threads e 1000 iterações
./run operating-systems/iterative-averaging shell         # abre um shell na imagem c-cpp
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos.

### Nativamente

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | `gcc` e `make` do gerenciador de pacotes; `valgrind` e `clang-format` para os testes | `make && build/iterative_averaging 10 4 1000`, e `make test` |
| macOS | as ferramentas de linha de comando do Xcode | não deve compilar: o macOS não implementa as barreiras POSIX (`pthread_barrier_t`) |
| Windows | WSL, com os requisitos do Linux | os comandos do Linux |

Os comandos foram conferidos no Linux, dentro do contêiner, e não no macOS nem no Windows.

### Exemplo

Cinco casas e duas threads, depois de três iterações, e dez casas depois de mil:

```text
$ build/iterative_averaging 5 2 3
0.000000 , 0.000000 , 0.000000 , 0.125000 , 0.250000 , 0.625000 , 1.000000 ,
$ build/iterative_averaging 10 4 1000
0.000000 , 0.090909 , 0.181818 , 0.272727 , 0.363636 , 0.454545 , 0.545455 , 0.636364 , 0.727273 , 0.818182 , 0.909091 , 1.000000 ,
```

Depois de iterações suficientes a casa $j$ vale $j / (n + 1)$: aqui $1/11 \approx 0{,}090909$,
$2/11 \approx 0{,}181818$ e assim por diante.

## Conceitos

- **Dois vetores.** Cada iteração lê um vetor e escreve no outro, e os dois trocam de papel na seguinte,
  então uma casa nunca é calculada a partir de uma vizinha já atualizada na mesma iteração.
- **Barreira.** O `pthread_barrier_wait` bloqueia cada thread até um número fixo de threads tê-lo chamado e
  então libera todas. A barreira daqui conta as threads que calculam mais o `main`, então nenhuma thread lê
  a fatia vizinha antes de a dona dela terminar de escrevê-la.
- **Fatias.** Com $n$ casas e $t$ threads cada fatia tem $\lceil n / t \rceil$ casas, a última talvez menos;
  quando $t$ não divide $n$ direito, são criadas menos threads do que foram pedidas.

A explicação completa, com um diagrama das iterações, está em
[sincronizar threads](../notes/synchronisation.pt-BR.md#barreiras).
[Programas paralelos e o ganho deles](../../distributed-systems/parallel-speedup/README.pt-BR.md) reparte o trabalho em fatias
com OpenMP e com MPI, e mede o que mais threads trazem.

## Testes

O `tests/run-tests.sh`, que o `make test` roda, compara com `tests/expected/`:

- `build-iterative_averaging`: a compilação com `gcc -std=gnu11 -Wall -Wextra -Wpedantic` não imprime nenhum
  aviso;
- `format`: o arquivo segue o `.clang-format` do repositório;
- `averaging-one-iteration` e `averaging-two-iterations`: duas casas e uma thread, depois de uma e de duas
  iterações, o que mostra se o resultado sai do vetor certo;
- `averaging-ten-cells`: dez casas e quatro threads depois de mil iterações, a reta acima;
- `averaging-missing-arguments`: a mensagem para menos de três argumentos;
- `averaging-memcheck`: uma iteração no Memcheck, o detector de erros de memória do Valgrind, que não pode
  achar nenhuma leitura de valor não inicializado.

```sh
./run operating-systems/iterative-averaging test
```

Uma conferência que falha imprime a diferença entre o arquivo esperado e o que o programa imprimiu.

## Limitações

- Os argumentos não são conferidos: com zero threads o programa para com uma falha de segmentação.
- O `main` não espera as threads, que terminam depois da última barreira.
- Os vetores ficam na pilha, então o tamanho deles é limitado pela pilha do processo.
- Com menos de três argumentos ele imprime "missing arguments" e termina com código de saída 0.

## Referências

- SILBERSCHATZ, A.; GALVIN, P. B.; GAGNE, G. Fundamentos de sistemas operacionais. 8. ed. LTC, 2010.
- OLIVEIRA, R. S.; CARISSIMI, A. S.; TOSCANI, S. S. Sistemas operacionais. 4. ed. Bookman, 2010.
- TANENBAUM, A. S. Sistemas operacionais modernos. 3. ed. Prentice-Hall do Brasil, 2010.
- TANENBAUM, A. S.; WOODHULL, A. S. Sistemas operacionais: projeto e implementação. 3. ed. Bookman, 2008.
- The Open Group Base Specifications Issue 8 (IEEE Std 1003.1-2024), for each POSIX call.

Onde e quando cada entrada foi conferida está nas
[referências de sistemas operacionais](../../docs/references/operating-systems.md).
