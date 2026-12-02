[English](transactions-and-recovery.md) · **Português**

# Transações, recuperação e travas

Uma transação é um grupo de leituras e escritas que precisa acontecer inteiro ou não acontecer, também quando a luz acaba no meio e também
quando outras trabalham nos mesmos dados. Este texto segue duas ferramentas que fazem isso: um log, que conserta o banco depois de uma
queda, e o bloqueio em duas fases, que impede que transações ao mesmo tempo estraguem umas às outras.

**Antes de ler:** o que está na memória e o que está num disco; [páginas e índices](pages-and-indexes.pt-BR.md), para os blocos e o buffer.
**Neste repositório:** o motor, os cenários e os testes de queda de [transações](../transactions/README.pt-BR.md).

## O que uma transação promete

Pagar 30 da conta A para a conta B são duas escritas. Quatro propriedades, conhecidas como **ACID**, dizem o que se pode esperar delas:

- **atomicidade**: as duas escritas ficam, ou nenhuma;
- **consistência**: uma transação que está certa sozinha leva um banco certo a outro certo;
- **isolamento**: transações ao mesmo tempo dão um resultado que elas poderiam dar uma depois da outra;
- **durabilidade**: depois que o commit é respondido, as escritas sobrevivem a uma queda.

O log cuida da atomicidade e da durabilidade, e as travas do isolamento. A consistência é o trabalho de quem escreve a transação.

## Por que uma queda é um problema

As escritas são feitas num buffer na memória, e os blocos vão para o disco em outros momentos. Duas decisões do buffer importam:

| | O bloco pode ir para o disco antes do commit | Não pode |
|---|---|---|
| **Pode ficar na memória depois do commit** | steal, no force: precisa de undo e redo | no steal, no force: precisa de redo |
| **Tem de estar no disco no commit** | steal, force: precisa de undo | no steal, force: não precisa de nenhum |

Manter na memória todo bloco mudado até o commit pode precisar de mais memória do que há, e escrever todos no commit faz cada commit esperar por
muitas escritas em lugares diferentes. Por isso os sistemas de banco de dados usam steal e no force. Depois de uma queda, então, o disco pode
ter mudanças que não foram confirmadas, e pode não ter mudanças que foram.

## O log de undo/redo

O log é um arquivo que só cresce, com um registro para cada coisa que acontece. O registro de uma mudança tem o valor antigo, para
desfazê-la, e o novo, para refazê-la. Escrever no fim de um arquivo é barato perto de escrever blocos espalhados pelo disco.

### Como funciona

Duas regras amarram o log aos blocos:

- **write-ahead**: antes que um bloco com uma mudança vá para o disco, o registro dessa mudança já está lá;
- **force no commit**: antes que um commit seja respondido, o seu registro está no disco, e os anteriores a ele também.

Sem a primeira, um bloco pode chegar com uma mudança que ninguém consegue desfazer, porque o valor antigo não está em lugar nenhum. Sem a
segunda, um commit que foi respondido pode não existir depois de uma queda.

### Exemplo resolvido

A tem 100 e B tem 50. T1 paga 30 de A para B e confirma; T2 começa a pagar mais 50. O `run crash-and-recovery` toca isso:

```text
position  record
       0  <T1 start>
      48  <T1, A, 100, 70>
     132  <T1, B, 50, 80>
     215  <T1 commit>
     264  <T2 start>
     312  <T2, A, 70, 20>
```

O bloco de A foi escrito no disco depois da mudança de T2, e o bloco de B não foi escrito. Aí a luz acaba:

| | A | B |
|---|---:|---:|
| na memória, antes da queda | 20 | 80 |
| no disco, depois dela | 20 | 50 |
| certo: as mudanças de T1, e nenhuma de T2 | 70 | 80 |

O log tem o necessário para ir da segunda linha à terceira.

### No código

As funções `Engine.write()` e `Engine.write_back()`, em `transactions/engine.py`. O quadro de uma chave na memória tem `log_end`, o lugar até onde o
log precisa estar seguro antes que o bloco vá.

## A recuperação

### Como funciona

```text
recuperar:
    análise: percorrer o log e achar as transações sem um commit e sem um abort
    redo:    para a frente, para cada mudança do log, de qualquer transação: chave <- valor novo
    undo:    para trás, para cada mudança de uma transação não terminada que ainda não foi desfeita:
                 escrever <T, chave, valor antigo, desfaz posição> no log
                 chave <- valor antigo
             no começo da transação, escrever <T abort>
```

O redo repete tudo, com o que não foi confirmado. Parece trabalho perdido, já que o undo desfaz, e é o que deixa o resto simples: depois dele, a
memória está como estava na queda, e desfazer é o que um abort faz em qualquer outro dia.

