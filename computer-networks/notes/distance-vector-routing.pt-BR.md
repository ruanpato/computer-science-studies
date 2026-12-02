[English](distance-vector-routing.md) · **Português**

# Roteamento por vetor de distâncias

Um roteador que recebe um pacote para outra rede tem de escolher o vizinho que o leva mais perto. No
roteamento por vetor de distâncias nenhum roteador vê a rede inteira: cada um guarda o custo que conhece
até cada destino e conta aos vizinhos, e do que os vizinhos dizem tira o próximo salto. Este texto explica
essa troca, a equação de Bellman-Ford por trás dela, os relógios de um roteador de verdade e o jeito como ela
falha, e depois os sockets UDP, a mensagem e a fila sobre os quais o programa de roteamento desta área é
construído.

**Antes de ler:** C, ponteiros e listas encadeadas ([estruturas lineares](../../algorithms-and-data-structures/notes/linear-structures.pt-BR.md)),
e grafos: vértices ligados por arestas com um peso ([grafos](../../algorithms-and-data-structures/notes/graphs.pt-BR.md)).
**Neste repositório:** [o protocolo de roteamento](../routing-protocol/README.pt-BR.md) e, para sockets em geral,
[Sockets: TCP, UDP e HTTP](sockets.pt-BR.md).

## O roteamento como um grafo

Uma rede é um grafo: cada roteador é um vértice, cada enlace uma aresta, e cada enlace tem um custo
$c(x, v) > 0$, que pode representar atraso, distância ou preço. O custo de um caminho é a soma dos custos
dos seus enlaces, e rotear é achar, para cada par de roteadores, o caminho de menor custo. Um roteador só
precisa saber o primeiro enlace desse caminho, o **próximo salto**: o roteador seguinte faz o mesmo com o
resto.

A topologia do programa está em `routing-protocol/src/config/links.config`, um enlace por linha, no formato
`roteador_a roteador_b custo`:

```text
1 2 10
1 3 15
2 4 2
2 5 5
3 4 2
4 6 10
5 6 5
```

```mermaid
graph LR
    R1((1)) ---|10| R2((2))
    R1 ---|15| R3((3))
    R2 ---|2| R4((4))
    R2 ---|5| R5((5))
    R3 ---|2| R4
    R4 ---|10| R6((6))
    R5 ---|5| R6
```

## O vetor de distâncias e a equação de Bellman-Ford

Seja $d_x(y)$ o custo do caminho mais barato do roteador $x$ ao roteador $y$, e $N(x)$ os vizinhos de $x$.
Todo caminho de $x$ a $y$ começa com um enlace até algum vizinho $v$ e segue a partir de $v$; o mais barato
segue pelo caminho mais barato a partir de $v$. Daí vem a **equação de Bellman-Ford**:

```math
d_x(y) = \min_{v \in N(x)} \bigl\{\, c(x, v) + d_v(y) \,\bigr\}, \qquad d_x(x) = 0.
```

O **vetor de distâncias** de $x$ é a lista $`D_x = [\, D_x(y) : y \text{ um roteador} \,]`$ dos custos que
$x$ conhece hoje. O vizinho $v$ que dá o mínimo é o próximo salto até $y$.

### Como funciona

A versão distribuída roda em todos os roteadores ao mesmo tempo, cada um só com os seus enlaces e com o que
os vizinhos mandam:

```text
no início:
    D_x(x) = 0, e D_x(y) = infinito para todo outro y
    mande D_x a cada vizinho

quando chega um vetor D_v do vizinho v, ou o custo de um enlace muda:
    para cada destino y:
        D_x(y) = mínimo, entre os vizinhos v, de c(x, v) + D_v(y)
        proximo_salto_x(y) = o v que dá esse mínimo
    se D_x mudou:
        mande D_x a cada vizinho
```

Nenhum roteador espera pelos outros: os vetores chegam em qualquer ordem e cada um pode mudar a tabela. Se
todos os roteadores mandam o seu vetor ao mesmo tempo, em **rodadas**, então depois da rodada $k$

```math
D_x^{(k)}(y) = \min_{v \in N(x)} \bigl\{\, c(x, v) + D_v^{(k-1)}(y) \,\bigr\}
```

é o custo do caminho mais barato de $x$ a $y$ que usa no máximo $k$ enlaces. Com $n$ roteadores, um caminho
mais barato tem no máximo $n - 1$ enlaces, então os vetores param de mudar em no máximo $n - 1$ rodadas.

