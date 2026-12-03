[English](sockets.md) · **Português**

# Sockets: TCP, UDP e HTTP

Um programa chega à rede por sockets: pede ao sistema operacional uma ponta de uma conversa e depois lê e escreve
bytes. Este texto explica os dois tipos de conversa que a Internet oferece, um fluxo de bytes por TCP e datagramas
separados por UDP, o que um programa tem de fazer por conta própria em cada um, como um servidor espera por vários
clientes, e como o HTTP acha o fim de uma mensagem num fluxo que não tem mensagens.

**Antes de ler:** C, ponteiros e descritores de arquivo, processos e threads
([sincronização](../../operating-systems/notes/synchronisation.pt-BR.md)).
**Neste repositório:** [os servidores de eco, os seus clientes e o cliente HTTP](../sockets/README.pt-BR.md), e
[o protocolo de roteamento](../routing-protocol/README.pt-BR.md), cujos roteadores conversam por UDP.

## Do programa ao fio

Uma mensagem de uma aplicação desce pelas camadas, e cada uma põe um cabeçalho na frente dela:

```mermaid
flowchart LR
    A["aplicação<br/>GET / HTTP/1.1"] --> T["transporte<br/>TCP ou UDP: portas"] --> I["rede<br/>IP: endereços"] --> L["enlace<br/>quadros"]
```

- A camada de **rede**, o IP, leva um pacote de uma máquina a outra. Ela pode perder pacotes, repeti-los e
  entregá-los fora de ordem.
- A camada de **transporte** acrescenta as **portas**, que dizem para qual programa da máquina é o pacote. O UDP
  acrescenta pouco mais; o TCP transforma os pacotes num fluxo confiável.
- A camada de **aplicação** dá um sentido aos bytes: um eco, uma página da web.

Um **socket** é a ponta de uma conversa dentro de um programa. Ele tem um endereço, um endereço IP e uma porta, e uma
conexão TCP é identificada pelo par: o endereço do cliente e o endereço do servidor. É por isso que um servidor numa
porta só pode ter muitos clientes: cada conexão tem outro endereço do outro lado.

## TCP: um fluxo de bytes

O TCP dá ao programa de cada lado a impressão de um cano: os bytes saem na ordem em que entraram, todos eles, ou a
conexão termina com um erro.

### Como funciona

```mermaid
sequenceDiagram
    participant C as cliente
    participant S as servidor
    Note over S: socket, bind, listen
    C->>S: SYN, número de sequência x
    S->>C: SYN, ACK: número de sequência y, esperando x+1
    C->>S: ACK: esperando y+1
    Note over C,S: o connect() voltou, o accept() pode voltar
    C->>S: 12 bytes
    S->>C: ACK, e os 12 bytes do eco
    C->>S: FIN: o cliente não tem mais o que mandar
    S->>C: FIN: o recv() deu 0 no servidor, que fecha também
```

1. O `listen()` faz um socket que espera conexões, e o `accept()` dá um socket **novo** para cada uma.
2. O **aperto de mãos** de três segmentos combina os primeiros números de sequência. Cada byte tem um número, e uma
   confirmação diz qual byte quem recebe está esperando.
3. Um segmento que não é confirmado a tempo é mandado de novo. Um segmento que chega duas vezes ou fora de ordem vai
   para o seu lugar pelos números.
4. Cada lado anuncia uma **janela**, o espaço que resta no seu buffer, e o outro nunca manda mais do que isso. Quem
   para de ler faz quem manda parar.
5. Cada direção fecha por si, com um FIN, que o outro lado lê como um fim de arquivo: o `recv()` devolve 0.

### Exemplo resolvido: para onde vão as mensagens

Um cliente chama `send()` com os 12 bytes de `agua de coco`. O servidor chama `recv()` com um buffer de 5 bytes:

| Chamada no servidor | O que ela dá | O que resta no núcleo |
|---|---|---|
| `recv(fd, buffer, 5, 0)` | `agua ` | `de coco` |
| `recv(fd, buffer, 5, 0)` | `de co` | `co` |
| `recv(fd, buffer, 5, 0)` | `co` | nada |