O undo vai para trás porque uma transação pode mudar uma chave duas vezes. Se T muda A de 1 para 2 e de 2 para 3, os valores antigos têm de ser
usados na ordem 2, 1.

### Exemplo resolvido

Com o log acima, a transação não terminada é T2:

| Fase | Registro | A | B |
|---|---|---:|---:|
| | no disco | 20 | 50 |
| redo | `<T1, A, 100, 70>` | 70 | 50 |
| redo | `<T1, B, 50, 80>` | 70 | 80 |
| redo | `<T2, A, 70, 20>` | 20 | 80 |
| undo | `<T2, A, 70, 20>` | 70 | 80 |

### Desistir, e por que desfazer é escrito

T1 muda A de 1 para 10 e desiste. A volta a 1. Depois T2 muda A para 5 e confirma. Depois de uma queda, T1 não tem commit. Se a recuperação a
desfizesse no fim, A seria 1, e o 5 confirmado estaria perdido.

Então desfazer uma mudança também é uma mudança, e tem um registro: `<T1, A, 1, undoes 48>`. O redo repete a mudança de T1, o desfazer dela e a
mudança de T2, nessa ordem, e A termina como 5. T1 tem `<T1 abort>`, então o undo a deixa em paz. Esses registros, chamados de registros de
compensação, só têm o valor novo, porque um desfazer nunca é desfeito.

### Cair de novo

A recuperação também pode cair. A próxima começa do início e lê um log maior, com o que já foi desfeito. O redo põe um valor em cada chave, e
fazer isso duas vezes é o mesmo que uma: a recuperação é **idempotente**. O undo não desfaz de novo uma mudança que algum registro já desfaz,
então cada mudança é desfeita uma vez, não importa quantas quedas haja.

### No código

A função `recover()`, em `transactions/recovery.py`, tem as três fases nessa ordem. O `scenarios/rollback.txt` é o segundo exemplo.

## Checkpoints

Sem mais nada, uma recuperação lê o log desde o primeiro dia. Um **checkpoint** dá a ela um lugar para começar: um momento cujas mudanças
anteriores estão todas no disco.

### Como funciona

A maneira simples para todas as transações, escreve todos os blocos e escreve um registro. Esta deixa as transações continuarem:

1. escrever `<checkpoint start, active: ...>`, com as transações que não terminaram, e lembrar quais blocos têm mudanças;
2. escrever esses blocos no disco, quando convier, e garantir que estão seguros;
3. escrever `<checkpoint end>`, fazer o flush do log, e escrever num lugar fixo onde o checkpoint começou.

Uma queda no meio acha o lugar fixo ainda apontando para o checkpoint anterior, que continua verdadeiro.

O redo começa no início do checkpoint, porque as mudanças anteriores a ele estão no disco. O undo pode ter de ir mais para trás: uma transação
que estava ativa no checkpoint, e não terminou, tem mudanças antes dele. É por isso que o registro tem a lista delas.

### Exemplo resolvido

```mermaid
flowchart LR
    A["0<br/>T1 começa,<br/>muda A,<br/>confirma"] --> B["179<br/>T2 começa,<br/>muda B"] --> C["309<br/>começa o checkpoint<br/>ativas: T2"] --> D["370<br/>T2 muda C"] --> E["452<br/>termina o<br/>checkpoint"] --> F["502<br/>T3 começa,<br/>muda D,<br/>confirma"] --> G["queda"]
```

A recuperação refaz a partir de 309: a mudança de C e a de D. Ela desfaz as mudanças de T2, C e depois B, e a de B está antes do checkpoint, então
ela lê a partir de 179. Os registros de T1 nunca são lidos.

### Custo

Sejam $u$ as mudanças entre dois checkpoints. O redo repete no máximo cerca de $u$ mudanças, em vez de todas desde o começo do log. Os checkpoints
escrevem blocos que, sem eles, seriam escritos mais tarde, ou menos vezes. Depois de 999 transações com duas mudanças cada, o `costs` conta
1.999 mudanças repetidas sem checkpoints e 199 com um a cada 100 transações, por 17 blocos a mais escritos antes da queda, em 1.579.

### No código

As funções `start_checkpoint()` e `end_checkpoint()`, em `transactions/engine.py`, separadas para que um cenário possa pôr outros passos entre elas.

## Escalas e conflitos

Uma **escala** é a ordem em que acontecem os passos de algumas transações. `r1(A)` é uma leitura de A por T1, `w2(A)` uma escrita de T2, e `c1` um
commit. Dois passos estão em **conflito** quando são de transações diferentes, na mesma chave, e pelo menos um deles escreve: a ordem deles
importa. Duas leituras não estão em conflito.