### Exemplo resolvido

Na topologia acima, em rodadas, com $\infty$ para um destino de que ainda não se ouviu falar. O vetor do
roteador 1 lista os custos até os roteadores 1 a 6:

| Rodada | $D_1$ | O que mudou |
|---|---|---|
| 1 | $[0, 10, 15, \infty, \infty, \infty]$ | o roteador 1 conhece os seus enlaces |
| 2 | $[0, 10, 15, 12, 15, \infty]$ | o roteador 2 disse $D_2(4) = 2$ e $D_2(5) = 5$: $10 + 2$ e $10 + 5$ |
| 3 | $[0, 10, 14, 12, 15, 20]$ | o roteador 2 disse $D_2(3) = 4$ (pelo 4) e $D_2(6) = 10$ (pelo 5) |
| 4 | $[0, 10, 14, 12, 15, 20]$ | nada: os vetores estão estáveis |

A rodada 3 é onde o vetor aprende algo que os enlaces não mostram. Para chegar ao roteador 3, o roteador 1
compara

```math
D_1(3) = \min \bigl\{\, c(1, 2) + D_2(3),\; c(1, 3) + D_3(3) \,\bigr\} = \min \{\, 10 + 4,\; 15 + 0 \,\} = 14,
```

e o enlace direto, de custo 15, perde para o caminho 1, 2, 4, 3. O caminho mais barato mais longo, de 1 a 6
ou de 3 a 5, tem 3 enlaces, e por isso os vetores estão estáveis depois da rodada 3.

Quando as rodadas acabam, cada roteador guarda a sua linha desta tabela, distância e próximo salto:

| De \ para | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| 1 | 0 | 10 pelo 2 | 14 pelo 2 | 12 pelo 2 | 15 pelo 2 | 20 pelo 2 |
| 2 | 10 pelo 1 | 0 | 4 pelo 4 | 2 pelo 4 | 5 pelo 5 | 10 pelo 5 |
| 3 | 14 pelo 4 | 4 pelo 4 | 0 | 2 pelo 4 | 9 pelo 4 | 12 pelo 4 |
| 4 | 12 pelo 2 | 2 pelo 2 | 2 pelo 3 | 0 | 7 pelo 2 | 10 pelo 6 |
| 5 | 15 pelo 2 | 5 pelo 2 | 9 pelo 2 | 7 pelo 2 | 0 | 5 pelo 6 |
| 6 | 20 pelo 5 | 10 pelo 5 | 12 pelo 4 | 10 pelo 4 | 5 pelo 5 | 0 |

Uma mensagem de dados de 1 para 6 vai ao 2, que a manda ao 5, que a manda ao 6: $10 + 5 + 5 = 20$.

### Custo

A cada rodada, cada roteador manda o seu vetor de $n$ custos por cada um dos seus enlaces, nos dois
sentidos: $2|E|$ mensagens de $O(n)$ custos para $|E|$ enlaces. O roteador $x$ recalcula o seu vetor em
$O(|N(x)| \cdot n)$. Com no máximo $n - 1$ rodadas até os vetores ficarem estáveis, a conta inteira dá

$$
O\bigl(n \cdot |E| \cdot n\bigr) = O(n^2 |E|)
$$

passos somados sobre os roteadores: o custo de rodar o algoritmo de Bellman-Ford uma vez a partir de cada
roteador, dividido entre os roteadores.

### No código

`load_link_config`, em `src/services/link.c`, lê o `links.config`, e `list_neighbours` tira dele os enlaces de um
roteador: os únicos que ele pode conhecer. `src/services/distributed_bellman_ford.c` guarda a tabela. Para cada
vizinho, `tp_neighbour` guarda o custo do enlace e o último vetor que chegou, e `compute_route` é a equação:

```c
for (int i = 0; i < table->amount_of_neighbours; i++) {
    const tp_neighbour *neighbour = &table->neighbours[i];
    if (!neighbour->reachable)
        continue;
    int cost = neighbour->link_cost + announced_cost(neighbour, route->destination_router_id);
```

Ela roda de novo para cada destino quando chega um vetor (`receive_vector`), quando um vizinho se perde
(`lose_neighbour`) e quando um custo muda (`change_link_cost`). Nada nesse arquivo manda ou espera, então
`tests/routing_tables.c` pode entregar vetores entre dez tabelas na memória, em ordem aleatória, e comparar o
resultado com o algoritmo de Floyd-Warshall.

