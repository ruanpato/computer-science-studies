[English](README.md) · **Português**

# Redes de computadores

As camadas de transporte e de aplicação em C, direto sobre sockets: servidores e clientes de eco por TCP e UDP
e um cliente HTTP. E roteamento sobre sockets UDP: as primeiras etapas de um protocolo de roteamento por vetor
de distâncias, com a mensagem que os roteadores trocam, a fila que guarda as mensagens e a abertura de um socket
UDP. Cada pasta abaixo é um trabalho, com o seu README, o seu Makefile e os seus testes.

| Trabalho | O que mostra | Roda em |
|---|---|---|
| [sockets](sockets/README.pt-BR.md) | servidores e clientes de eco por TCP e UDP, com cada chamada impressa para comparar os dois protocolos; um servidor TCP em três desenhos (`poll`, processos, threads); um cliente que manda de novo o que o UDP perde; um cliente HTTP/1.1 com corpos por `Content-Length` e em pedaços, comparado com o do Python; e uma medição | `c-cpp` |
| [routing-protocol](routing-protocol/README.pt-BR.md) | a mensagem em JSON, uma fila de mensagens em que a primeira a entrar é a primeira a sair e um socket UDP, conferidos com o AddressSanitizer e o Memcheck; ler a topologia, a troca de vetores de distâncias e o Bellman-Ford vêm com a [#89](https://github.com/ruanpato/computer-science-studies/issues/89) | `c-cpp` |

Da raiz do repositório:

```sh
./run computer-networks/sockets test              # compila e roda os testes dos servidores de eco e do cliente HTTP
./run computer-networks/sockets demo              # passa uma sessão com roteiro, sem entrada
./run computer-networks/routing-protocol test     # compila com o Makefile e roda as conferências do trabalho
./run computer-networks/routing-protocol run      # compila e roda o programa, que ainda não imprime nada
./run --all test                                  # testa todos os trabalhos do repositório
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. O README de cada trabalho dá os
comandos nativos.

## Conceitos

| Texto | O que explica |
|---|---|
| [Sockets: TCP, UDP e HTTP](notes/sockets.pt-BR.md) | o fluxo de bytes do TCP e os datagramas do UDP, leituras e escritas parciais, o impasse de um eco, atender vários clientes com processos, threads ou `poll`, limites de tempo e repetição, o algoritmo de Nagle contra a confirmação atrasada, e onde termina o corpo de uma mensagem HTTP |
| [Roteamento por vetor de distâncias](notes/distance-vector-routing.pt-BR.md) | a rede como grafo, a equação de Bellman-Ford e a sua versão distribuída, resolvida na topologia de `links.config`, a contagem ao infinito e os seus remédios, os sockets UDP, e a mensagem e a fila do programa |

Os livros, RFCs e manuais estão nas [referências de redes de computadores](../docs/references/computer-networks.md).
