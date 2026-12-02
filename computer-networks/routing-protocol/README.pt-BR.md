[English](README.md) · **Português**

# Protocolo de roteamento

Um protocolo de roteamento por vetor de distâncias em C. Cada roteador é um processo que conversa com os vizinhos
por UDP, acha a rota mais barata até cada outro roteador sem ver a rede inteira, percebe quando um vizinho para e
passa mensagens adiante, salto por salto. Um script sobe uma rede inteira no localhost a partir de um arquivo de
topologia e compara as tabelas dos roteadores com os caminhos mínimos.

| | |
|---|---|
| Área | [Redes de computadores](../README.pt-BR.md) |
| Linguagem e ferramentas | C (GNU C11) com threads POSIX, GCC, Make, AddressSanitizer, UBSan, Helgrind, clang-format; Python 3 para os scripts e os testes |
| Roda em | `c-cpp` |

## O que pede

Um conjunto de roteadores, cada um um processo com a sua própria porta UDP, tem de achar a rota mais barata
até cada outro roteador sem que nenhum deles veja a rede inteira:

- um arquivo de configuração dos roteadores e um dos enlaces com os seus custos;
- vetores de distâncias trocados entre vizinhos, de tempos em tempos, em mensagens de controle;
- a tabela de roteamento calculada com a equação de Bellman-Ford, e impressa quando muda;
- um enlace que cai percebido por um limite de tempo, com um remédio contra a contagem ao infinito;
- mensagens de dados passadas adiante pelas rotas, salto por salto;
- um script que sobe vários roteadores no localhost a partir de um arquivo de topologia.

## Como rodar

### Em container

Da raiz do repositório (o [guia de execução](../../docs/running.pt-BR.md) explica a preparação da primeira vez):

```sh
./run computer-networks/routing-protocol test     # compila e roda as conferências e os testes com redes
./run computer-networks/routing-protocol demo     # passa uma sessão com roteiro, sem entrada
./run computer-networks/routing-protocol run      # sobe seis roteadores e aceita comandos para eles
./run computer-networks/routing-protocol run topologies/street-market.config --live    # com as tabelas na tela
./run computer-networks/routing-protocol shell    # abre um shell na imagem c-cpp
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. O `run` aceita um arquivo de topologia, a partir
desta pasta, e `--interval`, `--timeout`, `--no-poisoned-reverse`, `--live` e `--no-color`; `run --help` descreve cada
um. No `shell`, `python3 scripts/convergence.py` mede a convergência de cada topologia.

### Nativo

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | `gcc`, `make` e `python3`; `valgrind` e `clang-format` para os testes | `make`, e depois `python3 scripts/network.py`, `python3 scripts/demo.py` e `sh tests/run-tests.sh` |
| macOS | Docker ou Podman | os comandos do contêiner; o código evita o que o macOS não tem, e não foi experimentado lá |
| Windows | WSL, com os requisitos do Linux | os comandos do Linux |

`make clean` apaga os objetos e o programa. Os comandos foram conferidos no Linux, dentro do contêiner, e não no macOS
nem no WSL.

Um roteador também roda sozinho, um por terminal, nas portas de `src/config/routers.config`:
`./sockets-and-routing 1` em um, `./sockets-and-routing 2` em outro. `help` lista o que ele aceita: `send`, `table`,
`cut`, `restore`, `cost` e `quit`.

### Exemplo

```text
$ ./run computer-networks/routing-protocol run
from \ to         1         2         3         4         5         6
        1         0  10 via 2  14 via 2  12 via 2  15 via 2  20 via 2
        2  10 via 1         0   4 via 4   2 via 4   5 via 5  10 via 5
        3  14 via 4   4 via 4         0   2 via 4   9 via 4  12 via 4
        4  12 via 2   2 via 2   2 via 3         0   7 via 2  10 via 6
        5  15 via 2   5 via 2   9 via 2   7 via 2         0   5 via 6
        6  20 via 5  10 via 5  12 via 4  10 via 4   5 via 5         0