## Das rodadas a um roteador que roda

Roteadores não têm rodadas: cada um anda no seu ritmo, e um vetor pode se perder. Três regras fazem o papel das
rodadas.

1. **Vetores periódicos.** Um roteador manda o seu vetor a cada vizinho a cada $T$ segundos, mesmo que nada tenha
   mudado. Um vetor que se perdeu é substituído pelo próximo, então nada precisa ser confirmado.
2. **Vetores provocados.** Quando a sua tabela muda, um roteador manda os vetores na hora, em vez de esperar o
   próximo período.
3. **Silêncio é falha.** Um vizinho que não mandou nada por algum múltiplo de $T$ está perdido: o seu vetor é
   esquecido e a tabela é calculada sem ele. Um vetor que chegue basta para tê-lo de volta.

Os vetores que dizem "ainda estou aqui" são os mesmos que levam os custos. O RIP manda um a cada 30 segundos e desiste
de uma rota depois de 180 segundos sem notícia dela.

### Exemplo resolvido

Com $T = 100$ ms e um limite de 500 ms, o roteador 4 de `links.config` é morto:

| Quando | O que acontece |
|---|---|
| 0 ms | o roteador 4 morre; os seus últimos vetores têm até 100 ms |
| 400 a 500 ms | os roteadores 2, 3 e 6 contam 500 ms desde o último vetor, cada um a partir do seu momento, e perdem o vizinho 4 |
| na hora | o roteador 2 não tem mais caminho até o 3 e diz isso ao 1 e ao 5; o roteador 3 volta ao seu enlace com o 1 |
| alguns ms depois | o roteador 1 vai ao 3 pelo enlace direto, 15, e os outros ficam sabendo: do 2, $10 + 15 = 25$ |

Quase todo o tempo vai para perceber a falha. Um limite menor a percebe antes, e toma por morto um roteador que só está
lento. O limite tem de ser maior que $T$, e várias vezes maior quando há vetores perdidos.

Um roteador começa com $D_x(x) = 0$ e mais nada. Ele não usa um enlace seu até chegar um vetor por ele, já que o vizinho
pode não estar lá.

### Passar mensagens adiante

Uma mensagem de dados leva o seu destino e nada sobre o caminho. Cada roteador procura o destino na sua tabela e manda a
mensagem ao próximo salto. Enquanto as tabelas mudam elas podem discordar, e uma mensagem pode andar em círculo: o 2 a
manda ao 4 e o 4 a devolve ao 2. Um **tempo de vida** na mensagem acaba com isso. Ele começa em 32, perde um a cada salto,
e um roteador que recebe uma mensagem com 0 a descarta.

### Custo

Numa rede quieta, cada roteador manda um vetor de $n$ custos a cada vizinho em todo período: $2|E|$ datagramas a cada $T$
segundos, para sempre. É por isso que $T$ é de segundos e não de milissegundos numa rede grande, e que um protocolo desse
tipo não serve a uma com muitos milhares de destinos.

### No código

`route_messages`, em `src/services/routing_process.c`, é o laço de um roteador. Ele espera uma mensagem até o próximo
período ou até um vizinho estar em silêncio há tempo demais, o que vier primeiro. Quando a tabela mudou, os vetores só
saem depois que a fila esvazia, para que várias mensagens que chegaram juntas deem um vetor novo só. `handle_data` passa
uma mensagem adiante ou a descarta.

## Contagem ao infinito

Notícia boa anda depressa: um caminho mais barato chega ao roteador a $k$ enlaces de distância depois de
$k$ rodadas. Notícia ruim não. Quando um enlace cai, um roteador pode ouvir de volta a sua rota antiga de
um vizinho que a aprendeu com ele mesmo, e os dois ficam subindo o custo um pouco de cada vez.

### Exemplo resolvido

A partir das tabelas estáveis acima, caem os enlaces 1–2 e 1–3, e nenhum caminho chega mais ao roteador 1.
Os custos até o roteador 1, rodada a rodada:

