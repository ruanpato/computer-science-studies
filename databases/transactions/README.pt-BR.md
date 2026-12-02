[English](README.md) · **Português**

# Transações

Um pequeno motor de transações em Python: um log de undo/redo com checkpoints, que conserta o banco depois de uma queda, e o
bloqueio em duas fases estrito, para transações ao mesmo tempo. Cada cenário é um arquivo de texto que pode ser tocado de novo, e o
programa mostra cada registro do log, cada bloco que anda e cada trava, na ordem em que acontecem.

| | |
|---|---|
| Área | [Bancos de dados](../README.pt-BR.md) |
| Linguagem e ferramentas | Python 3, só com a biblioteca padrão; `unittest` e ruff |
| Roda em | `python` |

O Python serve porque o que importa aqui é a ordem dos acontecimentos e o estado depois de cada um, e o mesmo código que roda um
cenário pode rodá-lo milhares de vezes, com uma queda em um lugar diferente a cada vez.

## O que pede

- Um banco chave-valor com transações: começar, ler, escrever, confirmar e abortar.
- Um log com o valor antigo e o novo de cada mudança, escrito antes que a mudança vá para o disco, e checkpoints.
- Uma recuperação que repete o trabalho confirmado e desfaz o que não terminou, a partir do último checkpoint.
- Quedas em pontos escolhidos, com o estado antes e depois da recuperação.
- Um gerenciador de travas compartilhadas e exclusivas, com o bloqueio em duas fases estrito.
- Escalas que o bloqueio em duas fases permite e bloqueia, e um deadlock com a sua detecção.

## Como rodar

### Em container

Na raiz do repositório (veja o [guia de execução](../../docs/running.pt-BR.md) para a primeira configuração):

```sh
./run databases/transactions test                          # ruff, os testes de unidade e as execuções da linha de comando
./run databases/transactions demo                          # toca uma sessão pronta, sem entrada
./run databases/transactions run                           # lista os cenários
./run databases/transactions run run crash-and-recovery    # toca um deles
./run databases/transactions run shell                     # recebe as linhas de um cenário, uma por uma
./run databases/transactions run crash-test                # derruba uma carga de trabalho em cada ponto
./run databases/transactions shell                         # abre um shell na mesma imagem
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos.

| Comando | O que faz |
|---|---|
| `list` | os cenários de [`scenarios/`](scenarios); é também o que acontece sem um comando |
| `run <cenário>` | toca um cenário, pelo nome ou de um arquivo |
| `shell` | lê as linhas do terminal; `help` as lista |
| `crash-test [cenário]` | derruba uma carga de trabalho antes de cada operação no disco, recupera e confere; `--all` mostra todas as quedas, e `--break <regra>` dispensa uma das regras |
| `schedule "r1(A) w2(A) c1 c2"` | diz se uma escala é serializável por conflito, e a roda com travas |
| `census "r1(A) w1(A) r2(A) w2(A)"` | roda todas as maneiras de misturar as transações de uma escala, e conta |
| `costs` | mede a recuperação com e sem checkpoints |

`--no-color`, antes do comando, e a variável `NO_COLOR` desligam as cores.

### Nativo

Nesta pasta:

| Sistema | Requisitos | Rodar |
|---|---|---|
| Linux | Python 3.13 ou mais novo; `ruff` para os testes | `python3 -m transactions`, `sh demo.sh`, `sh tests/run-tests.sh` |
| macOS | o mesmo | o mesmo |
| Windows | o mesmo, no WSL | o mesmo |

Os scripts chamam `python`, que precisa ser o Python 3. Esses comandos foram conferidos dentro do container, com o Python 3.14, e os
testes de unidade também com o Python 3.13; nenhum deles numa instalação na máquina.

### Exemplo

Parte de `run crash-and-recovery`. Uma linha com `log` é um registro como ele é escrito, com a sua posição, e uma linha com `disk` é o
que andou:

```text
$ ./run databases/transactions run run crash-and-recovery
T2 begin
    log   264  <T2 start>
T2 read A  -> 70
T2 write A = A - 50  -> 20
    log   312  <T2, A, 70, 20>
The block of A goes to the disk with a change of T2, which did not commit. The record goes first.
write back A
    disk: flush the log, write the block of A
...
CRASH: the memory is gone, and so are 0 bytes of the log; blocks that arrived: A
...
recovery: read 6 records, from position 0
  committed: T1
  unfinished: T2
  redo     48  <T1, A, 100, 70>
  redo    132  <T1, B, 50, 80>
  redo    312  <T2, A, 70, 20>
  undo    312  <T2, A, 70, 20>
  changes repeated: 3, undone: 1. A checkpoint ends it.
