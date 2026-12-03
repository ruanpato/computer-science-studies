[English](README.md) · **Português**

# Broker de publicação/assinatura com aparelhos simulados

Um broker MQTT 3.1.1 escrito a partir da especificação, com um spa para capivaras em volta: sensores que publicam leituras,
um nó de borda que as transforma em resumos, e um painel. Ele mostra o que um broker de mensagens desacopla, o que custa
"pelo menos uma vez" quando uma confirmação se perde, e o que um destinatário faz com uma mensagem que vem duas vezes.

| | |
|---|---|
| Área | [Sistemas distribuídos](../README.pt-BR.md) |
| Linguagem e ferramentas | Go 1.27, só a biblioteca padrão; `gofmt`, `go vet`, `go test -race` |
| Roda em | `go`, com o serviço `mqtt` (Mosquitto), que os testes comparam com este broker |

O trabalho é em Go porque um broker é sobretudo goroutines que esperam uma rede, e a biblioteca padrão tem a rede, o
detector de corrida e um relógio simulado para testes.

## O que pede

Construir um broker de mensagens e uma pequena Internet das Coisas em volta dele:

- um broker sobre TCP, em que os clientes se conectam, assinam, deixam de assinar, publicam e se despedem;
- tópicos com níveis, e assinaturas com um curinga para um nível e outro para todos os níveis que seguem;
- duas qualidades de serviço: mandar e esquecer, e mandar de novo até o outro lado confirmar;
- sensores simulados que publicam leituras, cada tipo no seu ritmo;
- um nó de borda que assina as leituras e publica um resumo de cada janela de tempo;
- um comando que sobe tudo isso.

## Qual protocolo

É o protocolo de verdade, o MQTT versão 3.1.1, o padrão da OASIS de 29 de outubro de 2014, para que outros programas
possam falar com ele. Os erros dizem qual item da especificação um pacote descumpre, como `[MQTT-3.3.1-4]`.

| Parte do MQTT 3.1.1 | Aqui |
|---|---|
| CONNECT, CONNACK, PUBLISH, PUBACK, SUBSCRIBE, SUBACK, UNSUBSCRIBE, UNSUBACK, PINGREQ, PINGRESP, DISCONNECT | completo |
| tópicos, curingas, tópicos com `$` | completo |
| QoS 0 e 1, sessões guardadas, mensagens retidas, testamentos, keep-alive | completo, na memória |
| QoS 2 | ausente: uma assinatura que pede 2 recebe 1, como a especificação permite; um PUBLISH com QoS 2 encerra a conexão, o que ela não permite; um testamento com QoS 2 é entregue com 1 |
| usuário e senha | lidos e ignorados: qualquer um pode se conectar |
| TLS, WebSocket | ausentes |
| MQTT 3.1 e 5 | ausentes: um cliente MQTT 5 recebe a resposta "versão do protocolo não aceita" |

Uma coisa vai além da especificação: ela pede que uma mensagem seja mandada de novo quando um cliente volta, e este broker
faz isso também depois de cinco segundos sem um PUBACK. `--retry 0` desliga.

## Como rodar

### Em container

Na raiz do repositório (o [guia de execução](../../docs/running.pt-BR.md) explica a preparação da primeira vez):