Uma escala é **serializável por conflito** quando alguma ordem serial, com as transações uma depois da outra, tem todos os conflitos na mesma
ordem. Para descobrir, desenhe o **grafo de precedência**: uma aresta de T1 para T2 para cada conflito em que o passo de T1 vem primeiro. A escala
é serializável por conflito quando o grafo não tem ciclo, e aí qualquer ordem que respeite as arestas é uma resposta.

### Exemplo resolvido

Há dez pães, e dois clientes levam três e quatro. Sem nenhum controle:

```text
r1(loaves)=10  r2(loaves)=10  w1(loaves)=7  w2(loaves)=6  c1  c2
```

Saíram sete pães, e o banco diz que seis ainda estão lá. A atualização de T1 foi **perdida**. No grafo, `r1` antes de `w2` dá T1 -> T2, e `r2`
antes de `w1` dá T2 -> T1:

```mermaid
flowchart LR
    T1 -->|"r1 antes de w2"| T2
    T2 -->|"r2 antes de w1"| T1
```

Um ciclo: T1 teria de vir antes de T2 e depois dela.

### No código

As funções `conflicts()`, `precedence_graph()` e `serial_order()`, em `transactions/schedule.py`. O comando `schedule` as mostra para qualquer
escala.

## O bloqueio em duas fases

Uma trava **compartilhada** (S) permite ler uma chave, e uma **exclusiva** (X) permite escrevê-la:

| | pede S | pede X |
|---|---|---|
| **outra tem S** | continua | espera |
| **outra tem X** | espera | espera |

Só as travas não bastam. Se T1 trava A, a escreve, solta a trava e depois trava B, outra transação pode ver o A novo e o B antigo. O **bloqueio em
duas fases** (2PL) proíbe isso: uma transação pega travas numa primeira fase e as solta numa segunda, e depois de soltar a primeira não pega mais
nenhuma.

Por que funciona? Ponha as transações na ordem do momento em que cada uma tem todas as suas travas. Se um passo de T1 está em conflito com um passo
posterior de T2, T2 pegou a trava dela depois que T1 a soltou, então T1 teve todas as suas travas antes de T2. Toda aresta do grafo vai para a frente
nessa ordem, então não há ciclo.

A forma **estrita** guarda as travas exclusivas até o fim da transação. Ela acrescenta algo que a forma simples não tem: ninguém lê nem muda o que
uma transação escreveu antes que ela confirme, então desfazê-la não estraga o trabalho de outra. O undo da recuperação depende disso. O motor daqui
guarda também as travas compartilhadas até o fim, o que se chama de **rigoroso**.

### Exemplo resolvido

Os dois clientes outra vez, agora com travas. T2 pede S enquanto T1 tem X, e espera. O que é feito é serial:

```text
T1         T2
r1 = 10                 T1 tem S
w1 = 7                  T1 tem X
           r2 espera    T1 tem X, depois T2 S
c1                      T2 tem S
           r2 = 7
           w2 = 3       T2 tem X
           c2
```

Sobram três pães, como deve ser.

### O que custa

O 2PL nunca deixa acontecer uma escala errada, e também atrasa algumas certas. Para duas transferências que leem e escrevem as mesmas duas contas, há
$\binom{10}{5} = 252$ maneiras de misturar os passos, com os commits. O `census` roda todas:

| Escalas | |
|---|---:|
| serializáveis por conflito | 56 |
| feitas pelo 2PL estrito na ordem pedida | 2, as duas seriais |
| com algo que esperou | 110 |
| com um deadlock | 140 |
| resultados que não são serializáveis | 0 |

Essas transferências foram escolhidas para atrapalhar uma à outra. Transações que mexem em chaves diferentes não esperam nada.

## Deadlocks

T1 tem A e espera por B, e T2 tem B e espera por A. Ninguém continua. Duas leitoras da mesma chave que querem as duas escrevê-la estão na mesma
situação.

O **grafo de espera** tem uma aresta de cada transação que espera para cada uma por quem ela espera. Há um deadlock quando ele tem um ciclo, então
basta procurar um cada vez que alguém começa a esperar. Aí uma transação do ciclo, a vítima, é desfeita, e as travas dela deixam as outras
continuarem. Escolher a mais nova perde menos trabalho na maioria dos casos. A aplicação começa a vítima de novo.

### Exemplo resolvido

