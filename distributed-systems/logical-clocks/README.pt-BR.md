[English](README.md) · **Português**

# Relógios lógicos e eleição de líder

Uma simulação de processos que só conversam por mensagens. Ela dá a cada evento o valor de um relógio de Lamport e o de um
relógio vetorial, mostra que eventos aconteceram antes de quais, e deixa os processos escolherem um líder enquanto alguns
deles caem. A rede é um pacote próprio: o tempo é simulado e os atrasos vêm de uma semente, de modo que uma execução pode ser
repetida, evento por evento.

| | |
|---|---|
| Área | [Sistemas distribuídos](../README.pt-BR.md) |
| Linguagem e ferramentas | Go 1.27, só a biblioteca padrão; `gofmt`, `go vet`, `go test` |
| Roda em | `go` |

O trabalho é em Go, como o [broker](../pubsub-broker/README.pt-BR.md) e a [tabela hash](../chord/README.pt-BR.md) da área,
para que os próximos trabalhos possam importar a rede dele.

## O que pede

Simular processos que trocam mensagens, e o que eles podem saber sobre o tempo:

- uma rede de processos com um atraso para cada mensagem, sorteado a partir de uma semente;
- relógios de Lamport, e a ordem total dos eventos que resulta deles;
- relógios vetoriais, e para cada par de eventos se um aconteceu antes do outro ou nenhum dos dois;
- a eleição do valentão (*Bully*), com processos que caem e começam de novo;
- uma linha do tempo dos eventos com os valores dos relógios, e um diagrama de espaço e tempo.

## Como rodar

### Em container

Na raiz do repositório (o [guia de execução](../../docs/running.pt-BR.md) explica a preparação da primeira vez):

```sh
./run distributed-systems/logical-clocks test                                        # gofmt, go vet e todos os testes
./run distributed-systems/logical-clocks demo                                        # doze cenas, sem entrada
./run distributed-systems/logical-clocks run timeline                                # três processos que conversam ao acaso
./run distributed-systems/logical-clocks run relations                               # antes, depois ou concorrentes
./run distributed-systems/logical-clocks run diagram --svg build/run.svg --until 100 # o diagrama de espaço e tempo
./run distributed-systems/logical-clocks run election crash:5@150 restart:5@400      # um líder que some e volta
./run distributed-systems/logical-clocks run storm                                   # muitas eleições com quedas aleatórias
./run distributed-systems/logical-clocks run messages                                # o valentão contra o anel
./run distributed-systems/logical-clocks shell                                       # um terminal na imagem go
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. O desenho fica em `build/`, dentro desta pasta; um
navegador o abre.

### Nativo

Com o Go 1.27 ou mais novo, a partir desta pasta:

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | Go de [go.dev/dl](https://go.dev/dl/) ou do gerenciador de pacotes | `go test ./...`, `go run ./cmd/clocks demo`, `go build -o build/clocks ./cmd/clocks` |
| macOS | Go de go.dev/dl ou do Homebrew (`brew install go`) | os comandos do Linux |
| Windows | Go de go.dev/dl ou `winget install GoLang.Go` | `go test ./...`, `go run ./cmd/clocks demo`, `go build -o build\clocks.exe ./cmd/clocks` |

Os comandos foram conferidos dentro do contêiner, e não nativamente em nenhum sistema.

### Comandos

```text
timeline     o que aconteceu, evento por evento, com o relógio de Lamport e o vetorial de cada um
order        os mesmos eventos na ordem total que os relógios de Lamport dão
relations    que eventos aconteceram antes de quais, e quais são concorrentes (--why o2,t1: um caminho entre dois)
diagram      o diagrama de espaço e tempo: --svg ARQUIVO, ou um grafo em Mermaid
election     processos escolhem um líder, com o algoritmo do valentão ou num anel
storm        muitas eleições com quedas aleatórias, para limites certos e errados
messages     quantas mensagens uma eleição leva, o valentão contra o anel
```

Sem eventos, os quatro primeiros deixam processos conversar ao acaso. Com eventos, eles seguem um roteiro, em que os processos
são os que ele cita:

```text
do:QUEM:O_QUÊ@TEMPO            QUEM faz algo por conta própria
send:QUEM:A_QUEM:O_QUÊ@TEMPO   QUEM envia O_QUÊ a A_QUEM; com +ATRASO no fim, leva esse tempo
crash:QUEM@TEMPO               QUEM para sem uma palavra
restart:QUEM@TEMPO             QUEM começa de novo
split:QUEM,QUEM/QUEM,QUEM@TEMPO  nenhuma mensagem passa entre os grupos
heal@TEMPO                     a rede está inteira de novo
```

O `election` aceita os quatro últimos, com os números dos processos. `--seed`, `--processes`, `--delay 5-20` e outras opções
descrevem a execução, e `COMANDO --help` as lista. O status de saída é 1 quando os relógios estão errados, quando uma eleição
não termina com o processo mais alto como líder, ou quando alguém tomou a liderança abaixo de um processo que estava de pé. É
2 depois de um engano. As cores se desligam com `--no-color` ou com a variável `NO_COLOR`.

### Exemplo

```text
$ clocks timeline do:otter:naps@1 send:otter:wombat:soup@2+3 do:tapir:hums@3 do:wombat:hums@4 send:wombat:tapir:thanks@6+4 do:otter:hums@8
  time  o w t  what happens                            event  Lamport  vector
  ────────────────────────────────────────────────────────────────────────────
     1  ● │ │  otter naps                              o1           1  [1 0 0]
     2  ● │ │  otter sends soup to wombat              o2           2  [2 0 0]
     3  │ │ ●  tapir hums                              t1           1  [0 0 1]
     4  │ ● │  wombat hums                             w1           1  [0 1 0]
     5  │ ● │  wombat receives soup from otter (o2)    w2           3  [2 2 0]
     6  │ ● │  wombat sends thanks to tapir            w3           4  [2 3 0]
     8  ● │ │  otter hums                              o3           3  [3 0 0]
    10  │ │ ●  tapir receives thanks from wombat (w3)  t2           5  [2 3 2]
