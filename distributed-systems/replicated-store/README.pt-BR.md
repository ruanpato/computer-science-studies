[English](README.md) · **Português**

# Armazenamento chave-valor replicado

Uma simulação de um armazenamento de chaves e valores com várias cópias, ou réplicas, e do que os clientes dele veem quando
réplicas caem e a rede se divide. As cópias ficam juntas por um primário com reservas, síncrono ou não, ou por quóruns com N, R
e W. As operações dos clientes são registradas, e um verificador que não sabe nada das réplicas diz que leituras deram valores
velhos, que escritas se perderam e se o histórico é linearizável.

| | |
|---|---|
| Área | [Sistemas distribuídos](../README.pt-BR.md) |
| Linguagem e ferramentas | Go 1.27, só a biblioteca padrão; `gofmt`, `go vet`, `go test` |
| Roda em | `go` |

O trabalho é em Go porque roda na rede simulada dos [relógios lógicos](../logical-clocks/README.pt-BR.md), que é um pacote em Go,
e usa a eleição do valentão deles para escolher o primário.

## O que pede

Manter cópias dos mesmos dados, e descobrir o que se pode prometer sobre elas:

- um armazenamento chave-valor em várias réplicas, com um primário e reservas, síncrono e assíncrono;
- o mesmo com quóruns: N, R e W configuráveis, e uma versão para cada valor;
- falhas a partir de uma semente: quedas, mensagens perdidas, e uma rede que se divide;
- o histórico do que os clientes fizeram e viram;
- uma verificação desses históricos em busca de valores velhos e de escritas perdidas, e se R + W > N os evita.

## Como rodar

### Em container

Na raiz do repositório (o [guia de execução](../../docs/running.pt-BR.md) explica a preparação da primeira vez):

```sh
./run distributed-systems/replicated-store test                             # gofmt, go vet e todos os testes
./run distributed-systems/replicated-store demo                             # onze cenas, sem entrada
./run distributed-systems/replicated-store run run --r 1 --w 1              # clientes e falhas aleatórios, e o que deu errado
./run distributed-systems/replicated-store run run write:alice:x=soup@10 read:bob:x@40 --log  # um roteiro, com cada mensagem
./run distributed-systems/replicated-store run sweep                        # cada R e W, em muitas execuções aleatórias
./run distributed-systems/replicated-store run compare                      # primário e quóruns lado a lado
./run distributed-systems/replicated-store run check "alice:x=soup@3-9" "bob:x?@12-15"        # um histórico seu
./run distributed-systems/replicated-store shell                            # um terminal na imagem go
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos.

### Nativo

Com o Go 1.27 ou mais novo, a partir desta pasta. O módulo pega a rede em `../logical-clocks`, e por isso essa pasta também
precisa estar lá.

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | Go de [go.dev/dl](https://go.dev/dl/) ou do gerenciador de pacotes | `go test ./...`, `go run ./cmd/replicas demo`, `go build -o build/replicas ./cmd/replicas` |
| macOS | Go de go.dev/dl ou do Homebrew (`brew install go`) | os comandos do Linux |
| Windows | Go de go.dev/dl ou `winget install GoLang.Go` | `go test ./...`, `go run ./cmd/replicas demo`, `go build -o build\replicas.exe ./cmd/replicas` |

Os comandos foram conferidos dentro do contêiner, e não nativamente em nenhum sistema.

### Comandos

```text
run          uma execução: o que cada cliente fez e viu, e que promessas foram cumpridas
sweep        cada escolha de R e W, em muitas execuções aleatórias: quais delas dão valores velhos
compare      primário e quóruns lado a lado: respostas, valores velhos, escritas perdidas e tempo
check        verifica um histórico que você mesmo escreve, como alice:x=soup@3-9 bob:x?soup@12-15
```

`run` recebe o armazenamento com `--store quorum`, `--store sync` (síncrono) ou `--store async` (assíncrono), e `--n`, `--r`,
`--w`. Sem eventos, os clientes leem e escrevem ao acaso, réplicas caem e a rede se divide, a partir de `--seed`. Com eventos, ele
segue um roteiro:

```text
write:CLIENTE:CHAVE=VALOR@TEMPO   o cliente escreve
read:CLIENTE:CHAVE@TEMPO          o cliente lê
crash:QUEM@TEMPO                  QUEM para sem dizer nada
restart:QUEM@TEMPO                QUEM começa de novo
split:QUEM,QUEM/QUEM,QUEM@TEMPO   nenhuma mensagem passa entre os grupos
heal@TEMPO                        a rede está inteira de novo
```

As réplicas são `r1`, `r2` e assim por diante, e qualquer outro nome é um cliente. No fim a rede está inteira, todas as réplicas
estão de pé, e um auditor lê cada chave de todas elas. O que ele não encontra está perdido.

O status de saída de `run` e de `check` é 1 quando o histórico não é linearizável, e o de `sweep` quando R + W > N não cumpriu a
promessa. Ele é 2 depois de um engano. As cores desligam com `--no-color` ou com a variável `NO_COLOR`.

### Exemplo

A rede se divide, e uma escrita e uma leitura precisam de uma réplica cada:

```text
$ replicas run --r 1 --w 1 split:alice,r1/bob,r2,r3@5 write:alice:x=soup@10 read:bob:x@40 heal@60
  client   does              from  to  when
  ───────────────────────────────────────────────────────────────────────────────────────
  alice    x = soup            10  30  ├───────────────────────┤
  bob      reads x: nothing    40  50                                      ├────────────┤
  auditor  reads x: soup               at the end, from all the replicas

  1 of 1 writes and 1 of 1 reads had an answer
