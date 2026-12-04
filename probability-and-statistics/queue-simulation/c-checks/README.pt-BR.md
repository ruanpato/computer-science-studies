[English](README.md) · **Português**

# A fila simulada ao lado do escalonador de CPU

Uma CPU com a sua fila de prontos é uma fila com um atendente. O simulador de escalonamento de
[operating-systems/cpu-scheduling](../../../operating-systems/cpu-scheduling/README.pt-BR.md), em C, e o laço de eventos da [pasta
acima](../README.pt-BR.md), em Python, recebem as mesmas cargas, e têm de concordar sobre quando cada processo começa, quando
termina e quanto espera.

| | |
|---|---|
| Área | [Probabilidade e estatística](../../README.pt-BR.md) |
| Linguagem e ferramentas | Python 3.12 ou mais novo, só com a biblioteca padrão; GCC, para o escalonador (C11) |
| Roda em | `c-cpp` |

É um trabalho à parte porque precisa de um compilador de C, e a imagem do trabalho em Python não tem nenhum.

## O que pede

- o escalonador, do jeito que ele é, e a fila simulada, sobre os mesmos arquivos;
- os mesmos tempos, processo por processo, e as mesmas médias;
- os mesmos arquivos recusados.

## Como rodar

### Num contêiner

Da raiz do repositório (veja o [guia de execução](../../../docs/running.pt-BR.md) para a primeira configuração):

```sh
./run probability-and-statistics/queue-simulation/c-checks test   # compila o escalonador e roda as 5 checagens
./run probability-and-statistics/queue-simulation/c-checks shell  # um shell na imagem c-cpp
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. Não há `run` nem `demo`: a interface é a da pasta acima.

### Nativamente

| Sistema | Requisitos | Comandos, a partir desta pasta |
|---|---|---|
| Linux | GCC e Python 3.12 ou mais novo | `sh run-checks.sh` |
| macOS | os mesmos, com o GCC do Homebrew no lugar de `gcc` | os mesmos |
| Windows | WSL, com os pacotes do Linux | os mesmos |

As checagens rodaram no contêiner, com GCC 14 e Python 3.13. Nada rodou nativamente.

### Exemplo

Depois de `test`, dentro do contêiner (`shell`), o escalonador imprime o que `python -m queueing workload ... --csv` imprime na
pasta acima:

```text
$ build/schedule run ../../../operating-systems/cpu-scheduling/workloads/office-microwave.txt --policy fcfs --csv
process,arrival,burst,priority,start,finish,waiting,turnaround,response
lasagna,0,7,3,0,7,0,7,0
noodles,2,4,2,7,11,5,9,5
coffee,4,1,1,11,12,7,8,7
popcorn,5,4,2,12,16,7,11,7
fish,6,3,4,16,19,10,13,10
```

## Conceitos

- **A mesma fila.** Os processos são os clientes, as rajadas são os tempos de atendimento, e `fcfs` é a ordem da fila. Processos
  que chegam juntos são atendidos na ordem do arquivo.
- **Duas maneiras de contar.** O escalonador soma as esperas dos processos e divide pelo tempo. A fila simulada conta o tempo com
  cada número de clientes dentro. A lei de Little diz que os resultados são iguais.
- **Números inteiros.** Os tempos são inteiros, então a comparação não tem tolerância, e muitos eventos dividem um instante.

O texto dos dois trabalhos é [Filas e simulação de eventos discretos](../../notes/queueing.pt-BR.md).

## Testes

`run-checks.sh` roda cinco checagens:

- `build`: o escalonador compila com `-Wall -Wextra -Wpedantic -Werror`;
- `saved`: os arquivos de `../tests/cpu-scheduling`, que os testes em Python leem, são o que o escalonador imprime agora, para as
  suas quatro amostras e para uma carga de 40 processos que o `generate` dele faz;
- `random`: 300 cargas de 1 a 120 processos têm os mesmos tempos nos dois programas, até o último byte. Nelas, 4.129 chegadas
  estão no mesmo instante de outra;
- `summary`: o uso da CPU e o tamanho médio da fila de prontos, com as duas casas decimais que o escalonador imprime;
- `wrong`: treze arquivos errados são recusados pelos dois, e onde o escalonador diz uma linha, a fila diz a mesma.

Quando a saída do escalonador mudar, `sh run-checks.sh --record` grava de novo os arquivos guardados.

```sh
./run probability-and-statistics/queue-simulation/c-checks test
```

## Limitações

- Só a `fcfs` é comparada. A fila simulada não tem outra ordem.
- O escalonador tem uma CPU, então as filas com mais atendentes são conferidas na pasta acima, contra outro algoritmo.
- As trocas de contexto não custam nada, como no escalonador.

## Referências

As referências são as da [pasta acima](../README.pt-BR.md#referências).