network> send 1 3 oi
1 -> 2 -> 4 -> 3: delivered, cost 14
network> stop 4
the routers agree again after 0.999 s and 13 new tables
network> send 1 3 oi
1 -> 3: delivered, cost 15
```

Um roteador sozinho imprime a sua própria tabela quando ela muda:

```text
$ ./sockets-and-routing 1
[  0.000 s] router 1: listening on UDP port 25001, 2 neighbours
[  0.001 s] router 1: neighbour 2 is up: a vector came
[  0.001 s] router 1: 1 route changed
   to   cost   next hop
    1      0   itself
    2     10   2
    3      -   no path
```

## Arquivos de configuração

Os dois são texto, com um item por linha, e `#` começa um comentário.

| Arquivo | Linha | Exemplo | Limites |
|---|---|---|---|
| enlaces (`src/config/links.config`, `topologies/`) | `roteador_a roteador_b custo` | `1 2 10` | ids de 1 a 9999, custo de 1 a 999, um enlace entre dois roteadores, igual nas duas direções |
| roteadores (`src/config/routers.config`) | `id porta endereço` | `1 25001 127.0.0.1` | no máximo 32 roteadores, endereços IPv4 |

Um roteador lê o arquivo de enlaces e guarda só os seus. O `scripts/network.py` lê só um arquivo de enlaces: ele deixa
o sistema escolher as portas, escreve ele mesmo o arquivo de roteadores e dá a cada roteador o seu socket já aberto.

## Formato das mensagens

Cada datagrama é uma mensagem em JSON, de no máximo 512 bytes:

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

| Tipo | Carga | O que faz o roteador que a recebe |
|---|---|---|
| `MESSAGE_CONTROL` | o vetor de distâncias de um vizinho, `roteador=custo` com espaços no meio; 1000 quer dizer "sem caminho" | troca o último vetor daquele vizinho e calcula a sua tabela de novo |
| `MESSAGE_DATA` | qualquer texto | fica com ela se for o destino; senão tira 1 do tempo de vida e a passa adiante, ou a descarta no 0 |

Um datagrama de um endereço que não é de um vizinho, um que não tem essa forma e um vetor em nome de outro roteador são
ignorados e contados.

## Conceitos

- **Vetor de distâncias.** Cada roteador guarda o último vetor de cada vizinho e calcula
  $`D_x(y) = \min_{v \in N(x)} \{ c(x, v) + D_v(y) \}`$, a equação de Bellman-Ford; o vizinho que dá o mínimo é o
  próximo salto.
- **Vetores periódicos e provocados.** Um vetor sai a cada intervalo e também quando a tabela muda. Um vizinho em
  silêncio por mais do que o limite de tempo está perdido, e o seu vetor é esquecido.
- **Contagem ao infinito.** Quando um roteador some, rotas antigas até ele podem dar voltas entre os outros, mais caras a
  cada vez. O reverso envenenado acaba com isso entre dois vizinhos, e um infinito finito, 1000, acaba com isso em toda
  parte.
- **Uma thread que roteia.** Uma thread tira datagramas, outra tira as linhas do teclado, e as duas põem mensagens numa
  fila com trava. A principal as tira e é a única que mexe na tabela.

```mermaid
flowchart LR
    N["vizinhos"] -->|"UDP"| R["thread que recebe<br/>confere o remetente e o JSON"] --> Q[("fila")]
    K["teclado"] --> C["thread do console"] --> Q
    Q --> M["thread principal<br/>tabela e relógios"]
    M -->|"vetores, dados"| N2["vizinhos"]
    M --> P["o que ele imprime"]
```

A explicação completa, com as tabelas de `links.config` resolvidas à mão e a contagem ao infinito passo a passo, está em
[roteamento por vetor de distâncias](../notes/distance-vector-routing.pt-BR.md). Os sockets estão em
[Sockets: TCP, UDP e HTTP](../notes/sockets.pt-BR.md).