| Rodada | $D_2(1)$ | $D_3(1)$ | $D_4(1)$ | $D_5(1)$ | $D_6(1)$ |
|---|---|---|---|---|---|
| antes | 10 | 14 | 12 | 15 | 20 |
| 1 | 14 | 14 | 12 | 15 | 20 |
| 2 | 14 | 14 | 16 | 19 | 20 |
| 3 | 18 | 18 | 16 | 19 | 24 |
| 4 | 18 | 18 | 20 | 23 | 24 |

Na rodada 1, o roteador 2 perdeu o enlace até o 1, e o seu vizinho 4 ainda diz $D_4(1) = 12$; o roteador 2
fica com $2 + 12 = 14$ pelo 4, sem saber que o 12 do roteador 4 passava pelo 2. Na rodada 2, o roteador 4
ouve 14 do 2 e do 3 e fica com $2 + 14 = 16$. Os custos sobem 4 a cada duas rodadas e não param nunca,
porque nenhum vetor da rede diz que o roteador 1 não pode ser alcançado.

```mermaid
sequenceDiagram
    participant R2 as roteador 2
    participant R4 as roteador 4
    Note over R2: o enlace 1–2 cai
    R4->>R2: D4(1) = 12
    Note over R2: 2 + 12 = 14, pelo 4
    R2->>R4: D2(1) = 14
    Note over R4: 2 + 14 = 16, pelo 2
    R4->>R2: D4(1) = 16
    Note over R2: 2 + 16 = 18, pelo 4
```

### Os remédios de costume

- **Um infinito finito.** Os custos têm um teto, e um custo no teto quer dizer "inalcançável". O RIP, um
  protocolo de vetor de distâncias, conta saltos e usa 16 como infinito, então um laço como o de cima acaba
  em poucas rodadas, e uma rede pode ter no máximo 15 saltos de largura. O programa desta área, cujos enlaces têm
  custos, usa 1000: um caminho que custa 1000 ou mais não existe para ele.
- **Horizonte dividido** (*split horizon*). Um roteador não conta a um vizinho as rotas cujo próximo salto
  é esse vizinho. O roteador 4 não mandaria $D_4(1) = 12$ ao roteador 2, porque essa rota passa pelo 2.
- **Reverso envenenado** (*poisoned reverse*). O roteador manda essas rotas, com custo $\infty$. Resolve os
  laços de dois roteadores; um laço de três ou mais ainda pode contar para cima.

No programa, um vetor substitui inteiro o vetor que veio antes dele, então um destino que falta é o mesmo que um de custo
$\infty$, e os dois últimos remédios são a mesma coisa. Ele usa o reverso envenenado.

### O que o reverso envenenado não resolve

Numa linha de roteadores, todo laço é entre dois vizinhos, e o reverso envenenado acaba com todos. Onde os
enlaces formam um ciclo, não. Tome o ciclo 2, 4, 6, 5 de `links.config` quando o roteador 1 some:

1. o roteador 2 diz ao 4 e ao 5 que não há caminho;
2. o roteador 4 ainda tem o último vetor do 6, $D_6(1) = 20$, que não veio envenenado porque o 6 vai pelo 5 e
   não pelo 4. Ele fica com $10 + 20 = 30$ pelo 6;
3. o roteador 4 envenena essa rota para o 6 e a anuncia ao 2, que fica com $2 + 30 = 32$ e a anuncia ao 5, que a
   anuncia ao 6, que a anuncia ao 4.

A rota dá voltas no ciclo, mais cara a cada passo, até custar 1000.

`scripts/convergence.py` conta as tabelas que os roteadores imprimem depois que os enlaces do roteador 1 são cortados. Uma
execução deu:

| Topologia | Forma | Com reverso envenenado | Sem |
|---|---|---|---|
| `bakery-line` | uma linha de 8 | 8 | 4563 |
| `june-ring` | um anel de 8 | 17 | 1093 |
| `two-families` | dois triângulos e uma ponte | 545 | 1364 |
| `links` | a deste texto | 240 | 1493 |
| `street-market` | uma malha de 3 por 3 | 1379 | 4141 |

A contagem depende de qual vetor chega antes, então muda de uma execução para outra, e sempre termina com as tabelas
certas, porque o infinito é finito. Os protocolos que a evitam de todo mandam mais do que custos: o caminho inteiro, como o
BGP, ou o estado de cada enlace, para que cada roteador calcule os caminhos por si.

## UDP e sockets