```sh
./run distributed-systems/pubsub-broker test                   # gofmt, go vet e todos os testes, com o detector de corrida
./run distributed-systems/pubsub-broker demo                   # dez cenas, sem entrada
./run distributed-systems/pubsub-broker run up                 # broker, sensores, nó de borda e assinante, até Ctrl+C
./run distributed-systems/pubsub-broker run up --dashboard     # o mesmo, com o painel
./run distributed-systems/pubsub-broker run bench              # vazão e latência
./run distributed-systems/pubsub-broker run help               # todos os comandos
./run distributed-systems/pubsub-broker shell                  # um terminal na imagem go
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos.

### Nativo

Com o Go 1.27 ou mais novo, a partir desta pasta:

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | Go de [go.dev/dl](https://go.dev/dl/) ou do gerenciador de pacotes | `sh start.sh`, `go test ./...`, `go run ./cmd/pubsub demo` |
| macOS | Go de go.dev/dl ou do Homebrew (`brew install go`) | os comandos do Linux |
| Windows | Go de go.dev/dl ou `winget install GoLang.Go` | `go run ./cmd/pubsub up`, `go test ./...`, `go run ./cmd/pubsub demo` |

O `start.sh` compila o programa e roda `pubsub up`. O `go test -race` também precisa de um compilador C. A comparação com o
Mosquitto é pulada, a não ser que a variável `MQTT_REFERENCE` tenha o endereço de um, como `localhost:1883`. Os comandos
foram conferidos dentro do contêiner, e não nativamente em nenhum sistema.

Para ver as partes uma a uma, dê um terminal a cada uma:

```sh
go build -o build/pubsub ./cmd/pubsub
build/pubsub broker --trace                         # cada pacote, com uma seta a partir do remetente
build/pubsub sub 'spa/#'                            # o que passa
build/pubsub sensors --n 4 --every 2s,noise=250ms   # uma leitura a cada 2 s, e de ruído a cada 250 ms
build/pubsub edge --window 10s
build/pubsub pub --retain spa/news 'the orange pool is open'
```

O broker escuta em 127.0.0.1:1883, e `--addr` escolhe outro endereço. `COMANDO --help` lista as opções. As cores se desligam
com `--no-color` ou com a variável `NO_COLOR`.

### Exemplo

As primeiras linhas de `pubsub up --sensors 4 --window 2s --every 500ms,noise=250ms`:

```text
broker     │ listening on 127.0.0.1:45335
broker     │ 15:16:06.703 anonymous-1 connected from 127.0.0.1:48178
edge       │ the edge node summarises spa/readings/+/+/+ in windows of 2s
sensors    │ 4 sensors publish to 127.0.0.1:45335 with QoS 1
broker     │ 15:16:06.710 edge connected from 127.0.0.1:48186
broker     │ 15:16:06.711 sensor-gus connected from 127.0.0.1:48192
...
edge       │ 15:16:08.0–15:16:10.0 hot-tub/temperature: 4 readings of 1 sensor, 40.4 to 40.8, mean 40.53 °C
edge       │ 15:16:08.0–15:16:10.0 steam-room/noise: 8 readings of 1 sensor, 32.5 to 41.8, mean 37.35 dB
```

E uma cena da demonstração, em que o enlace de um assinante perde as duas primeiras confirmações:

```text
otto     → broker  PUBLISH spa/alarm qos=1 id=1 (14 bytes)
otto     ← broker  PUBACK id=1
masseur  ← broker  PUBLISH spa/alarm qos=1 id=1 (14 bytes)
masseur  ✘ lost    PUBACK id=1
masseur  ← broker  PUBLISH spa/alarm qos=1 id=1 DUP (14 bytes)
masseur  ✘ lost    PUBACK id=1
masseur  ← broker  PUBLISH spa/alarm qos=1 id=1 DUP (14 bytes)
masseur  → broker  PUBACK id=1
```

## As partes

```mermaid
flowchart LR
    S1["sensor otto"] -->|"spa/readings/hot-tub/temperature/otto"| B(("broker"))
    S2["sensor mildred"] -->|"spa/readings/steam-room/noise/mildred"| B
    B -->|"spa/readings/+/+/+"| E["nó de borda"]
    E -->|"spa/summary/steam-room/noise"| B
    B -->|"spa/summary/#"| U["assinante"]
    B -->|"spa/# e $SYS/broker/#"| D["painel"]
```

| Pacote | O que tem |
|---|---|
| [packet](packet/) | os bytes dos pacotes, nos dois sentidos |
| [topic](topic/) | as regras dos tópicos e dos filtros, e a árvore que acha as assinaturas de um tópico |
| [broker](broker/) | sessões, filas, retransmissão, mensagens retidas e testamentos |
| [client](client/) | um cliente que guarda o que não foi confirmado para a sua próxima conexão |
| [iot](iot/) | os sensores, os seus sinais e o nó de borda |
| [internal/lossy](internal/lossy/) | um enlace que perde os pacotes que lhe mandam perder, para os testes e a demonstração |
| [internal/cli](internal/cli/) | os comandos |

| Tópico | Mensagem |
|---|---|
| `spa/readings/<sala>/<tipo>/<sensor>` | uma leitura: `{"sensor":"otto","seq":12,"value":40.5,"unit":"°C","at":"..."}` |
| `spa/status/<sensor>` | `online` ou `offline`, retida; `offline` é também o testamento do sensor |
| `spa/summary/<sala>/<tipo>` | a última janela: leituras, duplicatas, sensores, menor valor, média e maior valor, retida |
| `$SYS/broker/...` | contadores do broker, a cada segundo, retidos |

## Conceitos

- **Desacoplamento.** Quem publica diz um tópico, e não um destinatário. Os dois lados não se conhecem e, com uma sessão
  guardada, não precisam estar conectados ao mesmo tempo.
- **A árvore de filtros.** Cada nível de um filtro é uma aresta de uma árvore, e `+` e `#` são arestas como as outras. Um
  tópico de $d$ níveis segue no máximo duas arestas por nível, então visita no máximo $2^{d+1}$ nós, qualquer que seja o número
  de assinaturas.