### Os arquivos

| Arquivo | O que tem |
|---|---|
| `src/services/distributed_bellman_ford.c` | a tabela e o cálculo, sem sockets nem relógios |
| `src/services/routing_process.c` | as três threads, os relógios, os comandos e a passagem das mensagens adiante |
| `src/services/message.c`, `queue.c`, `socket.c` | o JSON, a fila compartilhada pelas threads e os datagramas |
| `src/services/config_file.c`, `link.c`, `router.c` | os arquivos de configuração |
| `src/services/report.c` | o que um roteador imprime, para pessoas ou, com `--json`, para um programa |
| `scripts/network.py` | sobe uma rede, dá comandos a ela e calcula à parte os caminhos mínimos, com o algoritmo de Dijkstra |
| `scripts/convergence.py`, `scripts/demo.py` | a medição e a sessão com roteiro |

## Testes

`tests/run-tests.sh`, que o `./run ... test` roda, tem duas partes. A primeira compara o que cada conferência imprime com
`tests/expected/`:

- `make`, `program`, `compile-*`, `header-*` e `format`: o programa compila sem avisos, cada arquivo `.c` e cada cabeçalho
  compila sozinho, e o código segue o `.clang-format` do repositório;
- `queue-and-messages`, `message-json`, `messages` e `socket`: a fila, também com quatro threads que põem mensagens ao
  mesmo tempo, o JSON e os datagramas, com AddressSanitizer e UBSan;
- `messages-and-json`: 2000 mensagens aleatórias escritas pelo módulo `json` do Python, lidas e escritas pelo programa e
  lidas de novo, e 20 erradas que têm de ser recusadas;
- `config-files`: os arquivos do programa, e outros errados, com a linha e o motivo;
- `routing-tables`: 500 redes aleatórias na memória, cujos vetores chegam em ordem aleatória. As tabelas têm de ser os
  caminhos mais baratos do algoritmo de Floyd-Warshall no início, depois que o custo de um enlace muda e depois que um
  roteador para.

A segunda, `tests/test_network.py`, roda redes de roteadores como processos, uma vez com o programa compilado com
AddressSanitizer e UBSan e outra com o comum. Em cada topologia e em outras aleatórias, as tabelas têm de virar os caminhos
mínimos, também depois que um roteador é morto e depois que ele volta, depois que enlaces são cortados e depois que custos
mudam. Mensagens entre todos os pares têm de seguir um caminho mínimo. Um vizinho que é um socket do teste vê os vetores
saírem de novo e de novo, fica em silêncio e manda datagramas quebrados. O Helgrind procura corridas de dados entre as
threads; `tests/helgrind.supp` põe de lado dois avisos sobre o que a biblioteca C do GNU faz dentro do
`pthread_cond_timedwait`.

Nenhum teste espera um tempo fixo. As tabelas contam como convergidas quando estão certas e não mudaram por alguns
períodos, já que durante uma contagem ao infinito elas podem estar certas só por um momento.

```sh
./run computer-networks/routing-protocol test
```

Uma conferência que falha imprime a diferença entre o arquivo esperado e o que foi impresso;
`sh tests/run-tests.sh --record` escreve os arquivos esperados de novo a partir do que é impresso agora.

## Limitações

- Um caminho que custa 1000 ou mais é tomado por caminho nenhum, uma rede tem no máximo 32 roteadores, e uma mensagem tem
  de caber em 512 bytes com o seu cabeçalho.
- A contagem ao infinito ainda acontece onde os enlaces formam ciclos: ela acaba, mas leva centenas de vetores. Não há um
  relógio de espera (*hold-down*).
- Enquanto as tabelas mudam, uma mensagem de dados pode se perder, dar voltas até o tempo de vida acabar ou ser descartada.
  Ninguém a manda de novo.
- Um enlace custa o mesmo nas duas direções, e cada ponta tem a sua cópia do custo: mudá-lo em um roteador só faz os dois
  discordarem.