O fluxo não tem marca de onde um `send()` terminou. Com um buffer grande, duas mensagens mandadas uma depois da outra
podem sair de um `recv()` só. E um `send()` pode aceitar só os primeiros bytes do que recebeu, quando não há espaço
para mais. Então todo programa sobre TCP precisa de dois laços: um que manda o que falta até não faltar nada, e um que
recebe até ter uma mensagem inteira, por uma regra da aplicação.

### No código

`net_send_all()`, em `sockets/src/net.c`, é o primeiro laço:

```c
while (length > 0) {
    ssize_t sent = send(fd, next, length, 0);
    if (sent >= 0) {
        next += sent;
        length -= (size_t)sent;
    } else if (errno == EAGAIN || errno == EWOULDBLOCK) {
        /* no room now: wait until poll() says that there is, or until the limit */
```

O segundo está em cada cliente. O cliente de eco sabe que o eco está inteiro porque sabe quantos bytes mandou; o
cliente HTTP, porque os cabeçalhos dizem.

## O impasse de um eco

Um cliente manda 16 MiB a um servidor de eco e só então começa a ler. Nenhum dos dois termina:

```mermaid
flowchart LR
    CS["o cliente espera no send():<br/>sem espaço"] --> B1["buffers do cliente ao servidor: cheios"] --> SS["o servidor espera no send():<br/>sem espaço"]
    SS --> B2["buffers do servidor ao cliente: cheios"] --> CS
```

O servidor para de ler enquanto espera para mandar, o cliente para de mandar, e ninguém esvazia o outro par de
buffers. O TCP funciona como deve, já que uma janela que se fecha faz quem manda esperar; é o programa que tem um ciclo
de esperas. O `tcp_echo_client` o quebra esperando pelas duas direções ao mesmo tempo: o `poll()` diz quando o socket
tem bytes para ler e quando tem espaço para mandar, e o cliente faz o que estiver pronto.

## Vários clientes ao mesmo tempo

O `recv()` bloqueia até chegarem bytes. Um servidor com um laço só pararia no primeiro cliente que não diz nada, então
ele precisa de um jeito de esperar por todos.

| Desenho | Quem espera | O que custa | O que pode dar errado |
|---|---|---|---|
| um processo por cliente | cada processo, no seu `recv()` | um `fork()` por conexão, memória por processo | [zumbis](../../operating-systems/notes/processes-and-descriptors.pt-BR.md), se o pai não recolhe os que terminaram |
| uma thread por cliente | cada thread, no seu `recv()` | uma pilha por thread | corridas de dados, já que a memória é compartilhada |
| um laço com `poll()` | o laço, por todos eles | o estado de cada cliente tem de ser guardado à mão | um passo lento segura todo mundo; ele usa um núcleo |

### Como funciona

O laço de `serve_poll.c`, resumido:

```text
repita:
    para cada cliente: peça "pode mandar" se ele tem bytes esperando, ou senão "tem bytes"
    poll()                                   # dorme até algo estar pronto
    para cada cliente pronto:
        se ele tem bytes esperando: mande o que couber
        senão: receba, depois mande o que couber; 0 bytes recebidos quer dizer que ele fechou
    se o socket que escuta está pronto: aceite um cliente novo
```

Um cliente com bytes esperando não é lido de novo até eles irem embora. Os buffers dele enchem, a janela dele se fecha,
e o cliente que não lê o seu eco é freado pelo TCP, sem frear mais ninguém.

Com $n$ clientes, cada `poll()` olha as $n$ entradas, então uma chamada custa $O(n)$ mesmo quando um cliente só está
pronto. Interfaces como o `epoll` do Linux guardam a lista no núcleo e devolvem só os prontos.

### Como parar