- **Pelo menos uma vez.** Com QoS 1, o remetente guarda uma mensagem até o PUBACK dela. Quando nada volta, ele não distingue
  uma mensagem perdida de uma resposta perdida, então manda de novo, e o destinatário pode receber duas. O broker faz isso de
  cada lado dele, separadamente: com quem publica e com cada assinante.
- **Duplicatas.** O nó de borda não numera nada: cada leitura tem o nome do seu sensor, o seu número e a sua hora, e uma janela
  conta cada uma delas uma vez.
- **Ordem.** Uma mensagem mandada de novo pode chegar depois de uma mais nova. Por isso, um sensor que sai espera o PUBACK de
  todo o resto antes de dizer `offline`, e o nó de borda publica um resumo por vez de cada tópico; do contrário, uma mensagem
  velha poderia ficar como a retida. Entre dois que publicam não há ordem; [relógios
  lógicos](../logical-clocks/README.pt-BR.md) dariam uma.
- **Destinatários lentos.** Encaminhar põe uma mensagem na fila de cada sessão e não espera ninguém. Um assinante que não lê
  enche a própria fila, e o broker descarta o que não cabe, conta, e fecha a conexão depois de dez segundos.
- **Janelas.** Uma leitura pertence a uma janela pela hora em que foi medida. A janela fica aberta por uma tolerância depois do
  seu fim, para as leituras atrasadas.

A explicação completa está em [Publicação/assinatura e entrega de mensagens](../notes/publish-subscribe.pt-BR.md).

## Testes

```sh
./run distributed-systems/pubsub-broker test
```

- **Pacotes** ([packet](packet/packet_test.go)): cada um contra bytes montados à mão a partir das tabelas da especificação,
  cada pacote cortado em cada byte, 23 pacotes que descumprem uma regra, 2000 séries de pacotes aleatórios que vão a bytes e
  voltam, e um teste de fuzzing, que `go test ./packet -fuzz FuzzRead` roda pelo tempo que você quiser.
- **Tópicos** ([topic](topic/topic_test.go)): os exemplos da especificação, e a árvore contra uma comparação de cada filtro com
  cada tópico, enquanto assinaturas aleatórias vêm e vão.
- **Broker** ([broker](broker/broker_test.go)): conexões na memória, sob o relógio simulado de `testing/synctest`. O relógio só
  anda quando toda goroutine espera, então um teste vê uma mensagem mandada de novo depois de exatos 5 e 10 segundos, não leva
  tempo e não depende da carga da máquina. Aqui estão também os clientes que param no meio de um pacote, anunciam 256 MiB, nunca
  leem ou se conectam duas vezes.
- **Contra o Mosquitto** ([broker](broker/mosquitto_test.go)): as mesmas conversas com os dois brokers, pacote por pacote;
  bytes errados, que os dois têm de recusar; e 60 filtros aleatórios com 60 tópicos aleatórios.
- **Entrega sobre TCP** ([client](client/client_test.go)): QoS 0 com cinco que publicam e quatro que assinam; QoS 1 com um
  terço dos PUBACKs perdido dos dois lados do broker, em que toda mensagem chega e algumas chegam duas vezes; e sessões sobre um
  enlace que se rompe várias vezes. É o teste que escolhe quais pacotes se perdem.
- **Aparelhos** ([iot](iot/iot_test.go)): as janelas contra um cálculo direto em ordens e repetições aleatórias, e oito
  sensores com um nó de borda sobre um enlace ruim, cujos resumos têm de contar cada leitura uma vez.
- **Comandos** ([internal/cli](internal/cli/cli_test.go)): o programa por fora, com os seus processos, os seus erros e a
  demonstração inteira.

Nenhum teste espera um tempo fixo: ele espera uma condição, e um limite o encerra quando a condição nunca vem. Um teste que
compara brokers imprime as duas conversas quando elas diferem.

## Limitações

