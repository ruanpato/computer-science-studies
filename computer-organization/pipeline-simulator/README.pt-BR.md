[English](README.md) · **Português**

# Pipeline RISC-V de cinco estágios

Um modelo de um processador que trabalha em cinco instruções ao mesmo tempo, uma em cada estágio, e roda os programas
RISC-V deste repositório ciclo a ciclo: os exercícios escritos à mão e os programas que o
[compilador de Tatu](../../compilers/back-end/README.pt-BR.md) gera. Ele desenha qual estágio tem cada instrução em cada
ciclo, diz por que cada ciclo se perdeu (um operando que não estava pronto, um desvio, um salto, uma falta na cache), e
compara cinco preditores de desvio. Os acessos à memória dele passam pelas caches do
[simulador de cache](../cache-simulator/README.pt-BR.md).

| | |
|---|---|
| Área | [Organização de computadores](../README.pt-BR.md) |
| Linguagem e ferramentas | Python 3.10 ou mais novo, só a biblioteca padrão, com o pacote `cachesim` do [simulador de cache](../cache-simulator/README.pt-BR.md); ruff |
| Roda em | `python`; os [programas](programs/README.pt-BR.md) são montados em `riscv` |

## O que pede

Um modelo simples do pipeline clássico, e os números que saem de rodar programas de verdade nele:

- decodificar as instruções RISC-V que os programas do repositório usam;
- modelar busca, decodificação, execução, memória e escrita, com os registradores entre elas;
- detectar conflitos de dados e resolvê-los esperando e com adiantamento, à escolha de uma opção;
- jogar fora as instruções que seguem um caminho errado, com preditores estáticos e um com contadores de 2 bits;
- informar os ciclos, as instruções, as esperas, os descartes e quantos desvios foram acertados;
- desenhar o diagrama dos estágios por ciclo no terminal;
- mandar os acessos à memória para o simulador de cache.

## Como rodar

### Em container

Na raiz do repositório (o [guia de execução](../../docs/running.pt-BR.md) explica a preparação da primeira vez):