✘ a read gave an old value:
    bob read x: nothing (40 to 50), after alice wrote x=soup (10 to 30)
✔ no write is lost
✘ not linearizable: no order of these 2 operations explains what they saw
  ...
```

A leitura de bob não encontrou nada, depois que a escrita de alice já tinha resposta.

## Conceitos

### As promessas

Cada chave é um registrador: uma escrita o define, e uma leitura o devolve. Uma operação dura do seu início até a resposta, e o
efeito dela está em algum ponto no meio. O verificador procura três coisas, da mais fraca à mais forte:

- **Uma escrita perdida:** ela teve resposta, nenhuma escrita posterior tomou o lugar dela, e no fim nenhuma réplica a devolve.
- **Um valor velho:** uma leitura dá um valor que já estava substituído quando ela começou. Com precisão: a escrita do valor
  terminou antes de outra escrita começar, e essa outra terminou antes de a leitura começar.
- **Não linearizável:** não existe uma ordem de todas as operações que respeite os tempos delas e em que cada leitura dê o valor
  da última escrita antes dela. Os dois casos acima são casos deste, e há outros.

Uma escrita sem resposta pode ter acontecido ou não, e ainda pode acontecer. Por isso ninguém é obrigado a vê-la, e quem a vê tem
razão.

### Um primário e reservas

Uma réplica, o primário, recebe todas as escritas e as passa adiante. As outras são as reservas. Quando o primário cai, a
[eleição do valentão](../logical-clocks/README.pt-BR.md#a-eleição-do-valentão) escolhe o próximo.

```mermaid
sequenceDiagram
    participant alice
    participant r3 as r3, primário
    participant r2 as r2, reserva
    alice->>r3: WRITE x=soup
    Note over r3: assíncrono: responde aqui
    r3->>r2: PUT x=soup v1
    r2->>r3: STORED
    Note over r3: síncrono: responde aqui
    r3->>alice: DONE