Um servidor que espera no `poll()` também tem de notar um sinal. O tratador só pode chamar algumas funções seguras,
então ele escreve um byte num pipe cuja outra ponta está na lista do `poll()`: o sinal vira mais um descritor pronto. Um
sinal é entregue a qualquer thread que não o bloqueie, então as threads dos clientes o bloqueiam e a principal o recebe.
Foi o Helgrind que mostrou que isso faltava na primeira versão de `serve_threads.c`.

## UDP: datagramas

O UDP acrescenta ao IP as portas, um comprimento e uma soma de verificação, num cabeçalho de 8 bytes, e mais nada.

- **Não há conexão.** Um socket manda para qualquer endereço com `sendto()` e recebe de qualquer endereço com
  `recvfrom()`, que diz quem mandou.
- Um **datagrama mantém as suas bordas**. Um `sendto()` é no máximo um `recvfrom()`, e o que não cabe no buffer de quem
  lê é jogado fora.
- Um datagrama pode **se perder, se repetir ou atrasar**, e quem mandou não fica sabendo. Também nada freia quem manda:
  quando o buffer de quem recebe está cheio, o próximo datagrama é descartado.
- O maior datagrama sobre IPv4 tem $65535 - 20 - 8 = 65507$ bytes: o maior pacote IP, menos os dois cabeçalhos.

### Exemplo resolvido: um limite de tempo e uma resposta atrasada

O cliente espera 300 ms por cada eco e manda de novo quando ele não vem. Se o eco só tinha atrasado, chegam dois ecos do
mesmo datagrama, e o segundo parece a resposta ao datagrama seguinte. Com um número na frente de cada datagrama, o
cliente consegue distinguir:

```mermaid
sequenceDiagram
    participant C as cliente
    participant S as servidor
    C->>S: 1, "pao"
    Note over C: 300 ms sem eco
    C->>S: 1, "pao" (de novo)
    S->>C: 1, "pao" (atrasado)
    Note over C: número 1: é a resposta
    C->>S: 2, "de"
    S->>C: 1, "pao"
    Note over C: número 1 e não 2: ignorado
    S->>C: 2, "de"
```

Isto é o **para-e-espera**, o protocolo mais simples que torna confiável uma rede com perdas: uma mensagem por vez, um
número, um relógio e uma repetição. O TCP faz o mesmo com muitos segmentos a caminho ao mesmo tempo. Esperar cada eco
custa velocidade: com uma ida e volta de $R$ e mensagens de $L$ bytes, o para-e-espera manda no máximo $L / R$ bytes por
segundo, seja qual for a capacidade da rede.

Se cada datagrama e cada eco se perde com probabilidade $p$, uma tentativa dá certo com probabilidade $(1 - p)^2$, e o
número de tentativas até uma dar certo tem a média

$$
\frac{1}{(1 - p)^2}.
$$

### No código

`exchange()`, em `sockets/src/udp_echo_client.c`, é o para-e-espera, e `receive_reply()` ignora o que tem outro número. O
cliente também chama `connect()` no seu socket UDP. Isso não manda nada: fixa o endereço do outro lado, de modo que
datagramas de outros lugares não são entregues e um erro ICMP, como uma porta que ninguém usa, volta como `ECONNREFUSED`
na próxima chamada.

## Qual dos dois usar

O TCP serve ao que tem de chegar inteiro e em ordem: arquivos, páginas, correio. O UDP serve ao que vai ser mandado de
novo de qualquer jeito ou é inútil quando atrasa: uma tabela de roteamento que sai a cada poucos segundos, uma pergunta
de resposta curta, som ao vivo. Um programa sobre UDP que começa a acrescentar números, confirmações, repetições e uma
janela está escrevendo o TCP de novo.

## Nagle e a confirmação atrasada

Um programa que manda um byte por vez mandaria 40 bytes de cabeçalhos com cada um. O **algoritmo de Nagle** evita isso:
enquanto um segmento mais antigo não foi confirmado, um pequeno espera, para sair junto com o que vier depois. Do outro
lado, uma **confirmação é atrasada** por um momento, uns 40 ms no Linux, na esperança de sair junto com uma resposta.