```sh
./run computer-organization/pipeline-simulator test    # formato, lint, testes de unidade e de ponta a ponta
./run computer-organization/pipeline-simulator run run sort --predictor two-bit
./run computer-organization/pipeline-simulator demo    # uma sessão roteirizada, sem entrada
./run computer-organization/pipeline-simulator shell   # um terminal onde python -m pipesim roda
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. O `./run <pasta> run` inicia `python -m pipesim` e
acrescenta os próprios argumentos, daí os dois `run` acima; os caminhos são relativos a esta pasta.

### Nativo

Nesta pasta, dentro de um clone do repositório, com Python 3.10 ou mais novo e nada mais instalado:

| Sistema | Requisitos | Rodar |
|---|---|---|
| Linux | Python 3.10+ | `python3 -m pipesim run sort --predictor two-bit` |
| macOS | Python 3.10+ | `python3 -m pipesim run sort --predictor two-bit` |
| Windows | Python 3.10+ | `py -m pipesim run sort --predictor two-bit` |

O pacote do simulador de cache é encontrado na pasta ao lado desta. `python3 -m unittest discover -s tests`, com
`PYTHONPATH=.`, roda os testes de unidade; `sh tests/run-tests.sh` roda tudo e também precisa do ruff. Os comandos foram
conferidos no container, e o simulador e os testes de unidade também com Python 3.12 no Windows, por
`uv run --no-project python`.

### Comandos

| Comando | O que faz |
|---|---|
| `list` | os 29 programas que vêm com o simulador, e o que cada um faz |
| `show PROGRAMA` | as instruções e os dados de um programa |
| `run PROGRAMA` | roda um programa: a saída, os ciclos por causa, os desvios e as caches; `--check` roda também num interpretador simples e compara registradores, memória e saída |
| `diagram PROGRAMA` | uma linha por instrução e uma coluna por ciclo; `--from` e `--cycles` escolhem a janela |
| `step PROGRAMA` | um ciclo por vez: o que está em cada estágio, o que aconteceu e o que os registradores de pipeline guardam; num terminal, espera Enter, o número de um ciclo ou `q` |
| `predictors [PROGRAMA...]` | a parte dos desvios que cada preditor acerta, e os ciclos |
| `forwarding [PROGRAMA...]` | as esperas e os ciclos de cada programa com e sem adiantamento |

`PROGRAMA` é um nome de `list` ou o caminho de uma imagem (veja [um programa seu](#um-programa-seu)).

| Opção | Significado | Padrão |
|---|---|---|
| `--no-forwarding` | um operando só vem do banco de registradores | com adiantamento |
| `--predictor` | `not-taken`, `taken`, `backward`, `one-bit` ou `two-bit` | `not-taken` |
| `--entries N` | contadores de `one-bit` e `two-bit`, uma potência de dois | 64 |
| `--btb N` | entradas de um buffer de destinos de desvio, uma potência de dois; 0 é nenhum | 0 |
| `--icache TAMANHO`, `--dcache TAMANHO` | uma cache de instruções e uma de dados: `256`, `4KiB` | nenhuma: a memória responde na hora |
| `--block-size`, `--ways`, `--policy`, `--write` | a organização das duas caches, como no simulador de cache | 16, 4, `lru`, `write-back` |
| `--miss-penalty N` | ciclos que uma falta espera pelo bloco | 10 |
| `--input ARQUIVO` | o que o programa lê, `-` para a entrada padrão | a entrada de `list`; nenhuma para uma imagem sua |
| `--no-color` | sem cores; a variável `NO_COLOR` faz o mesmo | cores num terminal |

### Exemplo

Uma leitura da memória, e um desvio que depende do valor lido:

```text
$ python -m pipesim diagram load-branch
load-branch
Operands: with forwarding
Predictor: not-taken (never taken)

                                1  2  3  4  5  6  7  8  9 10 11 12 13
   1 addi a7, zero, 10         IF ID EX ME WB
   2 lui t0, 0x10010              IF ID EX ME WB
   3 lw t1, 0(t0)                    IF ID EX ME WB
   4 beq t1, zero, 0x00400018           IF ID id EX ME WB
   5 addi t2, zero, 1                      IF if ID --
   6 addi t3, zero, 2                            IF --
   7 addi t4, zero, 3                               IF ID EX ME WB
   8 ecall                                             IF ID EX ME WB
   9 (no instruction)                                     IF ID EX --
  10 (no instruction)                                        IF ID --
  11 (no instruction)                                           IF --

A stage in lower case repeats the one before it: the instruction waits there. -- is an instruction thrown away.
13 cycles = 6 instructions + 4 to fill the pipeline + 1 waiting for operands + 2 lost to branches, jumps and caches
```

O desvio espera um ciclo na decodificação (`id`), porque o valor só sai da memória no fim do ciclo 6. Ele é tomado, e as
duas instruções buscadas atrás dele são jogadas fora (`--`).

## O modelo

```mermaid
flowchart LR
    IF[IF: busca] -->|IF/ID| ID[ID: decodifica, lê registradores]
    ID -->|ID/EX| EX[EX: calcula, decide desvios]
    EX -->|EX/MEM| ME[ME: memória de dados, chamadas de sistema]
    ME -->|MEM/WB| WB[WB: escreve o registrador]
    ME -.->|adiantamento de EX/MEM| EX
    WB -.->|adiantamento de MEM/WB| EX
    EX -.->|jalr, e desvio com palpite errado| IF
    ID -.->|jal, e desvio com palpite de tomado| IF
    IF <--> IC[(cache de instruções)]
    ME <--> DC[(cache de dados)]
    IC <--> M[(memória principal)]
    DC <--> M