```

**Assíncrono:** o primário responde na hora. Se ele cai antes de as reservas terem a escrita, o próximo primário não sabe dela.
**Síncrono:** ele responde quando *todas* as reservas têm a escrita. Então qualquer réplica que vire o primário tem todas as
escritas que tiveram resposta, também quando há dois primários por um tempo. O preço é que nenhuma escrita tem resposta enquanto
falta uma reserva.

### Quóruns

Todas as réplicas são iguais. Uma escrita vai a todas as N e está feita quando W a têm. Uma leitura pergunta a todas as N e fica com
a mais nova das primeiras R respostas. Se R + W > N, as R e as W têm uma réplica em comum:

```mermaid
flowchart LR
    W(["uma escrita, W = 2"]) --> r1
    W --> r2
    R(["uma leitura, R = 2"]) --> r2
    R --> r3
    r1["r1: soup v2"]
    r2["r2: soup v2"]
    r3["r3: tea v1"]
```

"Mais nova" precisa de uma versão. Um cliente que escreve pergunta primeiro a R réplicas pela delas, e usa o número seguinte. O
número do próprio cliente decide quando duas são iguais.

**O que R + W > N promete aqui, e sob que condições.** Uma leitura dá a última escrita que teve resposta antes de ela começar, ou uma
mais nova. Isso precisa de tudo o que segue, e o programa pode tirar cada coisa:

| Condição | Sem ela |
|---|---|
| as versões crescem de uma escrita para a seguinte: a versão vem de R réplicas | `--clocks --skew 80`: a versão é a hora no relógio de um cliente, e uma escrita posterior de um relógio atrasado é jogada fora |
| as réplicas lembram depois de uma queda | `--forgetful`: a réplica em comum pode ter esquecido |
| R e W são sempre contados entre as mesmas N réplicas | não simulado: aqui elas nunca mudam |

### R + W > N não é linearizável

A condição não diz nada sobre escritas que só aconteceram pela metade. Alice escreve *soup* por cima de *tea*, e cai quando uma
réplica a tem:

```text
$ replicas run --r 2 --w 2 write:alice:x=tea@10 write:alice:x=soup@50 split:alice,r1/bob,carol,r2,r3@62 crash:alice@64 split:bob,r1,r2/carol,r3@70 read:bob:x@80 split:carol,r2,r3/bob,r1@105 read:carol:x@110
  client   does           from         to  when
  ───────────────────────────────────────────────────────────────────────────────────────────
  alice    x = tea          10         30  ├───────┤
  alice    x = soup         50  no answer                   ├───────────────────────────────→
  bob      reads x: soup    80         90                                 ├───┤
  carol    reads x: tea    110        120                                              ├────┤
  ...
