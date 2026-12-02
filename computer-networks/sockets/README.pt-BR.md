[English](README.md) · **Português**

# Sockets: eco por TCP e UDP e um cliente HTTP

Servidores e clientes de eco por TCP e por UDP, e um cliente HTTP/1.1 mínimo, escritos em C direto sobre as
chamadas de socket. Eles rodam em `127.0.0.1` e podem imprimir cada chamada que fazem, então dá para seguir a
camada de transporte e a camada de aplicação byte por byte.

| | |
|---|---|
| Área | [Redes de computadores](../README.pt-BR.md) |
| Linguagem e ferramentas | C11 com sockets e threads POSIX, Make, AddressSanitizer, UBSan, Helgrind; Python 3 para os testes |
| Roda em | `c-cpp` |

Os programas são em C porque a interface de sockets é uma interface de C: o que o código chama é o que o sistema
operacional oferece.

## O que pede

Um servidor de eco devolve o que recebe. É o menor programa em que os dois protocolos de transporte da Internet
mostram no que diferem, e o HTTP é a camada de cima:

- um servidor de eco TCP que atende vários clientes ao mesmo tempo, e o seu cliente;
- um servidor de eco UDP e um cliente que não espera para sempre uma resposta que pode nunca vir;
- um cliente HTTP/1.1 que manda um GET e imprime a linha de status, os cabeçalhos e o corpo;
- leituras e escritas parciais tratadas em toda parte, e o corpo da resposta contado pelo `Content-Length`;
- um script que sobe os servidores e roda os clientes no localhost.

## Como rodar

### Em container

Da raiz do repositório (o [guia de execução](../../docs/running.pt-BR.md) explica a preparação da primeira vez):

```sh
./run computer-networks/sockets test                       # compila e roda os testes
./run computer-networks/sockets demo                       # passa uma sessão com roteiro, sem entrada
./run computer-networks/sockets run tcp "agua de coco"     # um servidor TCP e o seu cliente, com cada chamada
./run computer-networks/sockets run udp-lossy um dois      # UDP, por um servidor que ignora metade
./run computer-networks/sockets run http /chunked          # um GET a um servidor local de respostas fixas
./run computer-networks/sockets run benchmark              # latência e vazão de cada servidor
./run computer-networks/sockets run help                   # os comandos do run
./run computer-networks/sockets shell                      # abre um shell na mesma imagem
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. Cada `./run` é um contêiner separado e sem
rede, por isso o `run` sobe o servidor e o cliente juntos. O `run tcp` e o `run udp` sem mensagem mandam as linhas
que você digita, até o Ctrl+D, e `DESIGN=threads` dentro do `shell` escolhe o desenho do servidor TCP.

### Nativo

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | `gcc`, `make` e `python3`; `clang-format` e `valgrind` para os testes | `make`, e depois `sh scripts/localhost.sh tcp "agua de coco"`, `sh scripts/demo.sh` e `make test` |
| macOS | as ferramentas de linha de comando do Xcode e `python3`; `clang-format` para os testes | os mesmos comandos |
| Windows | WSL, com os requisitos do Linux | os comandos do Linux |

Com dois terminais, os programas de `build/` também rodam separados: `build/tcp_echo_server --port 9000` em um e
`build/tcp_echo_client 9000` no outro. Cada um tem `--help`. Os comandos foram conferidos no Linux, dentro do
contêiner, e não no macOS nem no WSL.

### Os programas

| Programa | O que faz |
|---|---|
| `tcp_echo_server [--design poll\|processes\|threads]` | devolve a cada cliente o que ele manda |
| `tcp_echo_client PORT [MESSAGE...]` | manda cada mensagem, ou a entrada padrão, e imprime o eco |
| `udp_echo_server [--drop N]` | devolve cada datagrama, ou ignora um a cada `N` |
| `udp_echo_client PORT [MESSAGE...]` | manda cada mensagem num datagrama, espera `--timeout` e tenta `--tries` vezes |
| `http_client URL` | manda um GET a uma URL `http://` e imprime a resposta |
| `echo_benchmark PORT` | mede um servidor de eco e imprime a linha de uma tabela |

Os servidores escutam só em `127.0.0.1`, numa porta que o sistema escolhe se não houver `--port`, e a imprimem na
primeira linha. O código de saída é 0 quando deu certo, 1 quando a rede falhou e 2 para uma linha de comando
errada. `--trace` imprime cada envio e cada recebimento, e `--no-color` ou `NO_COLOR` desliga as cores.

