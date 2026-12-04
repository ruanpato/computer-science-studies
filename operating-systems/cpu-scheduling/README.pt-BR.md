[English](README.md) · **Português**

# Simulador de escalonamento da CPU

Um simulador de como um sistema operacional divide uma CPU entre processos. Ele lê uma carga com a chegada, a rajada
e a prioridade de cada processo, escalona com a política escolhida na linha de comando, desenha o gráfico de Gantt no
terminal e informa os tempos de espera, de retorno e de resposta. Também roda todas as políticas sobre a mesma carga e
as compara numa tabela.

| | |
|---|---|
| Área | [Sistemas operacionais](../README.pt-BR.md) |
| Linguagem e ferramentas | C (C11), GCC, Make, AddressSanitizer, clang-format |
| Roda em | `c-cpp` |

## O que pede

Simular as políticas clássicas de escalonamento sobre cargas lidas de um arquivo:

- um arquivo de carga com o instante de chegada, a duração da rajada e a prioridade de cada processo;
- por ordem de chegada; o menor primeiro, sem e com preempção; prioridade; e round-robin com quantum configurável;
- o gráfico de Gantt de cada execução, no terminal;
- os tempos de espera, de retorno e de resposta de cada processo, e as médias;
- uma comparação de todas as políticas sobre a mesma carga, numa tabela.

## Conteúdo

| Arquivo | O que contém |
|---|---|
| [workload.h](workload.h), [workload.c](workload.c) | lê, gera e escreve cargas |
| [scheduler.h](scheduler.h), [scheduler.c](scheduler.c) | a tabela de políticas, o laço da simulação e as medidas |
| [report.h](report.h), [report.c](report.c) | o gráfico de Gantt, as tabelas e o relato de cada instante |
| [main.c](main.c) | a linha de comando |
| [seeded_random.h](seeded_random.h), [seeded_random.c](seeded_random.c) | números aleatórios que só dependem da semente |
| [support.h](support.h), [support.c](support.c) | memória, números lidos com um intervalo, e cores |
| [workloads/](workloads/) | quatro cargas de exemplo, cada uma com um comentário sobre o que mostra |
| [tests/](tests/) | testes de unidade, um segundo simulador para comparar, e sessões com as saídas esperadas |
| [demo.sh](demo.sh) | a sessão roteirizada do `./run ... demo` |

## Como rodar

### Em container

Na raiz do repositório (veja o [guia de execução](../../docs/running.pt-BR.md) para a primeira configuração):

```sh
./run operating-systems/cpu-scheduling test     # compila, confere o formato, roda os testes de unidade e as sessões
./run operating-systems/cpu-scheduling run run workloads/office-microwave.txt --policy rr --quantum 2
./run operating-systems/cpu-scheduling run compare workloads/office-microwave.txt
./run operating-systems/cpu-scheduling demo     # uma sessão roteirizada, sem entrada
./run operating-systems/cpu-scheduling shell    # um shell onde build/schedule roda
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos. O `./run <pasta> run` inicia `build/schedule` e
acrescenta os próprios argumentos, daí os dois `run` acima; os caminhos são relativos a esta pasta.

### Nativo

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | `gcc` e `make`; `clang-format` e `script` (util-linux) para os testes | `make && build/schedule help`, e `make test` |
| macOS | as ferramentas de linha de comando do Xcode | `make && build/schedule help` |
| Windows | WSL, com os requisitos do Linux | os comandos do Linux |

Os comandos foram conferidos no Linux, dentro do contêiner, e não no macOS nem no Windows. Não se espera que o
`make test` passe no macOS, cujo `script` recebe outras opções.

### Comandos

| Comando | O que faz |
|---|---|
| `run CARGA` | escalona com uma política e imprime o gráfico de Gantt, a sequência, os tempos de cada processo e um resumo da CPU |
| `compare CARGA` | todas as políticas sobre a mesma carga, com o melhor valor de cada coluna marcado |
| `quanta CARGA` | round-robin com quantum 1, 2, 4 e assim por diante até a rajada mais longa, ao lado da FCFS |
| `generate` | escreve uma carga aleatória na saída padrão |
| `help` | os comandos, as políticas e as opções |

`CARGA` é um arquivo, ou `-` para a entrada padrão.

| Opção | Comandos | Significado | Padrão |
|---|---|---|---|
| `--policy NOME` | `run` | `fcfs`, `sjf`, `srtf`, `priority`, `priority-preemptive`, `rr` ou `multilevel` | `fcfs` |
| `--quantum N` | `run`, `compare` | o quantum de `rr` e de `multilevel` | 4 |
| `--ageing N` | `run`, `compare` | quanto um processo espera até `multilevel` o subir uma fila | 10 |
| `--explain` | `run` | o que acontece em cada instante, com a fila de prontos | desligado |
| `--csv` | `run` | só os tempos de cada processo, como valores separados por vírgula | desligado |
| `--width N` | `run` | as colunas do gráfico | 72 |
| `--seed N`, `--count N` | `generate` | a semente e o número de processos | 1, 8 |
| `--mean-gap N`, `--mean-burst N` | `generate` | o tempo médio entre chegadas e a rajada média | 4, 5 |
| `--priorities N` | `generate` | as prioridades vão de 1 a N | 3 |
| `--no-color` | todos | sem cores; a variável `NO_COLOR` faz o mesmo | cores num terminal |

### Exemplo

```text
$ build/schedule run workloads/office-microwave.txt --policy rr --quantum 2
Workload: workloads/office-microwave.txt, 5 processes
Policy: round-robin (rr, quantum 2)

