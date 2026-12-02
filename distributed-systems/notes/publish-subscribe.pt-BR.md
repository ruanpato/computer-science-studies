[English](publish-subscribe.md) · **Português**

# Publicação/assinatura e entrega de mensagens

Num sistema de muitos programas pequenos, boa parte do trabalho é levar uma mensagem de um a outro enquanto alguns estão
lentos, ausentes ou quebrados. Este texto explica o padrão que põe um **broker** no meio, como o broker acha os
destinatários de uma mensagem e o que "entregue" pode querer dizer quando uma resposta pode se perder. Os exemplos são
pacotes do MQTT, o protocolo do broker desta área.

**Antes de ler:** o que é uma conexão TCP e como termina o fluxo de bytes dela
([Sockets: TCP, UDP e HTTP](../../computer-networks/notes/sockets.pt-BR.md)).
**Neste repositório:** [o broker, os seus sensores e o seu nó de borda](../pubsub-broker/README.pt-BR.md).

## Um broker no meio

Um sensor que manda as leituras direto para quem precisa delas tem de saber os endereços, esperar cada um e tentar de novo
quando um não está. Com um broker, ele sabe um endereço e um nome, o **tópico** da mensagem:

```mermaid
flowchart LR
    O["otto<br/>publica em spa/hot-tub/noise"] --> B(("broker"))
    B -->|"assina spa/hot-tub/#"| M["massagista"]
    B -->|"assina spa/+/noise"| N["vigia noturno"]
    B -.->|"assina spa/bar/#: nada"| K["cozinha"]
```

Os dois lados ficam desacoplados de três maneiras:

- **no espaço:** não se conhecem, nem sabem quantos são;
- **no tempo:** não precisam estar lá no mesmo momento, quando o broker guarda a mensagem;
- **na sincronização:** quem publica segue assim que o broker tem a mensagem, e quem assina é chamado quando chega uma.

O preço é o broker. É mais um programa que pode falhar, e tudo passa por ele.

| | Chamada direta | Fila | Publicação/assinatura |
|---|---|---|---|
| Quem recebe uma mensagem | aquele que foi chamado | um dos consumidores | todo assinante que casa |
| O remetente conhece | o endereço do destinatário | o nome da fila | o nome do tópico |
| O destinatário não está | o remetente recebe um erro | a mensagem espera | a mensagem espera se há uma sessão, e se perde se não há |

## Tópicos e filtros

Um tópico é um caminho com níveis entre barras, como `spa/hot-tub/noise`. Um assinante dá um **filtro**, que é um tópico ou
tem curingas: `+` fica no lugar de exatamente um nível, e `#`, só no fim, no de todos os níveis que seguem e também de nenhum.
O broker desta área imprime esta tabela na demonstração:

| Filtro | `spa/hot-tub/noise` | `spa/hot-tub` | `spa` | `lobby/hot-tub/noise` | `$SYS/broker/uptime` |
|---|---|---|---|---|---|
| `spa/+/noise` | sim | não | não | não | não |
| `spa/#` | sim | sim | sim | não | não |
| `+/hot-tub/#` | sim | sim | não | sim | não |
| `#` | sim | sim | sim | sim | não |
| `$SYS/#` | não | não | não | não | sim |

Os tópicos que começam com `$` são do próprio broker, e um curinga no primeiro nível não os alcança. Sem isso, quem pede `#`
receberia também todos os contadores.

### Como funciona: uma árvore de filtros

Comparar um tópico com cada um de $n$ filtros custa um tempo proporcional a $n$ para cada mensagem. Uma árvore faz melhor.
Cada aresta é um nível de um filtro, e os curingas são arestas como as outras:

```mermaid
flowchart TB
    R((" ")) -->|spa| S((" "))
    R -->|"#"| A["arquivo"]
    S -->|hot-tub| H((" "))
    S -->|"+"| P((" "))
    H -->|"#"| M["massagista"]
    H -->|noise| T["termostato"]
    P -->|noise| N["vigia noturno"]
```