Cada um é razoável, e juntos eles podem parar uma conversa. O servidor de eco tira 4096 bytes por vez e o cliente manda
8192:

1. o servidor recebe 4096 bytes e os devolve: nada está esperando confirmação, então eles saem;
2. ele recebe os outros 4096 e os manda: são menos do que um segmento cheio no localhost, e a primeira parte não foi
   confirmada, então o algoritmo de Nagle os segura;
3. o cliente tem metade do eco e nada a dizer até ele estar inteiro, então a sua confirmação espera o relógio;
4. uns 40 ms depois a confirmação sai e a segunda metade vem atrás.

Medida com o `echo_benchmark`, a ida e volta mediana desses 8192 bytes foi de 24,7 µs com o algoritmo desligado e de
44.734 µs com ele ligado. O `TCP_NODELAY` o desliga, e o servidor faz isso se não receber `--nagle`. Escrever uma mensagem
com um `send()` só é a outra cura, quando o programa tem a mensagem inteira.

## HTTP: mensagens num fluxo

O HTTP/1.1 é texto sobre uma conexão TCP. O cliente manda um pedido, e o servidor uma resposta:

```text
GET /menu?day=friday HTTP/1.1          HTTP/1.1 200 OK
Host: 127.0.0.1:8080                   Content-Type: text/plain
Connection: close                      Content-Length: 58
(uma linha vazia)                      (uma linha vazia)
                                       capivara burger...
```

Cada linha termina com CR e LF, os bytes 13 e 10. A primeira linha da resposta é a **linha de status**: a versão, um
código de três dígitos, cujo primeiro dá a classe (1 espere, 2 deu certo, 3 procure em outro lugar, 4 o pedido está
errado, 5 o servidor falhou), e um texto para pessoas. Depois vêm os **cabeçalhos**, um por linha, cujos nomes não
dependem de maiúsculas, e uma linha vazia.

### Onde o corpo termina

O fluxo não tem bordas, então a resposta tem de dizer onde o seu corpo termina. A RFC 9112 dá uma ordem, e vale a
primeira regra que se aplica:

1. uma resposta 1xx, 204 ou 304 nunca tem corpo, digam o que disserem os cabeçalhos;
2. com `Transfer-Encoding: chunked`, o corpo é uma sequência de pedaços e termina no de tamanho 0;
3. com `Content-Length: n`, ele tem `n` bytes;
4. senão, ele vai até o servidor fechar a conexão.

Nos três primeiros casos, uma conexão que fecha antes do fim é um erro, e o cliente consegue perceber. No quarto, um
corpo cortado no meio parece um inteiro.

### Exemplo resolvido: pedaços

Um servidor que não sabe o comprimento de antemão manda cada pedaço com o tamanho na frente, em hexadecimal:

```text
10                       seguem 16 bytes
capivara burger\n
D;flavour=caju           13 bytes; o que vem depois do ; é uma extensão
suco de caju\n
1d                       29 bytes
pastel de vento, extra vento\n
0                        o último pedaço
X-Wind: extra            um cabeçalho que veio depois do corpo
                         a linha vazia que termina a resposta
```

O cliente junta $16 + 13 + 29 = 58$ bytes. O fim de linha depois dos dados de cada pedaço não faz parte dele.

### Ler aos pedaços

Um `recv()` pode terminar no meio de um cabeçalho, do tamanho de um pedaço ou entre o CR e o LF. Um analisador que
procura uma linha inteira no que uma chamada deu funciona no localhost e falha numa rede de verdade. O
`http_response_feed()`, em `sockets/src/http.c`, é em vez disso uma máquina de estados: ele aceita qualquer número de
bytes, guarda a linha inacabada e o número de bytes que faltam do corpo, e lembra em que parte da resposta está. O teste
o alimenta com a mesma resposta cortada em duas em cada byte possível e espera sempre o mesmo resultado.

