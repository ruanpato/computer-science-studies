[English](README.md) · **Português**

# Redes de computadores

As camadas de transporte e de aplicação em C, direto sobre sockets: servidores e clientes de eco por TCP e UDP
e um cliente HTTP. E a camada de rede sobre o UDP: um protocolo de roteamento por vetor de distâncias cujos
roteadores são processos no localhost, que acham as rotas mais baratas, percebem um roteador que para e passam
mensagens adiante. Cada pasta abaixo é um trabalho, com o seu README, o seu Makefile e os seus testes.

| Trabalho | O que mostra | Roda em |
|---|---|---|
| [sockets](sockets/README.pt-BR.md) | servidores e clientes de eco por TCP e UDP, com cada chamada impressa para comparar os dois protocolos; um servidor TCP em três desenhos (`poll`, processos, threads); um cliente que manda de novo o que o UDP perde; um cliente HTTP/1.1 com corpos por `Content-Length` e em pedaços, comparado com o do Python; e uma medição | `c-cpp` |
| [routing-protocol](routing-protocol/README.pt-BR.md) | vetores de distâncias em datagramas JSON, mandados de tempos em tempos e quando uma tabela muda; a atualização de Bellman-Ford; enlaces que caem percebidos pelo silêncio; o reverso envenenado e um infinito finito contra a contagem ao infinito; mensagens de dados passadas adiante salto por salto; um script que sobe uma rede a partir de um arquivo de topologia, com uma tela ao vivo das tabelas; e a convergência medida por topologia e comparada com Dijkstra e Floyd-Warshall | `c-cpp` |

Da raiz do repositório:

```sh
./run computer-networks/sockets test              # compila e roda os testes dos servidores de eco e do cliente HTTP
./run computer-networks/sockets demo              # passa uma sessão com roteiro, sem entrada
./run computer-networks/routing-protocol test     # compila com o Makefile e testa com redes de roteadores
./run computer-networks/routing-protocol demo     # passa uma sessão com roteiro, sem entrada
./run computer-networks/routing-protocol run      # sobe seis roteadores e aceita comandos para eles
./run --all test                                  # testa todos os trabalhos do repositório
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. O README de cada trabalho dá os
comandos nativos.

## Conceitos

| Texto | O que explica |
|---|---|
| [Sockets: TCP, UDP e HTTP](notes/sockets.pt-BR.md) | o fluxo de bytes do TCP e os datagramas do UDP, leituras e escritas parciais, o impasse de um eco, atender vários clientes com processos, threads ou `poll`, limites de tempo e repetição, o algoritmo de Nagle contra a confirmação atrasada, e onde termina o corpo de uma mensagem HTTP |
| [Roteamento por vetor de distâncias](notes/distance-vector-routing.pt-BR.md) | a rede como grafo, a equação de Bellman-Ford e a sua versão distribuída, resolvida na topologia de `links.config`, os relógios de um roteador que roda, o tempo de vida, a contagem ao infinito, os seus remédios e o que eles não resolvem, os sockets UDP, e a mensagem e a fila do programa |

Os livros, RFCs e manuais estão nas [referências de redes de computadores](../docs/references/computer-networks.md).