### Exemplo

```text
$ ./run computer-networks/sockets run http /
client build/http_client --trace http://127.0.0.1:45133/
> GET / HTTP/1.1
> Host: 127.0.0.1:45133
> User-Agent: sockets-http-client
> Accept: */*
> Connection: close
>
* received 123 bytes
* body: 58 bytes, as many as Content-Length says
HTTP/1.1 200 OK
Content-Type: text/plain
Content-Length: 58

capivara burger
suco de caju
pastel de vento, extra vento
server
    listening on 127.0.0.1:45133 (http)
```

## TCP e UDP, lado a lado

Os mesmos 12 bytes passam pelos dois servidores, cada um com um buffer pequeno demais para eles. Estas trocas
foram capturadas com `--trace`, e `./run computer-networks/sockets demo` as repete.

**O TCP é um fluxo de bytes.** O servidor tira 5 bytes por vez. O que ele não tirou fica no buffer do núcleo para
o próximo `recv()`, e o cliente recebe os 12:

```text
$ build/tcp_echo_client --trace 40363 "agua de coco"        client 1: connected from 127.0.0.1:49076
tcp_echo_client: sent 12 bytes                              client 1: recv() gave 5 bytes
                                                            client 1: send() took 5 bytes
                                                            client 1: recv() gave 5 bytes
                                                            client 1: send() took 5 bytes
                                                            client 1: recv() gave 2 bytes
                                                            client 1: send() took 2 bytes
tcp_echo_client: received 12 bytes                          client 1: closed after 12 bytes
agua de coco
```

Um `send()` virou três `recv()` no servidor, e três `send()` viraram um `recv()` no cliente. O número de chamadas
de um lado não diz nada sobre o outro, então um programa que usa TCP precisa saber por conta própria onde uma
mensagem termina.

**O UDP manda datagramas.** O servidor tira 9 bytes de cada um: 4 do número que o cliente põe na frente e 5 de
texto. O resto do datagrama é jogado fora, e nenhuma chamada seguinte o encontra:

```text
$ build/udp_echo_client --trace 33504 "agua de coco"        datagram 1 from 127.0.0.1:59513: 9 bytes,
udp_echo_client: sent datagram 1, 12 bytes, try 1             the rest did not fit in the buffer
udp_echo_client: received the echo of datagram 1, 5 bytes
udp_echo_client: the echo of datagram 1 has 5 bytes and 12 were sent
```

**O UDP perde datagramas e não avisa.** Este servidor ignora um a cada dois. O cliente só percebe porque conta o
tempo, e manda de novo:

```text
$ build/udp_echo_client --timeout 300 --trace 50146 pao de
udp_echo_client: sent datagram 1, 3 bytes, try 1            datagram 1 from 127.0.0.1:51924: 7 bytes
udp_echo_client: received the echo of datagram 1, 3 bytes
udp_echo_client: sent datagram 2, 2 bytes, try 1            datagram 2 from 127.0.0.1:51924: 6 bytes, dropped on purpose
udp_echo_client: no echo in 300 ms
udp_echo_client: sent datagram 2, 2 bytes, try 2            datagram 3 from 127.0.0.1:51924: 6 bytes
udp_echo_client: received the echo of datagram 2, 2 bytes
```

| | TCP | UDP |
|---|---|---|
| Antes do primeiro byte | o `connect()` faz um aperto de mãos, e falha quando ninguém escuta | nada; o `connect()` só fixa o endereço |
| O servidor tem | um socket que escuta e um por cliente, e por isso precisa de um desenho para esperar por todos | um socket para todos os clientes |
| Um `recv()` dá | alguns bytes do fluxo, de 1 até o que foi pedido | um datagrama inteiro, ou o começo dele |
| Uma mensagem vazia | não existe: 0 bytes quer dizer que o outro lado fechou | é um datagrama como os outros |
| O que se perde | é mandado de novo pelo núcleo | está perdido, e o programa decide o que fazer |
| O que atrasa ou se repete | é posto em ordem pelo núcleo | chega assim mesmo: o cliente compara o número na frente do datagrama |
| O fim | o outro lado vê como um fim de arquivo | ninguém vê |
| Ninguém na porta | `Connection refused` no `connect()` | o mesmo erro, uma chamada depois, quando a mensagem ICMP volta |
| Quem manda rápido demais | é freado, porque os buffers enchem | transborda o buffer de quem recebe e perde datagramas |

## Conceitos