```

As escolhas que decidem o número de ciclos:

| Pergunta | Neste modelo |
|---|---|
| Um registrador é escrito e lido no mesmo ciclo | é escrito na primeira metade e lido na segunda, então a decodificação vê o valor que a escrita está gravando |
| Onde um desvio condicional é decidido | na execução: um palpite errado custa 2 ciclos |
| Onde se conhece o destino | na decodificação: `jal` e um desvio com palpite certo de tomado custam 1 ciclo; `jalr` precisa de um registrador e custa 2 |
| Com um buffer de destinos de desvio | a busca conhece o destino sozinha, e um palpite certo não custa nada, para `jal` e `jalr` também |
| Adiantamento | de EX/MEM e de MEM/WB para a execução; só o uso de um valor lido da memória pela instrução logo a seguir espera, 1 ciclo |
| Sem adiantamento | um operando escrito pela instrução logo antes espera 2 ciclos, pela anterior a ela 1, pelas mais velhas nenhum |
| Uma falta na cache de instruções | a busca espera `--miss-penalty` ciclos, e os estágios da frente seguem |
| Uma falta na cache de dados | a memória espera o mesmo número de ciclos, e todos os estágios atrás dela também |
| As duas faltas ao mesmo tempo | as duas esperas se sobrepõem |
| O que sai de uma cache | vai para um buffer de escrita que nunca enche, e não custa nada |
| `ecall` | lê `a7` e de `a0` a `a2`, é atendida no estágio de memória e devolve `a0` como uma leitura |

Todo ciclo que não leva uma instrução à escrita carrega a sua causa. Os quatro ciclos que enchem o pipeline são fixos,
então o relatório fecha até o último ciclo:

```math
\text{ciclos} = \text{instruções} + 4 + \text{conflitos de dados} + \text{desvios} + \text{saltos} + \text{faltas nas caches}
```

### Os programas e o código de máquina deles

O simulador lê código de máquina. Os [programas](programs/README.pt-BR.md) são montados pelo RARS, na imagem `riscv`, e
guardados como imagens em texto, em vez de montados por um montador novo em Python. Assim as palavras são as que rodam no
RARS, os programas que o `tatuc` compila chegam no mesmo formato, e o decodificador é conferido com a listagem do RARS
em cada instrução; um montador deste trabalho seria mais uma coisa a conferir, e teria de conhecer as pseudoinstruções e
as macros do RARS.

| Grupo | Programas |
|---|---|
| curtos (`short`) | dez programas de poucas instruções, cada um para uma situação, com os ciclos calculados nos comentários, e um com toda instrução do RV32IM em valores extremos |
| à mão (`by hand`) | os oito [exercícios de RISC-V](../riscv/README.pt-BR.md), dois dos [triângulos de Stirling](../stirling-triangles/README.pt-BR.md) e os dois percursos de matriz dos [traços](../cache-simulator/traces/README.pt-BR.md) |
| compilados (`compiled`) | de Tatu: `pantry`, `tunnels` e `crumbs`, dos [exemplos do back end](../../compilers/back-end/examples/), e `factorial`, `gcd` e `stirling-second`, das [amostras da linguagem](../../compilers/tatu-language/README.pt-BR.md) |

### Um programa seu

```sh
./run computer-organization/pipeline-simulator/programs run my_program.s
./run computer-organization/pipeline-simulator run run programs/build/my_program.img
```

O primeiro comando monta um arquivo da pasta `programs/` com o RARS, e o segundo roda a imagem que ele escreve. O
[README dos programas](programs/README.pt-BR.md) tem o formato.

## O que os programas mostram

### Preditores de desvio

Os 18 programas que não são curtos, com as entradas da lista:

```text
$ python -m pipesim predictors
Operands: with forwarding; 64 counters

Conditional branches guessed right
  program               branches    taken  not-taken    taken  backward  one-bit  two-bit
  minimum                     27  29.63 %    70.37 %  29.63 %   70.37 %  81.48 %  77.78 %
  swap                        24  20.83 %    79.17 %  20.83 %   79.17 %  79.17 %  83.33 %
  sort                       207  34.30 %    65.70 %  34.30 %   65.70 %  76.33 %  80.19 %
  factorial                   31  38.71 %    61.29 %  38.71 %   61.29 %  51.61 %  61.29 %
  fibonacci                  179  49.72 %    50.28 %  49.72 %   50.28 %  62.57 %  51.40 %
  multiply                     9  22.22 %    77.78 %  22.22 %   77.78 %  66.67 %  77.78 %
  times_table                205  42.93 %    57.07 %  42.93 %   57.07 %  59.51 %  73.17 %
  triangle                   135  43.70 %    56.30 %  43.70 %   56.30 %  62.96 %  75.56 %
  stirling-words            2205  23.17 %    76.83 %  23.17 %   76.83 %  64.72 %  75.01 %
  stirling-triangle          377  33.42 %    66.58 %  33.42 %   62.86 %  55.97 %  71.62 %
  matrix-rows                544  93.75 %     6.25 %  93.75 %   93.75 %  87.50 %  93.01 %
  matrix-columns             544  93.75 %     6.25 %  93.75 %   93.75 %  87.50 %  93.01 %
  tatu-pantry                 25  36.00 %    64.00 %  36.00 %   64.00 %  60.00 %  72.00 %
  tatu-tunnels                78  35.90 %    64.10 %  35.90 %   64.10 %  58.97 %  60.26 %
  tatu-crumbs                  8  12.50 %    87.50 %  12.50 %   87.50 %  87.50 %  87.50 %
  tatu-factorial              93  72.04 %    27.96 %  72.04 %   27.96 %  75.27 %  83.87 %
  tatu-gcd                  2486   7.64 %    92.36 %   7.64 %   92.36 %  94.77 %  96.98 %
  tatu-stirling-second      2200  65.23 %    34.77 %  65.23 %   34.77 %  64.64 %  74.95 %
  all                       9377             60.32 %  39.68 %   70.32 %  75.14 %  82.36 %