```

## Conceitos

### Causalidade

Um evento *aconteceu antes* de outro quando é um evento mais antigo do mesmo processo, quando enviou a mensagem que o outro
recebeu, ou quando uma cadeia de passos assim leva até ele. Se não há cadeia em nenhum dos sentidos, os dois são
*concorrentes*: nenhum pode ter influenciado o outro.

Este é o exemplo como diagrama de espaço e tempo, como o `clocks diagram` o imprime. Cada caixa tem o evento, o seu valor de
Lamport e o seu vetor. Um evento aconteceu antes de outro quando um caminho de setas leva até ele:

```mermaid
flowchart LR
    subgraph P0["otter"]
        e0["o1<br/>1<br/>1 0 0"]
        e1["o2<br/>2<br/>2 0 0"]
        e0 --> e1
        e6["o3<br/>3<br/>3 0 0"]
        e1 --> e6
    end
    subgraph P1["wombat"]
        e3["w1<br/>1<br/>0 1 0"]
        e4["w2<br/>3<br/>2 2 0"]
        e3 --> e4
        e5["w3<br/>4<br/>2 3 0"]
        e4 --> e5
    end
    subgraph P2["tapir"]
        e2["t1<br/>1<br/>0 0 1"]
        e7["t2<br/>5<br/>2 3 2"]
        e2 --> e7
    end
    e1 -.->|"soup"| e4
    e5 -.->|"thanks"| e7
```

### Dois relógios

Um **relógio de Lamport** é um número: um a mais que tudo o que o processo viu. Se $a$ aconteceu antes de $b$, então
$L(a) < L(b)$. O contrário não vale: o3 tem 3 e t2 tem 5, e os dois são concorrentes. Com o número do processo para desempatar,
os valores põem todos os eventos numa ordem que respeita as causas e a que todo processo consegue chegar. O `clocks order` a
imprime.

Um **relógio vetorial** tem um número para cada processo: quantos eventos dele o evento atual pode conhecer. $a$ aconteceu
antes de $b$ exatamente quando $V(a) < V(b)$, entrada por entrada. o3 tem `3 0 0` e t2 tem `2 3 2`: nenhum é menor, então são
concorrentes. O preço são $n$ números em cada mensagem.

### A eleição do valentão

Deve liderar o processo mais alto entre os que estão de pé. Quem sente falta dos sinais de vida do líder pergunta a todos os
processos acima de si. Se ninguém responde a tempo, ele lidera e avisa os que estão abaixo. Se alguém responde, esse assume, e
o primeiro espera a palavra dele, por um tempo limitado. Um processo que começa de novo convoca uma eleição, e assim o mais
alto toma a liderança de volta.

```mermaid
sequenceDiagram
    participant p1
    participant p2
    participant p3
    participant p4
    Note over p4: cai
    p1-->>p2: ELECTION
    p1-->>p3: ELECTION
    p1--xp4: ELECTION
    p2-->>p1: ANSWER
    p3-->>p1: ANSWER
    p2-->>p3: ELECTION
    p2--xp4: ELECTION
    p3-->>p2: ANSWER
    p3--xp4: ELECTION
    Note over p3: nenhuma resposta em 2D: lidera
    p3-->>p1: COORDINATOR
    p3-->>p2: COORDINATOR