Gantt chart (# running, . waiting; 3 columns per unit of time)
         0     2     4     6     8     10    12    14    16    18
         |-----|-----|-----|-----|-----|-----|-----|-----|-----|--
lasagna  ######......######.....................######.........###
noodles        ######.........######
coffee               ......###
popcorn                 ............######............######
fish                       ...............######............###

Sequence (the numbers are the instants of the changes)
  0 [lasagna] 2 [noodles] 4 [lasagna] 6 [coffee] 7 [noodles] 9
  [popcorn] 11 [fish] 13 [lasagna] 15 [popcorn] 17 [fish] 18
  [lasagna] 19

Processes
process  arrival  burst  priority  start  finish  waiting  turnaround  response
lasagna        0      7         3      0      19       12          19         0
noodles        2      4         2      2       9        3           7         0
coffee         4      1         1      6       7        2           3         2
popcorn        5      4         2      9      17        8          12         4
fish           6      3         4     11      18        9          12         5
average                                              6.80       10.60      2.20

CPU
busy for 100.00 % of the 19 units of time, with 10 context switches
0.2632 processes finished per unit of time; 1.79 in the ready queue on average
```

```text
$ build/schedule compare workloads/office-microwave.txt --quantum 2 --ageing 4
Workload: workloads/office-microwave.txt, 5 processes

policy                                waiting     turnaround       response   longest wait       switches
fcfs                                     5.80           9.60           5.80             10*             4*
sjf                                      4.80           8.60           4.80             10*             4*
srtf                                     3.80*          7.60*          1.20*            12              6
priority                                 5.20           9.00           5.20             10*             4*
priority-preemptive                      4.40           8.20           2.40             10*             6
rr, quantum 2                            6.80          10.60           2.20             12             10
multilevel, quantum 2, ageing 4          5.20           9.00           1.80             11              9

Averages of the waiting, turnaround and response times; * marks the smallest of a column.
```

## O arquivo de carga

Um processo por linha, com os campos separados por espaços ou tabulações:

```text
# name     arrival  burst  priority
lasagna          0      7         3
noodles          2      4         2
coffee           4      1
```

| Campo | O que é |
|---|---|
| nome | até 15 letras, dígitos, `-`, `_` ou `.`, diferente em cada linha |
| chegada | o instante em que o processo entra na fila de prontos, de 0 a 1.000.000.000 |
| rajada | quanto ele precisa da CPU, pelo menos 1; as rajadas de um arquivo somam no máximo 10.000.000 |
| prioridade | de 0, a mais urgente, a 99; opcional, e 0 quando falta |

- Os tempos são números inteiros de uma unidade que o arquivo escolhe: um milissegundo, um minuto. O simulador só os
  soma e compara.
- `#` começa um comentário, que vai até o fim da linha, e linhas vazias são puladas. As linhas podem terminar com LF
  ou CRLF. Um arquivo tem de 1 a 10.000 processos.
- As linhas podem vir em qualquer ordem. A ordem só importa entre processos que chegam no mesmo instante.

O mesmo arquivo descreve uma fila com um atendente: os clientes são os processos, os tempos de atendimento são as
rajadas, e `fcfs` é a ordem da fila. A [simulação de filas](../../probability-and-statistics/queue-simulation/README.pt-BR.md)
de probabilidade e estatística lê esses arquivos e
[se compara](../../probability-and-statistics/queue-simulation/c-checks/README.pt-BR.md) com este programa:
`run --csv` imprime quando cada processo começou e terminou e quanto esperou, e o resumo da CPU dá
a utilização e o tamanho médio da fila, do instante 0 ao fim do último processo. O `generate` sorteia os tempos entre
chegadas e as rajadas de distribuições geométricas, a contrapartida das exponenciais quando o tempo é contado em
unidades inteiras: um intervalo de 0 ou mais, com média `--mean-gap`, e uma rajada de 1 ou mais, com média
`--mean-burst`. A razão entre a segunda e o primeiro é a carga da CPU.

## Conceitos

### As políticas e o que cada uma custa

| Política | Quem roda em seguida | No que é boa | O que custa |
|---|---|---|---|
| `fcfs`, por ordem de chegada | quem chegou primeiro, até o fim | simplicidade; ninguém é passado para trás | um processo longo segura todos os curtos atrás dele, o efeito comboio |
| `sjf`, o menor primeiro | a menor rajada, até o fim | a menor espera média quando todos chegam juntos | precisa conhecer as rajadas; processos longos podem morrer de fome |
| `srtf`, o menor tempo restante primeiro | o menor tempo restante; uma chegada mais curta toma a CPU | a menor espera média de todas, quaisquer que sejam as chegadas | o mesmo, e mais trocas de contexto |
| `priority`, sem preempção | a prioridade mais urgente, até o fim | diz o que importa | uma chegada urgente espera a rajada atual; os menos urgentes podem morrer de fome |
| `priority-preemptive` | a prioridade mais urgente; uma chegada mais urgente toma a CPU | os urgentes começam na hora | os menos urgentes morrem de fome mais cedo |
| `rr`, round-robin | o primeiro da fila, por no máximo um quantum | um tempo de resposta curto para todos | esperas e retornos longos, e muitas trocas de contexto |
| `multilevel`, com envelhecimento | uma fila round-robin por prioridade; uma espera longa sobe o processo uma fila | os urgentes primeiro, e ninguém é esquecido | dois números para escolher, o quantum e o tempo de envelhecimento |

### A escolha do quantum

Um quantum curto responde rápido e troca muito; um quantum tão longo quanto a maior rajada é a FCFS. O `quanta` mostra o
que acontece no meio do caminho.

### As regras de desempate

Uma escala é a mesma em qualquer máquina porque todo empate tem uma regra:

1. Entre dois processos que a política acha iguais (a mesma rajada, o mesmo tempo restante ou a mesma prioridade), roda
   primeiro o que chegou primeiro. Se também chegaram juntos, o que vem antes no arquivo.
2. Um empate nunca tira a CPU do processo que está rodando: a preempção precisa de um processo estritamente mais curto
   ou mais urgente.
3. Em `rr` e `multilevel`, a ordem é o lugar na fila. Quando várias coisas acontecem no mesmo instante, entram na fila
   primeiro os que chegam, na ordem do arquivo; depois, o processo cujo quantum acabou; depois, em `multilevel`, os que
   sobem, da fila mais urgente para a menos urgente.
4. Se ninguém mais está pronto quando um quantum acaba, o mesmo processo continua com um quantum novo, e isso não é uma
   troca de contexto.
5. Em `multilevel`, um processo que perde a CPU para um mais urgente vai para o fim da própria fila e terá um quantum
   inteiro de novo. O envelhecimento sobe um processo até a prioridade mais urgente da carga, e a contagem recomeça a
   cada subida; depois de rodar, o processo volta para a fila da sua prioridade.

### Um laço só, e políticas como parâmetros

As sete políticas dividem o mesmo laço de simulação. Cada uma é uma linha da tabela `policies` do
[scheduler.c](scheduler.c): uma chave que diz quem vai primeiro, e se ela preempta, tem quantum e envelhece. O
[simulador de cache](../../computer-organization/cache-simulator/README.pt-BR.md) é construído do mesmo jeito, com as
políticas de substituição escolhidas por parâmetro, e também o
[simulador de substituição de páginas](../page-replacement/README.pt-BR.md), que ainda usa os números aleatórios, as
cores e a leitura de opções deste.

A explicação completa, com cada escala do exemplo resolvida à mão, está em
[escalonamento da CPU](../notes/cpu-scheduling.pt-BR.md).

## Testes

O `tests/run-tests.sh`, que o `make test` roda depois de compilar, confere:

- o formato dos fontes, com o `.clang-format` do repositório;
- os testes de unidade de [tests/unit_tests.c](tests/unit_tests.c), duas vezes, a segunda com AddressSanitizer e
  UndefinedBehaviorSanitizer. Eles têm o micro-ondas do escritório resolvido à mão para cada política, com a sequência,
  os tempos de cada processo e as médias; uma carga pequena para cada regra de desempate; e a CPU ociosa;
- nos mesmos testes de unidade, a comparação com [tests/reference.c](tests/reference.c), um segundo simulador que avança
  uma unidade de tempo por vez e procura numa lista simples: em 2000 cargas aleatórias, os dois têm de dar a CPU ao
  mesmo processo em cada unidade de tempo, em todas as políticas;
- propriedades de 500 cargas aleatórias: cada processo recebe exatamente a sua rajada, todas as políticas terminam no
  mesmo instante, nenhuma espera em média menos do que a `srtf`, e `rr` com um quantum enorme é `fcfs`. Para seis
  processos que chegam juntos, `sjf` é comparada com todas as 720 ordens;
- sessões da linha de comando, entre elas as erradas, cuja saída é comparada com `tests/expected/`; cada uma diz numa
  frase o que mostra;
- a demonstração, que tem de tocar até o fim.

```sh
./run operating-systems/cpu-scheduling test
```

Uma sessão que falha imprime a diferença entre a saída esperada e a que veio. `sh tests/run-tests.sh --record` escreve
os arquivos esperados de novo depois de uma mudança intencional.

## Limitações

- Há uma CPU, e cada processo tem uma única rajada: não há entrada e saída, e por isso nenhum processo bloqueado.
- Uma troca de contexto não leva tempo. Os relatórios contam as trocas, para que se possa julgar o custo delas.
- `sjf` e `srtf` conhecem as rajadas de antemão, o que um sistema de verdade só consegue estimar.
- Os tempos são números inteiros.
- A fila de prontos é um vetor em ordem: entrar nela leva um tempo proporcional aos processos ultrapassados, o que é
  lento com milhares de processos esperando ao mesmo tempo.
- O gráfico e a tabela de processos são impressos para até 40 processos, e as cores se repetem depois de doze.
- A prioridade de um processo nunca muda, exceto pelo envelhecimento de `multilevel`.

## Além do enunciado

- Uma fila multinível com envelhecimento:
  `build/schedule run workloads/starvation.txt --policy multilevel --ageing 5`, ao lado da mesma carga com
  `--policy priority-preemptive`.
- O que acontece em cada instante e a fila de prontos que resulta: `--explain`.
- O caminho de um quantum de 1 até a FCFS: `build/schedule quanta workloads/convoy.txt`.
- Uma cor para cada processo no gráfico, num terminal.
- Cargas aleatórias a partir de uma semente, as mesmas em qualquer sistema:
  `build/schedule generate --seed 87 --count 10 | build/schedule run - --policy srtf`.
- A utilização da CPU, a vazão, as trocas de contexto e o tamanho médio da fila de prontos.
- Os tempos de cada processo como valores separados por vírgula: `--csv`.

## Referências

- SILBERSCHATZ, A.; GALVIN, P. B.; GAGNE, G. Fundamentos de sistemas operacionais. 8. ed. LTC, 2010.
- TANENBAUM, A. S. Sistemas operacionais modernos. 3. ed. Prentice-Hall do Brasil, 2010.
- SCHRAGE, L. A proof of the optimality of the shortest remaining processing time discipline. Operations Research,
  16(3), 687–690, 1968.
- STEELE, G. L.; LEA, D.; FLOOD, C. H. Fast splittable pseudorandom number generators. OOPSLA 2014, 453–472, para o
  gerador de números aleatórios.

Onde e quando cada entrada foi conferida está nas
[referências de sistemas operacionais](../../docs/references/operating-systems.md).