- **Leituras e escritas parciais.** O `send()` pode aceitar menos bytes do que recebeu, e o `recv()` dá o que já
  chegou. `net_send_all()`, em [`src/net.c`](src/net.c), segue de onde a última chamada parou, e cada cliente
  conta os bytes que espera.
- **O impasse de um eco.** Um cliente que manda uma entrada grande antes de ler qualquer coisa enche os buffers
  das duas direções, e os dois lados esperam para sempre. O `tcp_echo_client` espera pelas duas direções com
  `poll()`.
- **Três desenhos para vários clientes.** Um processo por cliente, uma thread por cliente, ou uma thread só, que
  pergunta ao `poll()` quais sockets estão prontos. Os dois primeiros bloqueiam em chamadas simples; o terceiro
  guarda um pequeno estado por cliente.
- **Limite de tempo e repetição.** Por UDP, o cliente manda um datagrama, espera até um limite e o manda de novo
  até `--tries` vezes. Um número na frente distingue um eco atrasado do que ele espera.
- **O fim de uma mensagem HTTP.** O corpo termina onde os cabeçalhos dizem: no pedaço de tamanho zero quando o
  corpo vem em pedaços, depois de `Content-Length` bytes quando há esse cabeçalho, e senão quando a conexão fecha.
  O analisador de [`src/http.c`](src/http.c) aceita partes de qualquer tamanho e guarda o estado entre elas.

```mermaid
flowchart LR
    F["feed(bytes)"] --> S["linha de status"] --> H["cabeçalhos"]
    H -->|"1xx"| S
    H -->|"204, 304"| E["completa"]
    H -->|"Transfer-Encoding: chunked"| C["tamanho do pedaço"]
    C --> D["dados do pedaço"] --> C
    C -->|"tamanho 0"| T["cabeçalhos finais"] --> E
    H -->|"Content-Length: n"| B["n bytes"] --> E
    H -->|"nenhum dos dois"| U["até fechar"] --> E
```

A explicação completa está em [Sockets: TCP, UDP e HTTP](../notes/sockets.pt-BR.md).

## Testes

`make test` roda tudo duas vezes, com os programas compilados com AddressSanitizer e UBSan e com os comuns:

- a conferência de estilo do `clang-format`;
- `tests/unit_tests.c`: o analisador de HTTP alimentado com uma resposta cortada em duas em cada byte, em partes
  de 1 a 8 bytes e interrompida em cada byte; as respostas que ele recusa e por quê; as URLs; um milhão de bytes
  por um socket que aceita alguns milhares por vez; e os limites das esperas;
- `tests/test_integration.py`: 31 testes que rodam os programas como processos. Bytes aleatórios, até 16 MiB por
  TCP e até o maior datagrama por UDP, têm de voltar iguais, por cada desenho, com vários clientes ao mesmo tempo,
  com um cliente que não diz nada e com um que some. Servidores escritos em Python perdem, atrasam e repetem
  datagramas. O cliente HTTP lê as respostas fixas de [`tests/fixed_http_server.py`](tests/fixed_http_server.py),
  inteiras, byte por byte e em partes, e tem de imprimir o que o `http.client` do Python lê. O Helgrind procura
  corridas de dados no desenho com threads.

Nenhum teste espera um tempo fixo: cada um espera por uma linha, por bytes ou pelo fim de um processo. Uma falha
imprime a frase que o teste demonstra e a diferença.

```sh
./run computer-networks/sockets test
```

`sh tests/run-tests.sh lost` roda só os testes entre processos que têm `lost` no nome.

## Limitações

- Os servidores escutam em IPv4 e só em `127.0.0.1`. Os clientes também se conectam a endereços IPv6.
- O cliente UDP espera cada eco antes de mandar o próximo datagrama, com um limite de tempo fixo: não mede a ida e
  volta e não vai mais devagar quando há perdas.
- O número na frente dos datagramas UDP é para o cliente. Um servidor de outro programa que não o devolva igual
  parece um que não responde.
- O cliente HTTP só faz GET, sem TLS, redirecionamentos, cookies, compressão nem conexões reaproveitadas. O corpo
  fica na memória e pode ter até 64 MiB, e os cabeçalhos até 64 KiB.
- O corpo e os cabeçalhos são impressos como chegam, então um servidor pode mandar sequências de controle ao
  terminal.
- O servidor TCP atende 128 clientes por vez; os outros esperam na fila do sistema.
- O macOS recusa datagramas acima de 9216 bytes se o limite dele não for aumentado, então é de se esperar que o
  teste de UDP com o maior datagrama falhe lá.