- Tudo fica na memória. Quando o broker para, as sessões, as filas e as mensagens retidas se vão.
- Pelo menos uma vez vale enquanto a fila de um cliente tem lugar, 10.000 mensagens por padrão (`--queue`). Depois disso o
  broker descarta mensagens, também as de QoS 1, e só o contador `dropped` conta isso. Uma sessão guardada fica até o cliente
  voltar com uma limpa: não há prazo de validade.
- Quem alcança o endereço pode se conectar, ler e publicar tudo. O broker só escuta nesta máquina, a não ser que `--addr` diga
  outra coisa, e deve ficar nela.
- Não há QoS 2, TLS, WebSocket nem MQTT 5, e há um broker só: nem cluster, nem ponte.
- Uma assinatura nova compara o seu filtro com cada mensagem retida, uma por uma.
- Uma mensagem maior que 1 MiB encerra a conexão de quem a manda.
- Um sensor sem broker só segue quando volta a ter um, e falta o que ele teria medido nesse meio-tempo.
- O nó de borda confia nos relógios dos sensores, e guarda as janelas abertas só na memória.

## Além do enunciado

- **O protocolo de verdade**, comparado com o Mosquitto: `mosquitto_sub -V mqttv311` e `mosquitto_pub -V mqttv311` também
  funcionam com este broker.
- **Um painel** com o ritmo das mensagens, as últimas leituras, a tendência delas, as leituras que se perderam e as últimas
  janelas: `pubsub up --dashboard`, ou `pubsub watch` para um broker que já está rodando.
- **Mensagens retidas, testamentos, sessões guardadas e keep-alive:** as cenas 5 e 6 da demonstração.
- **Um rastro de cada pacote:** `pubsub broker --trace`.
- **Duplicatas retiradas** pelo nó de borda: a cena 7.
- **Um benchmark**, `pubsub bench`, com pares de um que publica e um que assina, cada par com um tópico próprio, e mensagens de
  100 bytes. O primeiro número vem de quem publica o mais rápido que consegue; com QoS 1, cada um espera quando 20 mensagens
  estão sem PUBACK. As latências vêm de uma segunda rodada, com 1000 mensagens por segundo somando todos os pares. Uma rodada no
  contêiner, num notebook com 16 threads, com os clientes e o broker no mesmo processo:

  | QoS | Pares | Mensagens/s | Latência: mediana | 99 % | Maior |
  |---|---:|---:|---:|---:|---:|
  | 0 | 1 | 314.000 | 0,05 ms | 0,16 ms | 0,92 ms |
  | 0 | 10 | 919.000 | 0,07 ms | 0,20 ms | 0,31 ms |
  | 0 | 50 | 1.156.000 | 0,06 ms | 0,20 ms | 0,71 ms |
  | 0 | 200 | 1.276.000 | 0,08 ms | 0,22 ms | 0,73 ms |
  | 1 | 1 | 109.000 | 0,07 ms | 0,22 ms | 0,57 ms |
  | 1 | 10 | 302.000 | 0,06 ms | 0,23 ms | 0,53 ms |
  | 1 | 50 | 642.000 | 0,06 ms | 0,17 ms | 0,31 ms |
  | 1 | 200 | 715.000 | 0,06 ms | 0,16 ms | 1,00 ms |

  Cada par tem as suas goroutines, então mais pares fazem mais ao mesmo tempo. Uma mensagem com QoS 1 leva quatro pacotes em vez de
  dois, e quem a publica só pode ter 20 a caminho. Com 1000 mensagens por segundo, a latência não cresce com o número de pares. Não há
  rede de verdade no meio, então os números dizem o que o programa custa, e não o que um usuário veria.

## Créditos

A primeira versão deste projeto foi um projeto em equipe.

## Referências

- BANKS, A.; GUPTA, R. (ed.). MQTT Version 3.1.1. OASIS Standard, 29 de outubro de 2014.
- EUGSTER, P. T.; FELBER, P. A.; GUERRAOUI, R.; KERMARREC, A.-M. The many faces of publish/subscribe. ACM Computing Surveys,
  35(2), 2003. DOI 10.1145/857076.857078.
- COULOURIS, G.; DOLLIMORE, J.; KINDBERG, T. Sistemas distribuídos: conceitos e projeto. 4. ed. Bookman, 2007.
- TANENBAUM, A. S.; VAN STEEN, M. Sistemas distribuídos: princípios e paradigmas. 2. ed. Pearson, 2007.

Onde e quando cada entrada foi conferida está nas
[referências de sistemas distribuídos](../../docs/references/distributed-systems.md).