```

### Para escrever um cenário

```text
# qualquer texto           mostrado como está
set A=100 B='um texto'     valores que estão no disco desde o começo
buffer 2                   quantos blocos cabem na memória
locks off                  sem o bloqueio em duas fases
break write-ahead          dispensa uma regra: write-ahead, force-at-commit ou sync-at-checkpoint
T1 begin                   T1 e qualquer outro nome que comece com T e continue com dígitos
T1 read A
T1 write A = A - 10        um valor, ou uma operação (+, -, *) com valores; uma chave é o que T1 viu nela
T1 delete A
T1 commit                  ou T1 abort
flush log
write back A               o bloco de A vai para o disco agora
checkpoint                 ou, com outras linhas no meio, checkpoint start e checkpoint end
crash                      e, do que estava a caminho, não guarda nada, ou: crash keeping log,
                           crash keeping half a record, crash keeping blocks
recover
show log                   ou data, locks, history
expect A=90 B='um texto'   para com um erro quando os valores são outros
```

## O disco, e o que uma queda leva

Uma queda simulada só vale se ela perde o que uma de verdade perderia. O [`transactions/disk.py`](transactions/disk.py) guarda o log e
os blocos como bytes, cada um em dois lugares: o que está **seguro** e o que está **a caminho**, como no cache de um sistema
operacional. Escrever põe bytes a caminho. Só um flush do log, ou um sync dos blocos, os deixa seguros.

Uma queda joga fora o motor inteiro: o buffer, as travas, a lista de transações. O próximo começa de um disco novo, feito do que estava
seguro e de uma **parte** do que estava a caminho. A parte é um argumento: nada, alguns dos blocos sem os outros, ou o começo do log, até o
meio de um registro. Nada mais passa de um motor para o outro.

O que é suposto: um bloco é escrito inteiro ou não é escrito, e o mesmo vale para o pequeno registro que diz onde está o último
checkpoint.

## Conceitos

### O log

Cada registro é uma linha com um checksum, e a sua posição em bytes é o seu nome. O programa mostra os registros na notação dos livros:

| Registro | Significado |
|---|---|
| `<T1 start>`, `<T1 commit>` | o primeiro e o último de uma transação |
| `<T1, A, 100, 70>` | T1 mudou A de 100 para 70. O valor antigo desfaz a mudança, e o novo a refaz |
| `<T1, A, 100, undoes 48>` | a mudança da posição 48 foi desfeita |
| `<T1 abort>` | tudo o que T1 fez foi desfeito |
| `<checkpoint start, active: T2>`, `<checkpoint end, of 309>` | entre eles, os blocos que tinham mudanças foram para o disco |

Um bloco pode ir para o disco antes que a sua transação confirme ("steal"), e pode ficar na memória depois disso ("no force"). Três regras
tornam isso seguro:

1. **Write-ahead.** Antes que um bloco vá para o disco, o log está seguro até a última mudança desse bloco.
2. **Force no commit.** Um commit é respondido depois que o seu registro está seguro.
3. **Checkpoint.** Ele termina depois que os blocos que tinham mudanças no começo dele estão seguros, e então o seu lugar é escrito.

### A recuperação

```mermaid
flowchart LR
    A["análise<br/>do último checkpoint em diante:<br/>quem não terminou?"] --> R["redo<br/>para a frente: repetir cada mudança,<br/>de toda transação"] --> U["undo<br/>para trás: desfazer as mudanças<br/>das que não terminaram"] --> C["checkpoint"]