## Além do enunciado

- **Corpos em pedaços**: o cliente HTTP decodifica `Transfer-Encoding: chunked`, com extensões e cabeçalhos
  finais, e pula as respostas 1xx que vêm antes da definitiva. Experimente
  `./run computer-networks/sockets run http /chunked`.
- **Três desenhos do servidor TCP**, em [`src/serve_poll.c`](src/serve_poll.c),
  [`src/serve_processes.c`](src/serve_processes.c) e [`src/serve_threads.c`](src/serve_threads.c), atrás das
  mesmas opções: `build/tcp_echo_server --design threads`.
- **Um servidor que perde datagramas de propósito**: `build/udp_echo_server --drop 3`.
- **Uma medição** da ida e volta: `./run computer-networks/sockets run benchmark`. Uma execução, no contêiner, num
  notebook com um i7-13620H (16 threads) que também estava ocupado com outros contêineres, 20.000 mensagens por
  cliente:

  | Servidor | Clientes | Bytes | Mediana (µs) | Percentil 99 (µs) | Idas e voltas/s | Perdidos |
  |---|---|---|---|---|---|---|
  | TCP, `poll` | 1 | 64 | 11,2 | 33,3 | 79.464 | 0 |
  | TCP, `poll` | 32 | 64 | 306,5 | 2.950,4 | 66.875 | 0 |
  | TCP, processos | 1 | 64 | 11,2 | 51,2 | 49.972 | 0 |
  | TCP, processos | 32 | 64 | 30,5 | 1.104,2 | 325.275 | 0 |
  | TCP, threads | 1 | 64 | 11,6 | 48,9 | 50.468 | 0 |
  | TCP, threads | 32 | 64 | 38,7 | 1.228,2 | 270.922 | 0 |
  | UDP | 1 | 64 | 15,2 | 60,3 | 53.993 | 0 |
  | UDP | 32 | 64 | 367,3 | 4.552,8 | 59.631 | 0 |
  | UDP | 32 | 8192 | 117,4 | 1.273,5 | 55.753 | 1.216 |

  Com um cliente, os desenhos se equivalem. Com 32, os servidores de uma thread ficam no que um núcleo faz, e os de
  um processo ou uma thread por cliente usam os outros núcleos. O servidor UDP, com um socket só, perde datagramas
  quando 32 clientes mandam 8 KiB ao mesmo tempo, porque eles não cabem no seu buffer de recepção. Os números mudam
  de uma execução para outra; a ordem entre as linhas com 32 clientes não mudou nas que foram feitas.
- **O algoritmo de Nagle contra a confirmação atrasada**: o servidor desliga o algoritmo, e `--nagle` o deixa
  ligado. Uma mensagem de 8192 bytes, que o servidor devolve em duas partes de 4096, teve ida e volta mediana de
  24,7 µs sem ele e de 44.734 µs com ele. O [texto](../notes/sockets.pt-BR.md#nagle-e-a-confirmação-atrasada)
  explica por quê.

## Referências

- KUROSE, J. F.; ROSS, K. W. Redes de computadores e a Internet: uma abordagem top-down. 5. ed. Pearson, 2010.
- TANENBAUM, A. S. Redes de computadores. 5. ed. Pearson Prentice Hall, 2011.
- PETERSON, L. L.; DAVIE, B. S. Computer networks: a systems approach. 5th ed. Morgan Kaufmann, 2011.
- EDDY, W. (ed.). Transmission Control Protocol (TCP). RFC 9293, 2022.
- POSTEL, J. User Datagram Protocol. RFC 768, 1980.
- POSTEL, J. Echo Protocol. RFC 862, 1983.
- FIELDING, R.; NOTTINGHAM, M.; RESCHKE, J. (ed.). HTTP Semantics. RFC 9110, 2022, e HTTP/1.1. RFC 9112, 2022.
- NAGLE, J. Congestion Control in IP/TCP Internetworks. RFC 896, 1984.
- BRADEN, R. (ed.). Requirements for Internet Hosts - Communication Layers. RFC 1122, 1989.
- The Open Group Base Specifications Issue 8 (IEEE Std 1003.1-2024), para as chamadas de socket.

Onde e quando cada entrada foi conferida está nas
[referências de redes de computadores](../../docs/references/computer-networks.md). O
[protocolo de roteamento](../routing-protocol/README.pt-BR.md) desta área também é construído sobre sockets UDP.