Os roteadores do programa conversam por **UDP**, o User Datagram Protocol. O UDP manda **datagramas**: cada
um é uma mensagem sozinha, com um cabeçalho de 8 bytes que guarda a porta de origem, a porta de destino, o
comprimento e uma soma de verificação. Não há conexão para abrir, nem ordem, nem garantia de entrega: um
datagrama pode chegar duas vezes, atrasado ou não chegar. Isso combina com um protocolo de roteamento, que
manda o seu vetor de novo de tempos em tempos de qualquer jeito, e quer dizer que um socket só conversa com
todos os vizinhos.

Um **socket** é a ponta de uma comunicação que o sistema operacional dá a um programa, identificada na rede
por um endereço IP e uma porta. Para UDP sobre IPv4:

1. `socket(AF_INET, SOCK_DGRAM, IPPROTO_UDP)` pede o socket e devolve um descritor de arquivo, ou $-1$;
2. uma `struct sockaddr_in` guarda o endereço: `sin_family = AF_INET`, a porta na ordem de bytes da rede
   (`htons`, porque a rede manda o byte mais significativo primeiro) e o endereço IP, que o `inet_aton`
   transforma de texto como `"127.0.0.1"` nos seus 32 bits;
3. `bind` dá ao socket o seu próprio endereço, para que os datagramas mandados àquela porta cheguem a ele;
4. `sendto` manda um datagrama a um endereço, e `recvfrom` espera um e diz quem mandou.

```mermaid
sequenceDiagram
    participant A as roteador 1, porta 9001
    participant B as roteador 2, porta 9002
    A->>B: sendto: mensagem de controle, D1
    B->>A: sendto: mensagem de controle, D2
    A->>B: sendto: mensagem de dados para o roteador 6
    Note over B: procura o próximo salto até o 6 e a manda adiante
```

### No código

Em `src/services/socket.c`, `create_new_socket` faz os passos 1 e 2 e encerra o programa com uma mensagem quando o
`inet_aton` não aceita o endereço. `bind_socket` é o passo 3, e `send_message_socket` e `retrieve_message_socket` são o
passo 4. Um datagrama leva no máximo `MAX_BUFFER_LEN`, 512 bytes, que é espaço para o vetor de 32 roteadores; um maior é
recusado dos dois lados. `tests/socket_addresses.c` mostra cada caso.

Um datagrama pode vir de qualquer lugar. `receive_one`, em `src/services/routing_process.c`, compara o endereço que o
`recvfrom` deu com os dos vizinhos e joga os outros fora.

## A mensagem e a fila

### A mensagem

Uma mensagem do programa (`tp_message`, em `src/headers/message.h`) tem um cabeçalho, com o roteador a que
se destina, o roteador de onde vem, o seu tipo e o seu tempo de vida, e uma carga. Uma mensagem de **controle** leva um
vetor de distâncias, e uma mensagem de **dados** leva um texto de um roteador a outro. `to_string_message` escreve a
mensagem em JSON, que é o texto de um datagrama, e `parse_message` a lê de volta. Este é o primeiro vetor que o roteador 1
manda ao roteador 2, com 1000 para os roteadores que ele não sabe alcançar:

```json
{
  "header": {
    "destination_router_id": "2",
    "origin_router_id": "1",
    "type": "MESSAGE_CONTROL",
    "time_to_live": 32
  },
  "payload": "1=0 2=1000 3=1000"
}
```

O que vem da rede pode ser qualquer coisa, então `parse_message` aceita esta forma e nenhuma outra: um nome que falta ou
se repete, um tipo errado ou algo depois da última chave faz com que ele recuse a mensagem inteira.

### A fila

Um roteador recebe datagramas enquanto manda outros, então as mensagens esperam numa **fila**: a primeira a
entrar é a primeira a sair. `tp_struct_queue` (em `src/headers/queue.h`) é uma lista duplamente encadeada
com um ponteiro para cada ponta: `push_queue` põe na ponta esquerda e `pop_queue` tira da ponta direita,
então a mensagem que sai é a mais antiga. As duas levam $O(1)$ passos, qualquer que seja o tamanho.

Um roteador tem três threads. Uma tira datagramas do socket, uma tira linhas do teclado, e as duas só põem mensagens na
fila. A principal as tira e faz todo o resto, então a tabela de roteamento pertence a uma thread só e não precisa de
trava. A fila, sim, tem uma, com uma variável de condição: `take_queue` dorme até chegar uma mensagem ou passar um limite
de tempo. Com 100 mensagens esperando, a fila está cheia e um datagrama é jogado fora, como faz um roteador ocupado.