✔ no read gave an old value
✔ no write is lost
✘ not linearizable: no order of these 4 operations explains what they saw
```

Bob pergunta a r1 e r2, e lê *soup*. Carol começa depois dele, pergunta a r2 e r3, e lê *tea*. Ninguém deixou de ver uma escrita com
resposta, e por isso a promessa vale. Mas o registrador voltou de *soup* para *tea*, o que uma cópia só nunca faz. O mesmo acontece
enquanto uma escrita lenta está a caminho, sem queda nenhuma.

O remédio é uma leitura que escreve: com `--write-back`, bob leva o *soup* a W réplicas antes de entregá-lo a alguém, e carol o
encontra. Com isso, nenhuma execução dos testes deu errado.

A explicação completa, com o argumento de cada afirmação, está em [Replicação e
consistência](../notes/replication-and-consistency.pt-BR.md).

## Os históricos observados

**Cada R e W com três réplicas**, com `replicas sweep`: 200 execuções para cada linha, com quatro clientes, duas chaves, quatro quedas
e três divisões em 3000 tiques.

| R | W | R + W > 3 | Leituras respondidas | Escritas respondidas | Valores velhos | Escritas perdidas | Execuções não linearizáveis |
|---:|---:|---|---:|---:|---:|---:|---:|
| 1 | 1 | não | 99,6 % | 99,3 % | 1154 | 15 | 195 |
| 1 | 2 | não | 99,6 % | 96,0 % | 512 | 6 | 175 |
| 1 | 3 | sim | 99,6 % | 82,6 % | 0 | 0 | 85 |
| 2 | 1 | não | 97,5 % | 96,8 % | 34 | 2 | 26 |
| 2 | 2 | sim | 97,7 % | 95,8 % | 0 | 0 | 6 |
| 2 | 3 | sim | 97,6 % | 82,6 % | 0 | 0 | 0 |
| 3 | 1 | sim | 87,4 % | 86,3 % | 0 | 0 | 0 |
| 3 | 2 | sim | 87,7 % | 85,1 % | 0 | 0 | 0 |
| 3 | 3 | sim | 88,2 % | 81,3 % | 0 | 0 | 0 |

Onde R = N, um valor que uma leitura viu é visto por todas as seguintes, porque todas perguntam às mesmas réplicas. Com R = 2 e W = 3 o
mesmo erro de R = W = 2 é possível, e raro: nenhuma destas execuções o tem.

**Disponibilidade contra consistência**, com `replicas compare`, no mesmo tipo de problema:

| Armazenamento | Leituras respondidas | Escritas respondidas | Tiques, leitura e escrita | Valores velhos | Escritas perdidas | Execuções não linearizáveis |
|---|---:|---:|---:|---:|---:|---:|
| primário, assíncrono, leituras nele | 99,0 % | 95,9 % | 36, 33 | 347 | 7 | 112 |
| primário, assíncrono, leituras em qualquer réplica | 99,3 % | 94,4 % | 32, 37 | 312 | 2 | 124 |
| primário, síncrono, leituras nele | 98,8 % | 79,2 % | 39, 80 | 0 | 0 | 25 |
| primário, síncrono, leituras em qualquer réplica | 99,3 % | 77,7 % | 32, 82 | 0 | 0 | 30 |
| quóruns, R=1 W=1 | 99,6 % | 99,3 % | 23, 44 | 1154 | 15 | 195 |
| quóruns, R=1 W=1, reparo | 99,7 % | 99,2 % | 23, 44 | 995 | 17 | 195 |
| quóruns, R=2 W=2 | 97,7 % | 95,8 % | 35, 61 | 0 | 0 | 6 |
| quóruns, R=2 W=2, leitura que escreve | 97,3 % | 95,7 % | 36, 62 | 0 | 0 | 0 |

- Os armazenamentos que respondem a quase tudo dão valores velhos e perdem escritas.
- Um primário síncrono é tão cuidadoso quanto W = N com R = 1, e tem os mesmos buracos: uma escrita inacabada que um primário já
  mostrou pode faltar no seguinte.
- **O reparo na leitura** manda o valor novo às réplicas que responderam a uma leitura com um velho. Ele deixa os valores velhos um
  pouco mais raros, e não promete nada.
- Uma leitura que escreve custa pouco, porque quase sempre W réplicas já têm o valor.

Os números vêm da semente 1, e os mesmos comandos os dão de novo. `--crashes 0` deixa só as divisões, e `--loss 0.1` também perde
mensagens.

## Testes

```sh
./run distributed-systems/replicated-store test
```

- **O verificador** ([history_test.go](history/history_test.go)): 19 históricos cuja resposta se vê à mão, e 30.000 aleatórios de até 7
  operações, comparados com uma busca que tenta todas as ordens. Um histórico com um valor velho, uma escrita perdida ou um valor
  inventado nunca é linearizável, e a parte impressa como motivo nunca é maior do que precisa.
- **As promessas** ([sim_test.go](sim/sim_test.go)): milhares de execuções aleatórias com quedas, divisões e mensagens perdidas, para 1 a 4
  réplicas e cada R e W. Com R + W > N não há valor velho nem escrita perdida. Com a leitura que escreve, cada execução é
  linearizável. Um primário síncrono não perde nada, onde quer que os clientes leiam. Cada uma destas tem o seu oposto:
  armazenamentos sem a condição são pegos.
- **O que ainda tem resposta** quando falta uma réplica, para cada tipo de armazenamento.
- **As réplicas de um primário ficam iguais** quando os problemas acabam, também quando mensagens se perdem.
- **Uma escrita acontece uma vez**, também quando a resposta se perde ou o primário cai no meio.
- **O número de mensagens** de uma operação, contra uma fórmula.
- **Roteiros com resultado conhecido, os comandos e a demonstração** ([cli_test.go](internal/cli/cli_test.go)).

O verificador e as réplicas não dividem código: [history](history) só lê o que os clientes escreveram no registro.

## Limitações

- As réplicas são valores num programa só, numa rede simulada. Os discos delas nunca falham, e nunca perdem a última escrita.
- O número de réplicas nunca muda, e nenhuma é trocada por outra.
- A eleição usa um limite certo para o atraso de uma mensagem. Quando mensagens se perdem, ou a rede se divide, pode haver dois
  primários mesmo assim.
- Não há acordo sobre uma ordem das escritas, como no Raft ou no Paxos. Um primário síncrono espera por todas as reservas, e nunca
  segue sem uma que caiu.
- Duas escritas ao mesmo tempo: uma ganha, e a outra some. Isso é correto para um registrador, e não conta como perda. Não há
  contadores, transações sobre várias chaves nem remoção.
- Cada cliente faz uma operação por vez, e desiste depois de 15 vezes o maior atraso.
- A busca por uma ordem leva tempo exponencial no pior caso. Ela serve para históricos com poucas operações ao mesmo tempo, como os
  daqui.
- Uma execução sem erro não mostra nada sobre a próxima. O argumento de por que R + W > N funciona está no texto de conceitos; as
  execuções só procuram buracos nele.

## Além do enunciado

- **Uma verificação de linearizabilidade,** com as poucas operações que mostram o erro, nenhuma delas supérflua: `replicas check`.
- **Leituras que escrevem de volta,** que tornam os quóruns linearizáveis: `--write-back`.
- **Reparo na leitura** e o efeito dele sobre os valores velhos: `replicas compare`.
- **Uma tabela de disponibilidade contra consistência** para cada tipo de armazenamento: `replicas compare --crashes 0`.
- **O que R + W > N supõe sem dizer:** relógios que discordam com `--clocks --skew 80`, e réplicas que esquecem com `--forgetful`. O
  `replicas sweep` aceita os dois.
- **Troca de primário com uma eleição de verdade,** a dos [relógios lógicos](../logical-clocks/README.pt-BR.md).

## Referências

- GIFFORD, D. K. Weighted voting for replicated data. In: Proceedings of the 7th ACM Symposium on Operating Systems
  Principles, 1979. DOI 10.1145/800215.806583.
- HERLIHY, M. P.; WING, J. M. Linearizability: a correctness condition for concurrent objects. ACM Transactions on
  Programming Languages and Systems, 12(3), 1990. DOI 10.1145/78969.78972.
- WING, J. M.; GONG, C. Testing and verifying concurrent objects. Journal of Parallel and Distributed Computing, 17(1–2),
  1993. DOI 10.1006/jpdc.1993.1015.
- ATTIYA, H.; BAR-NOY, A.; DOLEV, D. Sharing memory robustly in message-passing systems. Journal of the ACM, 42(1), 1995.
  DOI 10.1145/200836.200869.
- GILBERT, S.; LYNCH, N. Brewer's conjecture and the feasibility of consistent, available, partition-tolerant web services.
  ACM SIGACT News, 33(2), 2002. DOI 10.1145/564585.564601.
- DECANDIA, G. et al. Dynamo: Amazon's highly available key-value store. In: Proceedings of the 21st ACM SIGOPS Symposium on
  Operating Systems Principles, 2007. DOI 10.1145/1294261.1294281.
- COULOURIS, G.; DOLLIMORE, J.; KINDBERG, T. Sistemas distribuídos: conceitos e projeto. 4. ed. Bookman, 2007.
- TANENBAUM, A. S.; VAN STEEN, M. Sistemas distribuídos: princípios e paradigmas. 2. ed. Pearson, 2007.

Onde e quando cada entrada foi conferida está nas [referências de sistemas
distribuídos](../../docs/references/distributed-systems.md).