```

O redo repete também o que não foi confirmado, e o que foi desfeito antes da queda. Depois dele, a memória está como estava na queda, então o
undo só tem de fazer o que um abort teria feito. Cada mudança desfeita vai para o log. Quando a própria recuperação cai, a próxima repete
também o que já foi desfeito, e continua dali.

### O bloqueio em duas fases

Uma transação precisa de uma trava compartilhada (S) para ler uma chave e de uma exclusiva (X) para escrevê-la. Só S combina com S. Depois que
ela solta uma trava, não pode pegar outra. Aqui toda trava fica até o commit ou o abort, que é a forma estrita, e ninguém vê uma mudança que
ainda pode ser desfeita.

Um pedido que não pode ser atendido espera na fila da sua chave, por ordem de chegada. Quem espera por quem é um grafo, e um ciclo nele é um
**deadlock**. O programa procura um cada vez que alguém começa a esperar, e aborta a transação mais nova do ciclo.

Nada roda ao mesmo tempo de verdade. A ordem dos passos vem do cenário, os próximos passos de quem espera são guardados, e o mesmo cenário
sempre dá a mesma saída.

A explicação completa está em [transações, recuperação e travas](../notes/transactions-and-recovery.pt-BR.md).

### Os arquivos

| Arquivo | O que tem |
|---|---|
| [`transactions/records.py`](transactions/records.py) | os registros, e como eles viram bytes |
| [`transactions/disk.py`](transactions/disk.py) | o disco que pode cair |
| [`transactions/engine.py`](transactions/engine.py) | o buffer, as transações e os checkpoints |
| [`transactions/recovery.py`](transactions/recovery.py) | análise, redo e undo |
| [`transactions/locks.py`](transactions/locks.py), [`scheduler.py`](transactions/scheduler.py) | as travas, e quem continua quando |
| [`transactions/schedule.py`](transactions/schedule.py), [`interleave.py`](transactions/interleave.py) | conflitos e ordens seriais; todas as maneiras de misturar algumas transações |
| [`transactions/crashes.py`](transactions/crashes.py), [`costs.py`](transactions/costs.py) | as quedas em cada ponto, e a medição |
| [`transactions/scenario.py`](transactions/scenario.py), [`view.py`](transactions/view.py), [`cli.py`](transactions/cli.py) | os cenários, o que é mostrado, e os comandos |

## Os cenários, passo a passo

| Cenário | O que olhar |
|---|---|
| [crash-and-recovery](scenarios/crash-and-recovery.txt) | Depois da queda, o disco tem uma mudança de T2, que não confirmou, e não tem as de T1, que confirmou. O redo leva A a 20, como estava na memória, e o undo a 70. |
| [checkpoint](scenarios/checkpoint.txt) | A recuperação lê da posição 179, o começo de T2, porque o checkpoint achou T2 ativa. Ela refaz a partir de 309, o checkpoint. As mudanças de T1 nem são lidas. |
| [torn-log](scenarios/torn-log.txt) | 50 bytes de um registro de T3 estão no disco. O checksum deles está errado, e eles são cortados. |
| [rollback](scenarios/rollback.txt) | T1 desistiu, e depois T2 mudou A e confirmou. A recuperação repete as duas, em ordem. Se ela desfizesse as mudanças de T1 no fim, porque T1 não confirmou, A perderia o 5 de T2. |
| [lost-update](scenarios/lost-update.txt) | Sem travas, os dois clientes leem 10. O grafo de conflitos tem T1 -> T2 e T2 -> T1, um ciclo: nenhuma ordem das duas dá esse resultado. |
| [locks](scenarios/locks.txt) | T2 espera pela trava de T1. O próximo passo dela é guardado para depois, e os dois acontecem quando T1 confirma. |
| [deadlock](scenarios/deadlock.txt) | Cada transação tem a chave que a outra quer. T2, a mais nova, é desfeita, T1 continua na hora, e T3 faz de novo o que T2 queria. |

## Uma queda em cada ponto

O `crash-test` toca [uma carga de trabalho](scenarios/workload.txt) com seis transações, das quais uma desiste, uma espera por outra e uma
nunca termina, com dois checkpoints e só dois blocos de memória. Ele cai logo antes de cada operação no disco: cada registro que vai para o
log, cada flush, bloco, sync e lugar de um checkpoint. Para cada uma, recupera uma vez para cada parte do que estava a caminho que pode
sobrar.

A resposta certa não vem do log. A carga roda uma vez sem cair, e os valores depois de cada commit são guardados. Depois de uma queda, o banco
precisa estar como estava depois de tantos commits quantos são os registros de commit, e nenhum commit que foi respondido pode faltar.

| Motor | Pontos | Quedas | Terminaram erradas |
|---|---:|---:|---:|
| com as três regras | 60 | 263 | 0 |
| `--break write-ahead` | 55 | 278 | 27, com mudanças de transações que não confirmaram |
| `--break force-at-commit` | 58 | 243 | 24, com commits que foram respondidos e sumiram |
| `--break sync-at-checkpoint` | 58 | 303 | 49, com valores antigos que a recuperação não consertou |

As três últimas linhas dizem que o teste pode falhar: o disco perde mesmo o que não estava seguro.

## Testes

`sh tests/run-tests.sh` roda o ruff, os testes de unidade e os comandos acima, cuja saída é comparada com `tests/expected/`.

- `test_recovery.py`: as quedas em cada ponto, como acima, em todo cenário e em 100 cargas aleatórias com esperas, deadlocks, transações
  desfeitas e blocos escritos cedo demais. Uma queda em cada ponto de cada recuperação. O log cortado em cada um dos seus bytes. Uma
  recuperação que cai muitas vezes e desfaz cada mudança uma vez. Cada regra, quebrada de propósito.
- `test_schedules.py`: a ordem serial comparada com a definição, tentando todas as ordens das transações de 3000 escalas aleatórias. O bloqueio
  em duas fases em todas as maneiras de misturar cinco conjuntos de transações e em 3000 escalas aleatórias: o que é feito é sempre
  serializável por conflito, e ninguém lê nem muda o que uma transação não terminada mudou. Os valores no fim são os das transações uma depois
  da outra, na ordem dos commits.
- `test_locks.py`, `test_records.py`, `test_scenarios.py`: as filas e os ciclos, os bytes do log, e o que uma linha errada diz.

```sh
./run databases/transactions test
```

Uma falha mostra a diferença em relação à saída esperada, ou a queda que terminou errada: o ponto, a operação e o que foi guardado.
`sh tests/run-tests.sh --record` escreve de novo os arquivos esperados.

## Limitações

- O disco fica na memória. Um cenário começa do nada, e o programa não escreve um banco num arquivo de verdade.
- Um bloco guarda uma chave. Com muitas chaves numa página, a regra do write-ahead precisa da posição da última mudança da página, e a trava de
  uma chave não seria a trava do seu bloco.
- O log só cresce. O programa sabe de onde uma recuperação lê, e não corta o que vem antes.
- As travas são de chaves. Não há intervalos nem tabelas, então uma chave que outra transação cria não é vista como um conflito com uma contagem
  (um "fantasma").
- A vítima de um deadlock não é começada de novo pelo programa, e uma que é sempre a mais nova poderia perder todas as vezes.
- Uma recuperação que cai antes do fim do redo o começa de novo, então uma que sempre cai ali nunca termina.
- Os valores são números inteiros e textos, e uma transação calcula com `+`, `-` e `*`.

## Além do enunciado

- **Uma queda em cada ponto**, e o mesmo sem uma das regras: `crash-test --break write-ahead`.
- **O log, os blocos e a tabela de travas passo a passo**: `run`, e `shell` com um cenário seu.
- **Um censo de todas as maneiras de misturar algumas transações.** Para duas transferências,
  `census "r1(A) w1(A) r1(B) w1(B) r2(A) w2(A) r2(B) w2(B)"`, 56 das 252 escalas são serializáveis por conflito, e o bloqueio em duas fases
  estrito só faz 2 delas na ordem em que são pedidas. Nas outras, algo espera ou é desfeito, e nenhuma das 252 termina errada.
- **A recuperação medida.** 999 transações com duas mudanças cada, e uma queda na seguinte:

  | Checkpoint | Registros lidos | Mudanças repetidas | Blocos movidos pela recuperação | Blocos escritos antes da queda |
  |---|---:|---:|---:|---:|
  | nunca | 3.998 | 1.999 | 3.198 | 1.579 |
  | a cada 500 | 2.000 | 999 | 1.564 | 1.582 |
  | a cada 100 | 400 | 199 | 310 | 1.596 |
  | a cada 20 | 80 | 39 | 64 | 1.689 |
  | a cada 5 | 20 | 9 | 14 | 1.910 |

  Esses são os piores momentos para cair, logo antes do próximo checkpoint. Com um checkpoint a cada 5 transações, a recuperação lê 200 vezes
  menos registros, e um quinto a mais de blocos é escrito antes dela.

## Trabalhos relacionados

O [simulador de SGBD](../dbms-simulator/README.pt-BR.md) tem as páginas e o índice de um banco, sem um log: uma mudança que para no meio deixa os
arquivos dele em desacordo. Este trabalho tem o que faltaria. As quatro condições de um deadlock, com threads, estão em
[sincronização de threads](../../operating-systems/notes/synchronisation.pt-BR.md).

## Referências

- SILBERSCHATZ, A.; KORTH, H. F.; SUDARSHAN, S. Sistema de banco de dados. 5. ed. Elsevier, 2006.
- GARCIA-MOLINA, H.; ULLMAN, J. D.; WIDOM, J. Database systems: the complete book. 2nd ed. Pearson Prentice Hall, 2009.
- RAMAKRISHNAN, R.; GEHRKE, J. Sistemas de gerenciamento de banco de dados. 3. ed. McGraw-Hill, 2008.
- HAERDER, T.; REUTER, A. Principles of transaction-oriented database recovery. ACM Computing Surveys, 15(4), 1983.
- MOHAN, C. et al. ARIES: a transaction recovery method supporting fine-granularity locking and partial rollbacks using write-ahead
  logging. ACM Transactions on Database Systems, 17(1), 1992.
- ESWARAN, K. P.; GRAY, J. N.; LORIE, R. A.; TRAIGER, I. L. The notions of consistency and predicate locks in a database system.
  Communications of the ACM, 19(11), 1976.

Onde e quando cada entrada foi conferida está nas [referências de bancos de dados](../../docs/references/databases.md).