Cycles
  program               instructions  not-taken  taken  backward  one-bit  two-bit
  minimum                        191        251    281       251      248      249
  swap                           206        263    296       263      264      262
  sort                          1078       1494   1695      1494     1493     1477
  factorial                      182        252    278       252      262      255
  fibonacci                     2782       3676   3767      3676     3687     3727
  multiply                       179        199    211       199      201      199
  times_table                   1221       1657   1803      1657     1691     1649
  triangle                       762       1045   1138      1045     1058     1029
  stirling-words               12939      16957  19834     16957    17611    17094
  stirling-triangle             4470       5592   5968      5626     5709     5583
  matrix-rows                   2676       3956   3514      3514     3548     3518
  matrix-columns                2738       4018   3576      3576     3610     3580
  tatu-pantry                    425        523    546       523      528      525
  tatu-tunnels                  1260       1506   1578      1506     1525     1519
  tatu-crumbs                    124        145    158       145      145      145
  tatu-factorial                1624       2028   2013      2028     1995     1986
  tatu-gcd                     10037      12425  16827     12425    12428    12365
  tatu-stirling-second         25226      31553  31648     31553    31283    31015
  all                          68120      87540  95131     86690    87286    86177
```

- `backward` dá exatamente os palpites de `not-taken` em 15 dos 18 programas. Os laços deles testam no começo e voltam com
  um `j`, que é um salto e não um desvio, então os desvios condicionais só vão para a frente. Os dois percursos de matriz
  testam no fim.
- Um programa com laços curtos dentro de um maior, como `stirling-words`, perde com `one-bit`: cada vez que um laço de
  dentro acaba, o palpite erra ali e de novo quando o laço recomeça. Dois bits pagam só o primeiro erro, e mesmo assim
  acertam ali menos que `not-taken`, que só erra na última volta.
- Na recursão de `fibonacci`, o teste do caso base não tem um lado firme, e um bit, que repete o último resultado, vai
  melhor que dois.
- Palpites e ciclos não são a mesma coisa. Em todos os programas juntos, `two-bit` acerta 82,36 % contra os 60,32 % de
  `not-taken` e economiza só 1,6 % dos ciclos, porque um desvio com palpite de tomado ainda custa um ciclo na
  decodificação.

Esse ciclo é o que um buffer de destinos de desvio economiza. Com 64 entradas, a última linha vira:

```text
$ python -m pipesim predictors --btb 64
...
Cycles
  program               instructions  not-taken  taken  backward  one-bit  two-bit
...
  all                          68120      79349  83304     77487    76569    75215
```

A coluna `not-taken` ganha também: o buffer guarda as instruções `jal` e `jalr` junto com os desvios.

### Adiantamento

```text
$ python -m pipesim forwarding sort stirling-words tatu-stirling-second
Predictor: not-taken. Stalls are cycles in which decode waits for an operand.

  program               instructions  stalls without  cycles    CPI  stalls with  cycles    CPI  speed-up
  sort                          1078             457    1864  1.729           87    1494  1.386     1.248
  stirling-words               12939            2042   18997  1.468            2   16957  1.311     1.120
  tatu-stirling-second         25226           10242   41795  1.657            0   31553  1.251     1.325
  all                          39243           12741   62656  1.597           89   50004  1.274     1.253