```text
T1         T2                        travas
w1(A)                                A: T1 X
           w2(B)                     A: T1 X; B: T2 X
r1(B) espera                         A: T1 X; B: T2 X, depois T1 S
           r2(A) espera              A: T1 X, depois T2 S; B: T2 X, depois T1 S
```

```mermaid
flowchart LR
    T1 -->|"espera por B"| T2
    T2 -->|"espera por A"| T1
```

T2 é a mais nova. A mudança dela em B é desfeita, com um registro de compensação como em qualquer abort, e T1 ganha a trava de B na hora.

### No código

As funções `LockManager.waits_for()` e `find_cycle()`, em `transactions/locks.py`, e `Scheduler._break_deadlocks()`, em `transactions/scheduler.py`.
A `find_cycle()` acha também os ciclos do grafo de precedência. As outras saídas para um deadlock, com threads e mutexes, estão em
[sincronização de threads](../../operating-systems/notes/synchronisation.pt-BR.md).

## Erros comuns

- **Testar uma recuperação com uma queda que não perde nada.** Se o "disco" do teste é o mesmo objeto que o motor estava mudando, toda escrita
  sobrevive, e uma regra quebrada não aparece. Diga o que está seguro e o que não está, e jogue o resto fora.
- **Desfazer no fim tudo o que não tem commit.** Uma transação que desistiu antes da queda já foi desfeita, e outras podem ter mudado as mesmas
  chaves depois dela.
- **Desfazer para a frente.** Com duas mudanças da mesma chave, o valor mais antigo tem de ser o último a voltar.
- **Escrever o fim de um checkpoint antes que os blocos dele estejam seguros.** A recuperação começa então depois de mudanças que não estão em lugar
  nenhum.
- **Soltar uma trava assim que a chave foi lida.** Cada chave está certa sozinha, e a transação vê uma mistura.
- **Tomar um deadlock por um erro do banco.** Ele é um resultado normal do uso de travas, e o programa que pediu precisa estar pronto para começar a
  transação de novo.

## Confira

1. No exemplo resolvido do log, a queda vem logo antes que `<T1 commit>` esteja seguro, e os registros anteriores a ele estão. Quanto valem A e B
   depois da recuperação? Experimente: `crash-test crash-and-recovery` mostra todos os pontos.
2. Um buffer escreve todo bloco mudado no commit, e também pode escrever blocos antes dele. De qual dos dois, undo ou redo, a recuperação dele
   precisa?
3. O checkpoint do exemplo não tem a lista das transações ativas. Qual valor fica errado depois da recuperação?
4. `r1(A) w2(A) w2(B) r1(B)` é serializável por conflito? E `r1(A) w2(A) r3(B) w1(B)`? Compare com o comando `schedule`.
5. Três transações leem e escrevem A, B e C em círculo: `r1(A) w1(B) r2(B) w2(C) r3(C) w3(A)`. Ache uma ordem em que todas esperam umas pelas outras,
   e depois veja quantas são com o `census`.
6. Rode `crash-test --break sync-at-checkpoint` e pegue a primeira linha errada. Qual mudança se perdeu, e por que o redo não a traz de volta?

## Referências

Os ISBNs e os DOIs, e onde cada entrada foi conferida, estão nas
[referências de bancos de dados](../../docs/references/databases.md).

- SILBERSCHATZ, A.; KORTH, H. F.; SUDARSHAN, S. Sistema de banco de dados. 5. ed. Elsevier, 2006. Para transações, controle de concorrência e
  recuperação, com um capítulo para cada.
- GARCIA-MOLINA, H.; ULLMAN, J. D.; WIDOM, J. Database systems: the complete book. 2nd ed. Pearson Prentice Hall, 2009. Para logs de undo, de redo e
  de undo/redo comparados, e checkpoints com transações em andamento.
- RAMAKRISHNAN, R.; GEHRKE, J. Sistemas de gerenciamento de banco de dados. 3. ed. McGraw-Hill, 2008. Para o bloqueio em duas fases, os deadlocks e a
  recuperação ARIES.
- HAERDER, T.; REUTER, A. Principles of transaction-oriented database recovery. ACM Computing Surveys, 15(4), 1983. Para steal, force e o nome ACID.
- MOHAN, C. et al. ARIES: a transaction recovery method supporting fine-granularity locking and partial rollbacks using write-ahead logging. ACM
  Transactions on Database Systems, 17(1), 1992. Para repetir a história e os registros de compensação.
- ESWARAN, K. P.; GRAY, J. N.; LORIE, R. A.; TRAIGER, I. L. The notions of consistency and predicate locks in a database system. Communications of the
  ACM, 19(11), 1976. Para o bloqueio em duas fases, e a demonstração de que ele basta.