```mermaid
flowchart LR
    push([push_queue]) --> L
    subgraph fila
        L["most_left<br/>a mais nova"] <--> M["..."] <--> R["most_right<br/>a mais antiga"]
    end
    R --> pop([pop_queue])
```

Pôr A, depois B, depois C e tirar uma vez deixa C, B: o A saiu primeiro. `tests/queue_and_messages.c` põe e
tira mensagens e imprime as duas pontas depois de cada passo.

## Erros comuns

- **Tomar o enlace direto como a rota.** O enlace 1–3 custa 15 e o caminho pelo 2 e pelo 4 custa 14: a
  tabela vem dos vetores, não dos enlaces.
- **Confiar numa rota ouvida do vizinho pelo qual ela passa.** É isso que conta ao infinito; sem horizonte
  dividido, reverso envenenado ou um infinito finito, um enlace que cai nunca se acerta.
- **Esquecer a ordem dos bytes.** Uma porta escrita sem `htons` chega a outra porta numa máquina
  little-endian: 9000 é `0x2328`, lido de volta como `0x2823`, 10275.
- **Esperar que o UDP entregue.** Um datagrama pode se perder; um protocolo sobre UDP manda de novo, ou
  manda periodicamente, e não espera uma resposta para sempre.
- **Liberar o nó e não a mensagem.** As strings de uma mensagem têm memória própria, e o `destroy_message` as
  libera.
- **Um limite de tempo perto do período.** Aí um vetor atrasado ou perdido parece um vizinho morto, e as rotas vão e vêm.
- **Acreditar que o reverso envenenado acaba com toda contagem.** Ele acaba com as que são entre dois vizinhos; só um
  infinito finito acaba com todas.

## Confira

1. Escreva a equação de Bellman-Ford para $D_5(3)$ na topologia de `links.config` e ache o seu valor e o
   próximo salto.
2. Se o custo do enlace 2–4 subir de 2 para 20, que entradas da tabela do roteador 1 mudam?
3. No exemplo da contagem ao infinito, o que o roteador 4 mandaria ao roteador 2 na rodada 1 com horizonte
   dividido, e com reverso envenenado? Compare os dois com `./run computer-networks/routing-protocol demo`, passo 7.
4. Por que um datagrama precisa do comprimento no cabeçalho, se um segmento TCP não leva comprimento
   próprio?
5. Com um vetor a cada 100 ms e um limite de 500 ms, quais são o menor e o maior tempo que um roteador leva para perceber
   que um vizinho morreu?
6. Depois de `push_queue` de A, B e C e de um `pop_queue`, o que guardam `most_left` e `most_right`? Confira
   com `tests/queue_and_messages.c`.

## Referências

Os ISBNs e onde cada entrada foi conferida estão nas
[referências de redes de computadores](../../docs/references/computer-networks.md).

- KUROSE, J. F.; ROSS, K. W. Redes de computadores e a Internet: uma abordagem top-down. 5. ed. Pearson,
  2010. Vetores de distâncias, contagem ao infinito e reverso envenenado, e UDP.
- TANENBAUM, A. S. Redes de computadores. 5. ed. Pearson Prentice Hall, 2011. Algoritmos de roteamento,
  vetores de distâncias e a sua contagem ao infinito.
- PETERSON, L. L.; DAVIE, B. S. Computer networks: a systems approach. 5th ed. Morgan Kaufmann, 2011.
  O roteamento numa rede vista como grafo, e UDP.
- COMER, D. E. Redes de computadores e Internet. 4. ed. Bookman, 2007. Roteamento e UDP, em português.
- FOROUZAN, B. A. Comunicação de dados e redes de computadores. 4. ed. McGraw-Hill, 2008. Roteamento e UDP,
  em português.
- POSTEL, J. User Datagram Protocol. RFC 768, 1980. O cabeçalho do UDP, campo a campo.
- HEDRICK, C. Routing Information Protocol. RFC 1058, 1988. Um protocolo de vetor de distâncias, com o seu
  infinito de 16, os seus relógios, o horizonte dividido e os vetores provocados.
- The Open Group Base Specifications Issue 8 (IEEE Std 1003.1-2024). `socket`, `bind`, `htons`, `sendto`
  e `recvfrom`.
