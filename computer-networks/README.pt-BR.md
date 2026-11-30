[English](README.md) · **Português**

# Redes de computadores

Roteamento em C sobre sockets UDP: as primeiras etapas de um protocolo de roteamento por vetor de
distâncias, com a mensagem que os roteadores trocam, a fila que guarda as mensagens e a abertura de um
socket UDP. Cada pasta abaixo é um trabalho, com o seu README, o seu Makefile e os seus testes.

| Trabalho | O que mostra | Roda em |
|---|---|---|
| [routing-protocol](routing-protocol/README.pt-BR.md) | a mensagem em JSON, uma fila de mensagens em que a primeira a entrar é a primeira a sair e um socket UDP, conferidos com o AddressSanitizer e o Memcheck; ler a topologia, a troca de vetores de distâncias e o Bellman-Ford vêm com a [#89](https://github.com/ruanpato/computer-science-studies/issues/89) | `c-cpp` |

Da raiz do repositório:

```sh
./run computer-networks/routing-protocol test     # compila com o Makefile e roda as conferências do trabalho
./run computer-networks/routing-protocol run      # compila e roda o programa, que ainda não imprime nada
./run --all test                                  # testa todos os trabalhos do repositório
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. O README de cada trabalho dá os
comandos nativos.

## Conceitos

| Texto | O que explica |
|---|---|
| [Roteamento por vetor de distâncias](notes/distance-vector-routing.pt-BR.md) | a rede como grafo, a equação de Bellman-Ford e a sua versão distribuída, resolvida na topologia de `links.config`, a contagem ao infinito e os seus remédios, os sockets UDP, e a mensagem e a fila do programa |

Os livros, RFCs e manuais estão nas [referências de redes de computadores](../docs/references/computer-networks.md).
