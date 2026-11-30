[English](README.md) · **Português**

# Protocolo de roteamento

As primeiras etapas de um protocolo de roteamento por vetor de distâncias em C, para roteadores que vão
rodar como processos numa mesma máquina e conversar por UDP. O que funciona hoje é a mensagem que os
roteadores vão trocar, a fila que guarda as mensagens e a abertura de um socket UDP; o `main` ainda não
faz nada, e ler a topologia, mandar e receber e o cálculo de Bellman-Ford estão só declarados.

| | |
|---|---|
| Área | [Redes de computadores](../README.pt-BR.md) |
| Linguagem e ferramentas | C (GNU C11), GCC, Make, Valgrind (Memcheck), AddressSanitizer, clang-format |
| Roda em | `c-cpp` |

## O que pede

Um conjunto de roteadores, cada um um processo com a sua própria porta UDP, tem de achar a rota mais barata
até cada outro roteador sem que nenhum deles veja a rede inteira. Cada roteador lê quais roteadores existem
e em que endereço, e quais enlaces os ligam e com que custo; depois troca vetores de distâncias com os
vizinhos até as rotas se acertarem, e encaminha as mensagens de dados ao próximo salto do seu destino. As
partes, como os cabeçalhos do programa as declaram:

- um arquivo de configuração dos roteadores (`src/config/routers.config`) e um dos enlaces com os seus
  custos (`src/config/links.config`);
- um socket UDP por roteador;
- mensagens de controle, que levam vetores de distâncias, e mensagens de dados, que levam texto, numa fila;
- o cálculo distribuído de Bellman-Ford da tabela de roteamento de cada roteador.

## Como rodar

### Em container

Da raiz do repositório (o [guia de execução](../../docs/running.md) explica a preparação da primeira vez):

```sh
./run computer-networks/routing-protocol test     # compila com o Makefile e roda as 21 conferências
./run computer-networks/routing-protocol run      # compila e roda o programa, que ainda não imprime nada
./run computer-networks/routing-protocol shell    # abre um shell na imagem c-cpp
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos.

### Nativo

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | `gcc` e `make` do gerenciador de pacotes; `valgrind`, `clang-format` e `python3` para os testes | `make && ./sockets-and-routing`, e `sh tests/run-tests.sh` |
| macOS | Docker ou Podman | os comandos do contêiner: `message.c` e `queue.c` incluem `<stdio_ext.h>`, um cabeçalho da biblioteca C do GNU |
| Windows | WSL, com os requisitos do Linux | os comandos do Linux |

`make clean` apaga os objetos e o programa. Os comandos foram conferidos no Linux, dentro do contêiner, e
não no macOS nem no Windows.

### Exemplo

```text
$ ./run computer-networks/routing-protocol run
$ ./run computer-networks/routing-protocol test
...
ok      queue-and-messages: messages pushed to a queue and popped, printed after each step
ok      message-json: the first message that to_string_message prints is valid JSON
ok      queue-and-messages-asan: the same run reads and writes only memory it allocated, under AddressSanitizer
ok      destroy-queue-memcheck: destroy_queue frees the nodes and allocates nothing that it loses, under Memcheck
ok      socket: a socket opens on the default server, and an address that is not valid ends the program

