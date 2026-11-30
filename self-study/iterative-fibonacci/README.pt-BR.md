[English](README.md) · **Português**

# Fibonacci iterativo

Um script em Python que lê uma contagem $n$ e imprime os $n$ primeiros números de Fibonacci numa linha. Ele
monta a sequência numa lista, cada número novo a soma dos dois últimos, e mostra como a iteração evita o
trabalho repetido da definição recursiva.

| | |
|---|---|
| Área | [Estudo por conta própria](../README.pt-BR.md) |
| Linguagem e ferramentas | Python 3, ruff |
| Roda em | `python` |

## O que pede

Imprimir o começo da sequência de Fibonacci, $0, 1, 1, 2, 3, 5, \dots$, em que cada número depois dos dois
primeiros é a soma dos dois anteriores.

- ler um inteiro $n$ da entrada padrão;
- imprimir os $n$ primeiros números da sequência, separados por espaços.

## Como rodar

### Em container

Na raiz do repositório (o [guia de execução](../../docs/running.pt-BR.md) explica a preparação da primeira vez):

```sh
./run self-study/iterative-fibonacci test             # confere o formato, o lint e seis contagens
echo 10 | ./run self-study/iterative-fibonacci run    # imprime os dez primeiros números
./run self-study/iterative-fibonacci shell            # abre um terminal na imagem python
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos.

### Nativo

Nesta pasta:

| Sistema | Requisitos | Rodar |
|---|---|---|
| Linux | Python 3 do gerenciador de pacotes; `ruff` para os testes | `echo 10 \| python3 iterative_fibonacci.py`, e `sh tests/run-tests.sh` |
| macOS | Python 3 do [python.org](https://www.python.org/downloads/) ou do Homebrew | `echo 10 \| python3 iterative_fibonacci.py` |
| Windows | Python 3 do [python.org](https://www.python.org/downloads/) | `echo 10 \| py iterative_fibonacci.py` |

O script usa só a biblioteca padrão. Os testes chamam o interpretador como `python`. Os comandos foram
conferidos no Linux, dentro do contêiner, e não no macOS nem no Windows.

### Exemplo

```text
$ echo 10 | python3 iterative_fibonacci.py
0 1 1 2 3 5 8 13 21 34
```

## Conceitos

- **A recorrência.** $F_0 = 0$, $F_1 = 1$ e $F_n = F_{n-1} + F_{n-2}$. Seguida ao pé da letra por uma função
  recursiva, ela calcula os mesmos números muitas vezes, e o número de chamadas cresce como $\varphi^n$.
- **Iteração.** O script guarda numa lista os números que já tem e acrescenta a soma dos dois últimos até a
  lista ter $n$ números: $n - 2$ somas e memória $\Theta(n)$.

A explicação completa, com a árvore de chamadas e um exemplo resolvido, está em
[subconjuntos, sequências e partilhas](../notes/subsets-sequences-and-shares.pt-BR.md#uma-sequência-definida-por-uma-recorrência).

## Testes

O `tests/run-tests.sh` compara com `tests/expected/`:

- `format` e `lint`: o script segue o `ruff format` e passa no `ruff check` com as configurações do
  [ruff.toml](ruff.toml);
- `count-0`, `count-1`, `count-2`, `count-10`, `count-20` e `count-minus-3`: para cada contagem de
  `tests/cases/`, os números impressos e o código de saída. Cada linha aparece com um `|` no fim, para que o
  espaço depois do último número fique visível, e uma última linha diz que a saída não termina com quebra de
  linha.

```sh
./run self-study/iterative-fibonacci test
```

Uma conferência que falha mostra a diferença entre o arquivo esperado e o que o script imprimiu.

## Limitações

- Uma contagem de 0 ou menos não imprime nada, e uma contagem de 1 imprime só `0`.
- A linha termina com um espaço e sem quebra de linha.
- Uma entrada que não é um inteiro para o script com um `ValueError`.
- A sequência inteira fica na memória, embora só os dois últimos números sejam necessários para continuar.

## Referências

- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. Elsevier,
  2012.

Onde e quando ela foi conferida está nas
[referências de estudo por conta própria](../../docs/references/self-study.md).