```

**Ela depende de um limite conhecido.** Os processos acreditam que nenhuma mensagem leva mais que $D$ (`--limit`), e tomam um
silêncio de $2D$ por uma queda. Se isso está errado, uma eleição pode dar dois líderes, ou mais:

```text
$ clocks election --processes 4 --limit 5 crash:4@150
  time  1 2 3 4  what happens
  ─────────────────────────────────────────────────────────
   150  │ │ │ ✕  p4 crashes
   ...
   224  │ │ ●    p3 leads
   228  │ ● │    p2 leads
   ...
   233  ● │ │    p1 leads
   ...
✘ at 228, p2 took the lead although p3 was up
✘ at 233, p1 took the lead although p3 was up
✘ p3 is the highest that is up, and they do not agree: p1 follows p2, p2 follows p3, p3 follows p3
```

O mesmo acontece dos dois lados de uma rede partida, qualquer que seja o limite. Mesmo com um limite certo há uma sobreposição
curta, de no máximo $D$, quando um processo mais alto volta e o líder antigo ainda não soube dele. A promessa é sobre o fim:
quando as quedas param, todos os que estão de pé seguem o mais alto deles.

A explicação completa, com o argumento de cada passo e os exemplos resolvidos, está em [Relógios lógicos e a eleição de um
líder](../notes/logical-clocks-and-election.pt-BR.md).

## A rede para outros trabalhos

O pacote [simnet](simnet/simnet.go) não sabe nada de relógios nem de eleições. Um processo é um tipo com `Receive`, feito por
uma função que também roda depois de cada queda:

```go
w := simnet.New(simnet.Options{Seed: 1, MinDelay: 5, MaxDelay: 20, Loss: 0.1})
w.Add("otter", func(n *simnet.Node) simnet.Process { return newOtter(n) })  // n.Send, n.After, n.Do, n.Rand
w.At(100, func() { w.Crash(0) })
w.At(300, func() { w.Restart(0) })
w.Run(1000)
// w.Log tem todos os eventos, para quem confere a execução de fora
```

Ele tem quedas, recomeços, mensagens perdidas e partições. O que a função guarda fora do processo é o disco dele. Com
`Options.Stamp: clock.New(n).Stamp`, cada evento de qualquer protocolo ganha os dois relógios. Mais três pacotes são feitos
para outros trabalhos:

- [election](election/election.go): `election.New` é a parte de um processo que elege, para um processo que faz mais que isso;
- [script](script/script.go): os eventos como `crash:p3@100`, aos quais um programa acrescenta os seus;
- [term](term/term.go): as tabelas, as opções e a demonstração de um comando.

Outro módulo da área os importa com uma linha `replace` no seu `go.mod` e cita esta pasta em `uses` no seu `work.toml`. O
[armazenamento replicado](../replicated-store/README.pt-BR.md) faz isso, e o primário dele é o líder desta eleição.

## O que ele mede

**Quedas e limites**, com `clocks storm`: cinco processos, mensagens de 5 a 20 tiques, e 10 quedas ou recomeços aleatórios em
3000 tiques. Um usurpador é um processo que tomou a liderança abaixo de um que estava de pé.

| Eleição | Limite | De acordo no fim | Usurpadores em 500 execuções | Dois líderes, tiques por execução | Mensagens por execução |
|---|---:|---:|---:|---:|---:|
| valentão | 40 | 100,0 % | 0 | 10,5 | 81,6 |
| valentão | 20 | 100,0 % | 0 | 11,9 | 82,7 |
| valentão | 10 | 95,8 % | 2566 | 50,4 | 142,3 |
| valentão | 5 | 84,4 % | 7320 | 176,1 | 256,9 |
| anel | 20 | 100,0 % | 52 | 59,5 | 94,7 |
| anel | 5 | 83,2 % | 25525 | 445,2 | 5739,3 |

No anel, um processo pode voltar depois que um número já passou pelo lugar dele, e por isso há alguns usurpadores também com um
limite certo. Os heartbeats seguintes os tiram.

**Mensagens de uma eleição**, com `clocks messages`. O processo mais alto está caído, e quem percebe é o mais baixo, ou o
próximo líder:

| Processos | Valentão, mais baixo | Valentão, próximo líder | Anel, mais baixo | Anel, próximo líder |
|---:|---:|---:|---:|---:|
| 4 | 11 | 3 | 18 | 14 |
| 16 | 239 | 15 | 90 | 62 |
| 64 | 4031 | 63 | 378 | 254 |

O valentão usa cerca de $n^2$ mensagens no primeiro caso, e o anel $6n - 6$, das quais metade são confirmações. Com 64
processos, a eleição no anel leva 2522 tiques, e a do valentão 72.

Os números vêm da semente 1, e os mesmos comandos os dão de novo.

## Testes

```sh
./run distributed-systems/logical-clocks test
```

- **Os relógios contra as causas** ([clock_test.go](clock/clock_test.go)): 150 execuções aleatórias com 1 a 6 processos, em que
  mensagens se ultrapassam e se perdem e processos caem e recomeçam. O teste acha todos os caminhos causais a partir do processo
  e das mensagens de cada evento, com um fecho sobre o grafo inteiro e sem nenhum relógio. Em cada par de eventos, um caminho
  implica um valor de Lamport menor, e os vetores dizem antes, depois ou concorrentes exatamente como os caminhos. A ordem total
  põe cada evento depois das suas causas. Relógios que esquecem o valor numa queda falham, como devem.
- **As eleições** ([election_test.go](election/election_test.go)): 3000 histórias aleatórias para cada algoritmo, com 1 a 8
  processos e até 29 quedas e recomeços em qualquer momento, também durante uma eleição, e algumas em que todos caem. No fim,
  todos os que estão de pé seguem o mais alto deles, dentro de um prazo, e depois disso nada se move. No valentão, nenhum
  processo lidera abaixo de um que está de pé. Um limite errado dá, sim, usurpadores, e uma rede partida dá dois líderes.
- **O número de mensagens** de uma eleição, para 3 a 12 processos, contra uma fórmula.
- **A rede** ([simnet_test.go](simnet/simnet_test.go)): a mesma semente dá a mesma execução; atrasos, empates, mensagens
  perdidas, quedas, temporizadores de uma vida anterior, e partições.
- **A linguagem dos eventos** ([script_test.go](script/script_test.go)), com um evento de outro programa.
- **Os comandos e a demonstração** ([cli_test.go](internal/cli/cli_test.go)).

Um teste aleatório que falha imprime a semente. Nenhum teste olha um relógio de parede.

## Limitações

- Os processos são valores em um só programa, que executa um evento por vez. Eles não levam tempo para agir sobre uma mensagem.
- As eleições não prometem nada enquanto o limite do atraso não vale, e contam com que nenhuma mensagem se perca entre dois
  processos de pé. Não há eleição com maioria.
- Todos os processos sabem desde o começo quantos são e os seus números.
- Os relógios sobrevivem a uma queda, como se estivessem num disco. Não se simula como gravá-los lá antes de cada mensagem.
- Um vetor tem uma entrada para cada processo, também para um que nunca volta.
- A ordem total é calculada a partir do registro inteiro. Um processo que quisesse agir segundo ela teria de esperar até que
  nenhum evento anterior pudesse chegar, e ninguém faz isso aqui.
- As faixas da linha do tempo servem para até 20 processos. O grafo em Mermaid mostra a ordem das causas, e não o tempo; o SVG
  mostra o tempo.

## Além do enunciado

- **Uma eleição num anel,** com confirmações e processos que são pulados, comparada com o valentão:
  `clocks election --algorithm ring --processes 4 crash:4@150` e `clocks messages`.
- **Um diagrama de espaço e tempo tirado do registro de uma execução,** em SVG com dicas, para temas claro e escuro: `clocks
  diagram --svg build/run.svg`, e `clocks election crash:5@150 --svg build/election.svg`.
- **Um experimento sobre o limite** do atraso: `clocks storm --limits 40,20,10,5`.
- **O caminho entre dois eventos,** ou por que não há nenhum: `clocks relations --why o2,t1`.
- **Uma linguagem de eventos** para montar qualquer situação, também uma rede partida.

## Referências

- LAMPORT, L. Time, clocks, and the ordering of events in a distributed system. Communications of the ACM, 21(7), 1978.
  DOI 10.1145/359545.359563.
- FIDGE, C. Logical time in distributed computing systems. Computer, 24(8), 1991. DOI 10.1109/2.84874.
- GARCIA-MOLINA, H. Elections in a distributed computing system. IEEE Transactions on Computers, C-31(1), 1982.
  DOI 10.1109/TC.1982.1675885.
- CHANG, E.; ROBERTS, R. An improved algorithm for decentralized extrema-finding in circular configurations of processes.
  Communications of the ACM, 22(5), 1979. DOI 10.1145/359104.359108.
- COULOURIS, G.; DOLLIMORE, J.; KINDBERG, T. Sistemas distribuídos: conceitos e projeto. 4. ed. Bookman, 2007.
- TANENBAUM, A. S.; VAN STEEN, M. Sistemas distribuídos: princípios e paradigmas. 2. ed. Pearson, 2007.

Onde e quando cada entrada foi conferida está nas [referências de sistemas
distribuídos](../../docs/references/distributed-systems.md).