```text
visita(nó, níveis):
    todos em nó.filho("#") recebem a mensagem          # menos com um tópico de $ na raiz
    se não há mais níveis:
        todos no nó recebem a mensagem
        volta
    visita(nó.filho(primeiro nível), os outros níveis) # onde o filho existe
    visita(nó.filho("+"), os outros níveis)
```

### Exemplo resolvido

`spa/hot-tub/noise` na árvore acima:

| Nó | Níveis que faltam | `#` aqui | Segue com |
|---|---|---|---|
| raiz | `spa` `hot-tub` `noise` | arquivo | `spa` |
| `spa` | `hot-tub` `noise` | | `hot-tub` e `+` |
| `spa/hot-tub` | `noise` | massagista | `noise` |
| `spa/hot-tub/noise` | nenhum | | termostato |
| `spa/+` | `noise` | | `noise` |
| `spa/+/noise` | nenhum | | vigia noturno |

Quatro destinatários e seis nós, e mil outros filtros embaixo de `lobby/` não mudariam nada.

### Custo

Um tópico com $d$ níveis segue no máximo duas arestas a partir de cada nó, então visita no máximo

$$
\sum_{i=0}^{d} 2^i = 2^{d+1} - 1
$$

nós, por mais filtros que haja. Na prática, a maioria dos ramos não existe. A memória é proporcional ao número de níveis de
todos os filtros.

### No código

`Tree.Visit` em [topic/tree.go](../pubsub-broker/topic/tree.go). `Match`, em
[topic/topic.go](../pubsub-broker/topic/topic.go), compara um filtro com um tópico, e os testes o usam para conferir a árvore.

## Uma mensagem no fio

Um pacote do MQTT é um byte com o tipo e quatro flags, o comprimento do resto em grupos de sete bits, e o resto. Este é
`31.4 dB` publicado em `spa/otto/noise`:

```text
33 19 00 0e 73 70 61 2f 6f 74 74 6f 2f 6e 6f 69 73 65 00 0a 33 31 2e 34 20 64 42
│  │  └ 14 └ "spa/otto/noise"                         │     └ "31.4 dB", até o fim do pacote
│  └ seguem 25 bytes                                  └ identificador de pacote 10
└ 0011 0011: tipo 3 (PUBLISH); DUP 0, QoS 01, RETAIN 1
```

O comprimento ocupa um byte até 127, e mais um a cada fator de 128: 321 é `c1 02`, porque $321 = 65 + 2 \cdot 128$, e o
primeiro byte tem o bit alto ligado para dizer que vem outro. Quatro bytes vão até 268.435.455. Quem lê o pacote deve olhar
esse número antes de pedir memória, porque foi o remetente que o escolheu.

## O que "entregue" quer dizer

O broker manda uma mensagem a um assinante. Acontece então uma de três coisas, e em duas delas o broker vê o mesmo:

```mermaid
sequenceDiagram
    participant B as broker
    participant S as assinante
    B->>S: PUBLISH id=1
    S->>B: PUBACK id=1
    Note over B: chegou
    B-xS: PUBLISH id=2 (perdido)
    Note over B: silêncio
    B->>S: PUBLISH id=3
    S-xB: PUBACK id=3 (perdido)
    Note over B: o mesmo silêncio
```

Depois de um silêncio, o remetente pode fazer uma de duas coisas, e cada uma tem o seu preço:

- **Não mandar de novo.** A mensagem chega **no máximo uma vez**: pode se perder, e nunca vem duas vezes. É o QoS 0.
- **Mandar de novo até vir uma resposta.** Ela chega **pelo menos uma vez**: nunca se perde, e pode vir duas vezes. É o
  QoS 1.

Nenhuma terceira escolha do remetente dá as duas coisas, porque os dois silêncios são iguais. **Exatamente uma vez** precisa
do destinatário: ele lembra o que já viu e não age duas vezes. O QoS 2 do MQTT põe essa memória no protocolo, com quatro
pacotes por mensagem. Ela também pode estar na aplicação, onde tem de estar de qualquer jeito, como mostra a próxima seção.