A análise leva $O(n)$ passos para $n$ bytes: cada byte é copiado uma vez para o seu lugar, e um buffer que dobra quando
enche copia, em todas as suas mudanças, menos bytes do que o seu último tamanho.

## Erros comuns

- **Tomar um `recv()` por uma mensagem.** Funciona enquanto as mensagens são pequenas e as máquinas estão perto.
- **Ignorar quantos bytes o `send()` aceitou.** O fim de uma mensagem grande some.
- **Escrever tudo antes de ler qualquer coisa.** Os dois lados esperam para sempre quando os buffers enchem.
- **Esperar um datagrama sem limite.** Se ele se perdeu, nada vai chegar nunca.
- **Tomar qualquer datagrama pela resposta.** Um atrasado pertence a uma pergunta mais antiga.
- **Esquecer que uma conexão que se foi mata.** Um `send()` para ela levanta o SIGPIPE, que termina o programa se não for
  ignorado; aí a chamada devolve `EPIPE`.
- **Confiar num comprimento que veio da rede.** O `Content-Length` e os tamanhos dos pedaços podem ser negativos, enormes
  ou diferentes em dois cabeçalhos. Eles têm de ser conferidos antes de se pedir memória.

## Confira

1. Um cliente chama `send()` três vezes com 100 bytes cada. Quantas vezes o `recv()` pode voltar no servidor, e com
   quantos bytes? Responda para o TCP e para o UDP.
2. Por que o `recv()` pode devolver 0 num socket TCP e num socket UDP, e o que isso quer dizer em cada caso?
3. Com `udp_echo_server --drop 3`, quais datagramas do cliente são mandados duas vezes? Confira com `--trace` nos dois
   lados.
4. Uma resposta tem `Content-Length: 58` e a conexão fecha depois de 8 bytes. O que imprimiria um cliente que lê até o fim
   da conexão? Veja o que o `http_client` diz com `./run computer-networks/sockets run http /short-body`.
5. No exemplo do algoritmo de Nagle, o que muda se o buffer do servidor tiver 8192 bytes? Experimente com
   `tcp_echo_server --nagle --buffer 8192` e `echo_benchmark --size 8192 --round-trips 100`.

## Referências

Os ISBNs e onde cada entrada foi conferida estão nas
[referências de redes de computadores](../../docs/references/computer-networks.md).

- KUROSE, J. F.; ROSS, K. W. Redes de computadores e a Internet: uma abordagem top-down. 5. ed. Pearson, 2010. As camadas
  da aplicação para baixo, HTTP, UDP e TCP.
- TANENBAUM, A. S. Redes de computadores. 5. ed. Pearson Prentice Hall, 2011. A camada de transporte, e sockets.
- PETERSON, L. L.; DAVIE, B. S. Computer networks: a systems approach. 5th ed. Morgan Kaufmann, 2011. TCP, UDP e
  protocolos que mandam de novo.
- EDDY, W. (ed.). Transmission Control Protocol (TCP). RFC 9293, 2022. O aperto de mãos, as janelas e o fechamento.
- POSTEL, J. User Datagram Protocol. RFC 768, 1980. O UDP inteiro, em três páginas.
- POSTEL, J. Echo Protocol. RFC 862, 1983. O serviço de eco, por TCP e por UDP.
- FIELDING, R.; NOTTINGHAM, M.; RESCHKE, J. (ed.). HTTP/1.1. RFC 9112, 2022. As mensagens, os pedaços e onde um corpo
  termina. O sentido dos códigos e dos cabeçalhos está em HTTP Semantics, RFC 9110, 2022.
- NAGLE, J. Congestion Control in IP/TCP Internetworks. RFC 896, 1984. O algoritmo, e o problema que ele resolve.
- BRADEN, R. (ed.). Requirements for Internet Hosts - Communication Layers. RFC 1122, 1989. A confirmação atrasada.
- The Open Group Base Specifications Issue 8 (IEEE Std 1003.1-2024). `poll`, `send`, `recv` e as outras chamadas.