21 checks passed, 0 failed.
```

O programa termina na hora, sem imprimir nada. O que as partes fazem se vê pelos testes:
`tests/queue_and_messages.c` imprime cada mensagem em JSON e a fila depois de cada passo, e
`tests/socket_addresses.c` imprime

```text
socket open: yes, port 9000
retrieved: nothing
Can't start server at not an address:9000
```

## Conceitos

- **Vetor de distâncias.** Cada roteador guarda o custo que conhece até cada destino e manda essa lista
  aos vizinhos. Das listas que recebe ele calcula
  $D_x(y) = \min_{v \in N(x)} \{ c(x, v) + D_v(y) \}$, a equação de Bellman-Ford, e o vizinho que dá o
  mínimo é o próximo salto. Em `links.config` os vetores se acertam depois de três rodadas.
- **Sockets UDP.** Um roteador vai ter um socket UDP, aberto com `socket(AF_INET, SOCK_DGRAM,
  IPPROTO_UDP)` na sua própria porta, e mandar cada mensagem como um datagrama de no máximo 512 bytes.
- **A mensagem e a fila.** Uma mensagem tem um cabeçalho (destino, origem, tipo) e uma carga, e é escrita
  em JSON. As mensagens esperam numa fila duplamente encadeada que põe numa ponta e tira da outra em
  $O(1)$, então a mais antiga sai primeiro.

A explicação completa, com o exemplo resolvido em `links.config` e a contagem ao infinito, está em
[roteamento por vetor de distâncias](../notes/distance-vector-routing.pt-BR.md).

## Testes

O `tests/run-tests.sh`, que o `./run ... test` roda, compara o que cada conferência imprime com
`tests/expected/`:

- `make` e `program`: o Makefile compila o programa sem nenhum aviso, e o programa termina na hora sem
  imprimir nada;
- `compile-*`: cada arquivo `.c` compila sozinho com `gcc -std=gnu11 -Wall -Wextra -Wpedantic`;
- `header-*`: cada cabeçalho compila quando é o único include;
- `format`: os arquivos C seguem o `.clang-format` do repositório;
- `main`: o `src/main.c` compilado sozinho começa e termina sem imprimir nada;
- `queue-and-messages` e `message-json`: mensagens postas na fila e tiradas, impressas depois de cada
  passo, e a primeira é JSON válido;
- `queue-and-messages-asan` e `destroy-queue-memcheck`: a mesma execução, com o AddressSanitizer, lê e
  escreve só memória que alocou, e, com o Memcheck, o `destroy_queue` não perde nenhum bloco que alocou;
- `socket`: um socket abre em `127.0.0.1`, e um endereço que não é válido encerra o programa com uma
  mensagem.

```sh
./run computer-networks/routing-protocol test
```

Uma conferência que falha imprime a diferença entre o arquivo esperado e o que foi impresso;
`sh tests/run-tests.sh --record` escreve de novo os arquivos esperados a partir do que é impresso agora.

## Limitações

As etapas que faltam são o trabalho da
[#89](https://github.com/ruanpato/computer-science-studies/issues/89):

- O `main` tem dois comentários e mais nada, então o programa não roteia nada.
- Ler a configuração: `load_link_config` e `load_router_config` estão só declaradas, assim como
  `find_if_router_is_linked`, `get_router` e as funções que imprimem as listas.
- Mandar e receber: `send_message_socket` está só declarada, `retrieve_message_socket` devolve `NULL`, e
  nenhum socket é ligado à sua porta.
- Bellman-Ford: `src/headers/distributed_bellman_ford.h` está vazio, e a carga de uma mensagem ainda não
  tem vetor de distâncias (o `tp_distance_vector` está comentado).
- `copy_message`, `get_message_type` e `show_routing_of_control_message` estão só declaradas.
- As quedas de enlace, a contagem ao infinito, o encaminhamento das mensagens de dados e um script que
  sobe vários roteadores não existem.

Problemas conhecidos no código que existe:

- `src/config/routers.config` tem as mesmas linhas que `links.config`, e não o id, a porta e o endereço de
  cada roteador que o `router.h` descreve.
- Os caminhos padrão, `../config/links.config` e `../config/routers.config`, levam a `src/config/` só a
  partir de uma pasta dentro de `src/`.
- `TYPE_MESSAGE_CONTROL` e `TYPE_MESSAGE_DATA` terminam com `;`, então não podem ser usadas dentro de uma
  expressão.
- O `new_queue` imprime `new_queue == NULL` e segue em frente quando o `malloc` falha, e o `push_queue` e o
  `new_message` nem conferem o `malloc`.
- O `router.h` declara `int ip_address[INET6_ADDRSTRLEN]`, um vetor de `int` do tamanho de um endereço
  escrito como texto.
- O `pop_queue` e o `destroy_queue` liberam os nós e não as strings das suas mensagens, e nada libera a
  string que o `to_string_message` devolve.
- O `to_string_message` não escapa `"` nem `\` nos campos, então uma carga assim dá um JSON que não é
  válido.
- A fila não tem trava, então ainda não pode ser dividida entre uma thread que recebe e outra que manda.
- `link.h`, `router.h`, `socket.h` e `custom_string.h` não têm proteção contra inclusão dupla, e as cores do
  `print_test` não podem ser desligadas.

## Referências

- KUROSE, J. F.; ROSS, K. W. Redes de computadores e a Internet: uma abordagem top-down. 5. ed. Pearson, 2010.
- TANENBAUM, A. S. Redes de computadores. 5. ed. Pearson Prentice Hall, 2011.
- PETERSON, L. L.; DAVIE, B. S. Computer networks: a systems approach. 5th ed. Morgan Kaufmann, 2011.
- COMER, D. E. Redes de computadores e Internet. 4. ed. Bookman, 2007.
- FOROUZAN, B. A. Comunicação de dados e redes de computadores. 4. ed. McGraw-Hill, 2008.
- POSTEL, J. User Datagram Protocol. RFC 768, 1980.
- The Open Group Base Specifications Issue 8 (IEEE Std 1003.1-2024), para `socket`, `htons`, `sendto` e
  `recvfrom`.

Onde e quando cada entrada foi conferida está nas
[referências de redes de computadores](../../docs/references/computer-networks.md).