O TCP não resolve isso. Ele repete segmentos perdidos enquanto a conexão vive. Não sabe se o programa da outra ponta fez algo
com os bytes, e, quando a conexão se rompe, o remetente não sabe quais dos últimos bytes chegaram. É aí que as mensagens se
perdem na vida real: o assinante para entre receber uma mensagem e confirmá-la.

### Como funciona: QoS 1

```text
remetente:
    dá à mensagem um identificador que não está em uso, e guarda a mensagem
    manda PUBLISH (DUP = 0)
    sem um PUBACK a tempo, ou quando a conexão volta:
        manda o mesmo PUBLISH com o mesmo identificador e DUP = 1
    com o PUBACK: esquece a mensagem; o identificador fica livre

destinatário:
    com um PUBLISH: assume a mensagem, e depois manda PUBACK
```

A ordem no destinatário importa. Se ele confirmasse antes e parasse em seguida, a mensagem estaria perdida, e o QoS 1 seria no
máximo uma vez.

A confirmação cobre um trecho. Quem publica recebe o PUBACK do broker quando a mensagem está nas filas dos assinantes, e o
broker espera um PUBACK de cada assinante. Nenhum deles diz a quem publicou se um assinante fez o seu trabalho.

### Exemplo resolvido

O enlace perde os dois primeiros PUBACKs, e o broker espera 5 segundos:

| Tempo | Pacote | O broker guarda | O assinante tem |
|---|---|---|---|
| 0 s | PUBLISH id=1 | a mensagem 1 | 1 cópia |
| 0 s | PUBACK id=1, perdido | a mensagem 1 | |
| 5 s | PUBLISH id=1 DUP | a mensagem 1 | 2 cópias |
| 5 s | PUBACK id=1, perdido | a mensagem 1 | |
| 10 s | PUBLISH id=1 DUP | a mensagem 1 | 3 cópias |
| 10 s | PUBACK id=1 | nada | |

O DUP diz que o pacote *pode* já ter vindo. Não basta para reconhecer uma duplicata: a primeira cópia pode ter se perdido, e o
identificador 1 será usado de novo por outra mensagem.

### As duplicatas são do destinatário

Digamos que o nó de borda some leituras e receba uma delas duas vezes. A soma sai errada, e o MQTT não tem como ajudar, pois a
duplicata também pode vir do sensor: ele não recebeu o PUBACK do broker e publicou de novo, e para o broker essa é uma
mensagem nova. Só as duas pontas sabem que é a mesma leitura. Há dois remédios:

- **tornar a operação idempotente**, para que fazê-la duas vezes seja o mesmo que uma: "a temperatura é 38", e não "a
  temperatura subiu 1";
- **dar um nome próprio a cada mensagem e lembrar os nomes.** Uma leitura tem o seu sensor, o seu número e a sua hora, e uma
  janela do nó de borda conta cada nome uma vez.

É um caso do argumento de ponta a ponta: uma função que precisa do conhecimento das duas pontas não pode ser completada pelo
que está entre elas.

### Ordem

Uma conexão mantém a ordem dos pacotes. Mandar de novo a quebra: com as mensagens 1, 2 e 3 a caminho e o PUBACK da 2 perdido,
o destinatário vê 1, 2, 3, 2. Quem guarda o último valor fica com um velho.

Os sensores desta área esbarraram nisso. Cada um diz `online` quando se conecta e `offline` quando sai, em mensagens retidas.
O PUBACK de `online` se perdeu, o sensor disse `offline`, e então o temporizador mandou `online` de novo, que ficou. Agora um
sensor espera todos os PUBACKs antes de dizer `offline`. Uma janela de uma mensagem por vez sempre mantém a ordem, ao preço de
uma ida e volta por mensagem.