- Um vizinho é conhecido pelo endereço. Nada é assinado nem cifrado, então quem consegue mandar daquele endereço pode
  anunciar qualquer rota.
- Um vetor que chega atrasado, depois de um mais novo, é tomado pelo mais novo até o próximo chegar. No localhost, os
  datagramas ficam em ordem.
- Só IPv4, e os roteadores leem a sua configuração uma vez, quando começam.

## Além do enunciado

- **Uma tela ao vivo** com todas as tabelas, que mudam enquanto você digita `stop 4` ou `cut 1 2`:
  `./run computer-networks/routing-protocol run --live`.
- **A contagem ao infinito de propósito**: `run --no-poisoned-reverse`, e o passo 7 da demonstração, que mostra os custos
  por que um roteador passa.
- **Uma medição por topologia**, `python3 scripts/convergence.py`, com um vetor a cada 100 ms e um limite de 500 ms. Uma
  execução no contêiner, num notebook com outros contêineres ocupados; "tabelas" conta as que os roteadores imprimem até
  concordarem:

  | Topologia | Roteadores, enlaces | Reverso envenenado | Início: ms, tabelas | Enlaces do 1 cortados: ms, tabelas | O roteador 1 para: ms, tabelas |
  |---|---|---|---|---|---|
  | `links` | 6, 7 | sim | 15, 32 | 14, 240 | 420, 425 |
  | | | não | 125, 33 | 42, 1493 | 540, 1535 |
  | `bakery-line` | 8, 7 | sim | 22, 41 | 1, 8 | 501, 7 |
  | | | não | 13, 41 | 97, 4563 | 602, 4516 |
  | `family-group` | 5, 10 | sim | 10, 39 | 33, 626 | 534, 532 |
  | | | não | 9, 39 | 111, 1982 | 607, 1980 |
  | `june-ring` | 8, 8 | sim | 13, 49 | 1, 17 | 501, 21 |
  | | | não | 21, 50 | 25, 1093 | 521, 1115 |
  | `street-market` | 9, 12 | sim | 21, 75 | 98, 1379 | 530, 1838 |
  | | | não | 18, 74 | 85, 4141 | 603, 4161 |
  | `two-families` | 6, 7 | sim | 9, 30 | 22, 545 | 527, 545 |
  | | | não | 8, 30 | 44, 1364 | 536, 1409 |

  O tempo depois que um roteador para é quase todo do limite. O reverso envenenado ajuda mais na linha e no anel, e menos
  onde há ciclos curtos. As contagens dependem da ordem em que os vetores chegam, e mudam de uma execução para outra.
- **Enlaces e custos que mudam enquanto ela roda**, com `cut`, `restore` e `cost`, e a topologia como diagrama, com
  `mermaid`.
- **Mais cinco topologias**, em [`topologies/`](topologies), da fila de uma padaria a uma feira de rua.

## Referências

- KUROSE, J. F.; ROSS, K. W. Redes de computadores e a Internet: uma abordagem top-down. 5. ed. Pearson, 2010.
- TANENBAUM, A. S. Redes de computadores. 5. ed. Pearson Prentice Hall, 2011.
- PETERSON, L. L.; DAVIE, B. S. Computer networks: a systems approach. 5th ed. Morgan Kaufmann, 2011.
- COMER, D. E. Redes de computadores e Internet. 4. ed. Bookman, 2007.
- FOROUZAN, B. A. Comunicação de dados e redes de computadores. 4. ed. McGraw-Hill, 2008.
- HEDRICK, C. Routing Information Protocol. RFC 1058, 1988.
- POSTEL, J. User Datagram Protocol. RFC 768, 1980.
- The Open Group Base Specifications Issue 8 (IEEE Std 1003.1-2024), para `socket`, `bind`, `htons`, `sendto` e
  `recvfrom`.

Onde e quando cada entrada foi conferida está nas
[referências de redes de computadores](../../docs/references/computer-networks.md).