```

Nos 18 programas juntos, o adiantamento leva os ciclos por instrução (CPI) de 1,688 a 1,285. As 1220 esperas que sobram
vêm depois de uma leitura da memória, ou de uma chamada de sistema, cujo resultado a instrução seguinte usa. Os dois
últimos programas imprimem os mesmos números, um escrito à mão e o outro compilado de Tatu. O compilado roda 1,95 vez as
instruções e leva 1,86 vez os ciclos: o CPI dele é menor, porque perde menos ciclos com saltos e desvios por instrução.

### Caches

```text
$ python -m pipesim run sort --predictor two-bit --icache 512 --dcache 256
...
Cycles
  what                       count  where it comes from
  instructions                1078  one per cycle when nothing is in the way
  filling the pipeline           4  before the first write-back
  stalls: data hazards          87  decode waits for an operand
  flushes: branches            125  the fetch followed another path
  flushes: jumps               182  jal and jalr, whose target comes late
  stalls: instruction cache    207  fetch waits for a block
  stalls: data cache           120  memory waits for a block
  cycles                      1803  1.673 per instruction (CPI)

Branches
  what                           count
  conditional branches             207  71 taken
  guessed right                    166  80.19 %
  mispredicted                      41  19.81 %
  jumps (jal, jalr)                159  always taken
  times the fetch was sent back    256  307 instructions thrown away

Caches
  cache         accesses  hits  misses  hit rate  blocks read  written back
  instructions      1388  1354      34   97.55 %           34             0
  data               251   239      12   95.22 %           12             5