Entre dois que publicam não há ordem nenhuma. "Qual veio primeiro?" não tem resposta nas próprias mensagens, a não ser que
elas levem um relógio em que os programas concordem. Os relógios lógicos são o assunto da issue
[#151](https://github.com/ruanpato/computer-science-studies/issues/151).

## O que o broker guarda

| Guardado | Para quem | Até |
|---|---|---|
| uma **sessão**: as assinaturas, as mensagens sem PUBACK e as de QoS 1 que chegam enquanto o cliente está fora | um cliente que pediu | o cliente voltar e pedir uma limpa |
| uma **mensagem retida**: a última de um tópico publicada com RETAIN | todo assinante que vier depois | uma nova, ou uma vazia |
| um **testamento**: uma mensagem que o cliente deixa ao se conectar | os assinantes do tópico dela | o cliente dizer DISCONNECT; se ele sumir de outro jeito, o broker a publica |

Um testamento com RETAIN e um `online` retido dão juntos o estado de um aparelho: quem perguntar, a qualquer hora, recebe
`online` ou `offline`.

### Morreu ou está lento?

O broker descobre que um cliente se foi quando a conexão se rompe, ou quando o cliente não diz nada por uma vez e meia o
**keep-alive** que anunciou. Um aparelho que fica sem energia não se despede, e o silêncio dele é igual ao de uma rede lenta.
Um limite curto percebe logo uma falha e toma clientes lentos por mortos; um longo erra menos e mais tarde. Nenhum limite
acerta sempre enquanto uma mensagem puder demorar qualquer tempo, e por isso os sistemas que escolhem um líder ou replicam
dados têm de funcionar também quando uma suspeita está errada
([#151](https://github.com/ruanpato/computer-science-studies/issues/151) e
[#152](https://github.com/ruanpato/computer-science-studies/issues/152)).

## Um assinante lento

Alguém publica 1000 mensagens por segundo e um assinante dá conta de 100. O broker tem três escolhas, e nenhuma sai de graça:

- **guardá-las**, e ficar sem memória depois de um tempo;
- **segurar quem publica**, e com ele todos os outros assinantes do tópico;
- **descartar algumas**, e dizer quantas.

O broker desta área põe um limite na fila de cada cliente e descarta o que vem depois dele. Duas coisas decorrem disso.
Encaminhar uma mensagem nunca espera um cliente: ela vai para as filas, e a goroutine de escrita de cada conexão esvazia a
sua. E "pelo menos uma vez" vale *enquanto a fila tem lugar*, uma condição que todo broker de verdade tem de alguma forma.

Quanto a fila dura é uma divisão. Com chegadas de $\lambda$ mensagens por segundo, saídas de $\mu < \lambda$ e lugar para $Q$
mensagens, ela enche depois de

$$
t = \frac{Q}{\lambda - \mu}
$$

segundos: com lugar para 10.000 mensagens, cerca de 11 segundos no exemplo.

## Resumos sobre janelas de tempo

Um nó de borda fica perto dos sensores e manda um resumo em vez de cada leitura. Ele corta o tempo em **janelas** de mesmo
comprimento, uma depois da outra. A janela de uma leitura com hora $t$, em janelas de comprimento $w$, começa em

$$
t - (t \bmod w).
$$

A hora é aquela em que a leitura foi **medida**, e não aquela em que chegou. Do contrário, uma falha de um minuto na rede
levaria as leituras de um minuto para a janela em que a conexão voltou.

A hora da medição traz uma pergunta: quando uma janela está completa? Uma leitura atrasada sempre pode vir. O nó de borda
espera uma **tolerância** $g$ depois do fim da janela, publica o resumo e conta o que vier depois. Uma tolerância longa dá
resumos mais completos e mais tardios.

### Exemplo resolvido

Janelas de 10 s, uma tolerância de 2 s:

| Chega em | Leitura | Medida em | O que acontece |
|---|---|---|---|
| 1 s | otto 1: 38 | 0 s | janela 0–10: 38 |
| 6 s | gus 1: 41 | 5 s | janela 0–10: 38, 41 |
| 7 s | gus 1: 41 | 5 s | o mesmo nome: uma duplicata, não conta |
| 10,1 s | otto 3: 50 | 10 s | janela 10–20: 50 |
| 11 s | otto 2: 39,5 | 9,999 s | a janela 0–10 ainda está aberta: 38, 41, 39,5 |
| 12 s | | | a janela 0–10 se fecha: 3 leituras, de 38 a 41, média 39,5 |
| 13 s | gus 2: 99 | 9 s | tarde demais: conta como atrasada |

### No código

`Aggregator` em [iot/edge.go](../pubsub-broker/iot/edge.go), e `TestWindows` em
[iot/iot_test.go](../pubsub-broker/iot/iot_test.go) percorre esta tabela. Mandar de novo é `session.next` em
[broker/session.go](../pubsub-broker/broker/session.go).

## Erros comuns

- **Tomar o QoS 1 por "processado".** O PUBACK do broker diz que o broker tem a mensagem.
- **Confirmar antes de o trabalho estar feito.** Um programa que para no meio perde a mensagem.
- **Confiar no DUP para achar duplicatas.** Uma cópia sem DUP pode ser duplicata, e uma com DUP pode ser a primeira a chegar.
- **Dois clientes com o mesmo identificador.** O broker fecha a primeira conexão, o primeiro cliente se conecta de novo, e um
  derruba o outro para sempre.
- **Esquecer a `/` no começo.** `/spa` tem um primeiro nível vazio e não é `spa`.
- **Assinar `#` em produção.** Vem toda mensagem de todo mundo.
- **Testar uma retransmissão com um `sleep`.** O teste é lento e falha numa máquina ocupada. Um relógio que o teste move é
  rápido e exato.

## Confira o que entendeu

1. `+/+` casa com `/spa`? E `+`? Experimente `pubsub match '+/+' /spa`.
2. Um assinante tem os filtros `a/#` com QoS 0 e `a/b` com QoS 1. Chega uma mensagem em `a/b` com QoS 1. Quantas cópias o
   broker desta área manda, e com qual QoS? Procure a resposta em `TestQoS`.
3. No exemplo resolvido do QoS 1, o assinante soma as mensagens. Que nome em cada mensagem faria a soma sair certa?
4. Por que um sensor deixa o testamento quando se conecta, e não quando percebe que a bateria está acabando?
5. Rode `pubsub up --sensors 2 --for 10s`, e depois o mesmo com `--window 500ms`. O que acontece com o número de mensagens que
   o nó de borda manda, em comparação com as leituras que recebe?

## Referências

Onde cada entrada foi conferida está nas
[referências de sistemas distribuídos](../../docs/references/distributed-systems.md).

- BANKS, A.; GUPTA, R. (ed.). MQTT Version 3.1.1. OASIS Standard, 2014. O capítulo 3 para os pacotes, a seção 4.3 para as
  qualidades de serviço, 4.4 e 4.6 para mandar de novo e a ordem, e 4.7 para os tópicos.
- EUGSTER, P. T.; FELBER, P. A.; GUERRAOUI, R.; KERMARREC, A.-M. The many faces of publish/subscribe. ACM Computing Surveys,
  35(2), 2003. As três formas de desacoplar, e uma comparação com outros tipos de comunicação.
- SALTZER, J. H.; REED, D. P.; CLARK, D. D. End-to-end arguments in system design. ACM Transactions on Computer Systems, 2(4),
  1984. Por que as duplicatas e as confirmações são das duas pontas.
- AKIDAU, T. et al. The dataflow model. Proceedings of the VLDB Endowment, 8(12), 2015. Janelas sobre a hora dos eventos, e a
  pergunta de quando estão completas.
- COULOURIS, G.; DOLLIMORE, J.; KINDBERG, T. Sistemas distribuídos: conceitos e projeto. 4. ed. Bookman, 2007. Eventos e
  notificações, e modelos de falhas.
- TANENBAUM, A. S.; VAN STEEN, M. Sistemas distribuídos: princípios e paradigmas. 2. ed. Pearson, 2007. Comunicação orientada
  a mensagem, e sistemas baseados em coordenação.
- LIU, M. L. Distributed Computing: Principles and Applications. Pearson/Addison Wesley, 2004. O paradigma de mensagens e o
  modelo de publicação/assinatura ao lado dos outros.