```

As 12 faltas da cache de dados custam 10 ciclos cada. As 34 da cache de instruções custam 207 e não 340: parte de uma
espera acontece enquanto a decodificação já ia esperar, ou acaba antes porque um desvio manda a busca para outro lugar. A
cache de instruções vê 1388 acessos para 1078 instruções, porque os caminhos errados também são buscados.

`matrix-rows` e `matrix-columns` são os programas dos [traços](../cache-simulator/traces/README.pt-BR.md) gravados. As 129
e as 513 faltas deles numa cache de dados de mapeamento direto de 256 bytes são as mesmas aqui e lá:
`python -m pipesim run matrix-columns --dcache 256 --ways 1`.

## Conceitos

- **Pipeline.** Uma instrução ainda leva cinco ciclos, mas uma nova começa em cada um, então $n$ instruções que nunca se
  atrapalham levam $n + 4$ ciclos em vez de $5n$.
- **Conflito de dados.** Uma instrução precisa de um valor que uma mais velha ainda não escreveu. Ela espera na
  decodificação, ou pega o valor de um registrador de pipeline (adiantamento). Um valor que vem da memória chega tarde
  para a instrução seguinte.
- **Conflito de controle.** Depois de um desvio, a busca tem de seguir antes de se saber o resultado. Ela segue um palpite,
  e o que foi buscado de um caminho errado é jogado fora.
- **Preditores.** Os estáticos dizem sempre o mesmo sobre um desvio. Os dinâmicos têm um contador por desvio: um bit repete
  o último resultado, e dois bits precisam de duas surpresas seguidas para mudar um palpite firme.
- **Buffer de destinos de desvio.** Uma tabela do endereço de um salto para o lugar aonde ele foi, que a busca lê antes de
  saber que a instrução é um salto.

A explicação completa está em [o pipeline de cinco estágios](../notes/pipelining.pt-BR.md).

## Testes

`tests/run-tests.sh` roda, nesta ordem:

- `ruff format --check` e `ruff check` em todos os fontes;
- os testes de unidade de `tests/test_*.py`, com `python -m unittest`:
  - [test_state.py](tests/test_state.py): o que um programa deixa no fim. O interpretador simples, que roda uma instrução
    depois da outra, termina todo programa com os registradores, a memória, a saída e o código de saída que o RARS
    gravou, depois das mesmas instruções na mesma ordem. O pipeline também, com os acessos a dados na ordem do traço do
    RARS e as contagens que os trabalhos de RISC-V gravaram. Depois, 60 programas aleatórios, e todo programa de até
    2000 instruções, rodam em 60 máquinas (adiantamento, preditor, buffer de destinos e caches), e cada um tem de terminar
    como no interpretador;
  - [test_cycles.py](tests/test_cycles.py): quanto demora. Os ciclos e as esperas dos programas curtos são calculados à
    mão, nos comentários dos programas e no teste. Em todo programa e em 150 aleatórios, o pipeline também concorda com
    [timing.py](tests/timing.py), que calcula os ciclos por fórmulas, sem estágios;
  - [test_isa.py](tests/test_isa.py) e [test_parts.py](tests/test_parts.py): a decodificação, a aritmética nos extremos,
    os preditores, o buffer de destinos, as imagens, os erros, e uma cache de dados com os mesmos acertos e faltas do
    simulador de cache nos traços gravados;
  - [test_docs.py](tests/test_docs.py): cada sessão mostrada neste README, no README em inglês e no texto de conceitos
    imprime o que eles mostram;
- execuções de ponta a ponta da linha de comando, cada uma com uma frase que diz o que mostra, comparadas com
  `tests/expected/`, incluindo os erros;
- a demonstração, que tem de ir até o fim.

```sh
./run computer-organization/pipeline-simulator test
./run computer-organization/pipeline-simulator/programs test   # monta e roda todo programa no RARS de novo
```

Um estado que difere aparece com o programa e a máquina. `sh tests/run-tests.sh --record` escreve de novo os arquivos
esperados depois de uma mudança proposital.

## Limitações

- As instruções são as do RV32IM sem `fence` e `ebreak`. Não há exceções nem interrupções: uma instrução ilegal, ou um
  acesso desalinhado, termina a simulação com uma mensagem.
- Toda instrução passa um ciclo na execução, `mul` e `div` também, em que um processador real leva vários.
- As chamadas de sistema são as sete que os programas usam, com os números do RARS, e custam um ciclo, o que não diz nada
  sobre o tempo de entrada e saída.
- Um programa não pode mudar as próprias instruções, e as duas caches não olham uma para a outra.
- Uma falta espera um número fixo de ciclos, o buffer de escrita nunca enche, e um caminho errado abandona de graça a sua
  falta na cache de instruções. Os números com caches são, por isso, otimistas.
- O dado a escrever é adiantado para a execução e não para a memória, então uma leitura seguida da escrita do mesmo valor
  espera um ciclo.
- Os preditores olham só para o próprio desvio: não há história dos outros desvios, nem uma pilha de endereços de retorno.
- O modelo conta ciclos e não tempo: um ciclo de relógio mais curto, a razão de ter um pipeline, não está nele.
- Ele roda algumas dezenas de milhares de instruções por segundo. `fib(20)`, com mais de dois milhões, é o único caso
  gravado dos exercícios de RISC-V que os testes pulam.

## Além do enunciado

- Modo passo a passo, com os registradores de pipeline e o que foi adiantado, previsto e jogado fora em cada ciclo:
  `python -m pipesim step load-branch`.
- A comparação dos preditores nos programas, com um preditor de 1 bit e um que olha a direção:
  `python -m pipesim predictors`.
- Um buffer de destinos de desvio: `python -m pipesim diagram countdown --predictor two-bit --btb 16`.
- Uma causa para cada ciclo perdido, de modo que o relatório sempre fecha.
- Programas compilados de uma linguagem deste repositório: `python -m pipesim run tatu-gcd --check`.
- Uma segunda contagem dos ciclos, por fórmulas, comparada com o pipeline.

## Referências

- PATTERSON, David A.; HENNESSY, John L. Computer organization and design RISC-V edition: the hardware software
  interface. 2nd ed. Morgan Kaufmann/Elsevier, 2021.
- HENNESSY, John L.; PATTERSON, David A. Arquitetura de computadores: uma abordagem quantitativa. 5. ed.
  Rio de Janeiro: Elsevier, 2014.
- SMITH, James E. A study of branch prediction strategies. In: 25 years of the international symposia on computer
  architecture (selected papers). New York: ACM, 1998. p. 202-215. DOI 10.1145/285930.285980.
- LEE; SMITH. Branch prediction strategies and branch target buffer design. Computer, v. 17, n. 1, p. 6-22, 1984. DOI
  10.1109/MC.1984.1658927.
- RISC-V International. The RISC-V Instruction Set Manual: unprivileged ISA.

Veja as [referências de organização de computadores](../../docs/references/computer-organization.md).
