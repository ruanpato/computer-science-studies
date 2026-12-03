[English](README.md) · **Português**

# Sistemas distribuídos

Programas que rodam separados, só conversam por mensagens e têm de seguir quando uma mensagem ou um programa se perde. Cada
pasta abaixo é um trabalho próprio, com o seu README, o seu `work.toml` e os seus testes.

| Trabalho | O que mostra | Roda em |
|---|---|---|
| [pubsub-broker](pubsub-broker/README.pt-BR.md) | o `pubsub`: um broker MQTT 3.1.1 sobre TCP com curingas nos tópicos, QoS 0 e 1, confirmação e retransmissão, sessões guardadas, mensagens retidas e testamentos; sensores simulados; um nó de borda que resume as leituras em janelas de tempo e retira duplicatas; um comando que sobe tudo isso como processos; um painel, um rastro de cada pacote e um benchmark. Os testes perdem confirmações de propósito, movem um relógio simulado e comparam o broker com o Mosquitto | `go`, com o serviço `mqtt` |
| [chord](chord/README.pt-BR.md) | o `chord` e o pacote Go `chord`: uma simulação de uma tabela hash distribuída num anel, com hashing consistente, tabelas de dedos e a contagem dos saltos; nós que entram, se despedem e falham; estabilização, listas de sucessores e cópias das chaves; um desenho do anel, buscas explicadas passo a passo, uma linguagem de eventos, simulações a partir de uma semente, e gráficos da carga e dos saltos. Toda busca é comparada com uma procura no anel inteiro, e depois de cada simulação se confere tudo o que cada nó sabe | `go` |
| [logical-clocks](logical-clocks/README.pt-BR.md) | o `clocks` e o pacote Go `simnet`: uma rede de processos com tempo simulado e atrasos a partir de uma semente, em que processos caem e recomeçam, mensagens se perdem e a rede se parte. Relógios de Lamport e vetoriais para cada evento, uma linha do tempo, a ordem total, a relação de cada par e um diagrama de espaço e tempo; a eleição do valentão e uma num anel, com quedas aleatórias, a contagem das mensagens, e o que acontece quando o limite do atraso está errado. Os relógios são comparados com os caminhos causais das mensagens | `go` |

Da raiz do repositório:

```sh
./run distributed-systems/pubsub-broker test                  # todos os testes, com o detector de corrida
./run distributed-systems/pubsub-broker demo                  # dez cenas, sem entrada
./run distributed-systems/pubsub-broker run up --dashboard    # um broker, dez sensores, um nó de borda e o painel
./run distributed-systems/chord test                          # todos os testes da tabela hash distribuída
./run distributed-systems/chord demo                          # nove cenas, sem entrada
./run distributed-systems/chord run simulate                  # 200 rodadas em que nós entram, saem e falham
./run distributed-systems/logical-clocks test                 # todos os testes dos relógios e das eleições
./run distributed-systems/logical-clocks demo                 # doze cenas, sem entrada
./run distributed-systems/logical-clocks run timeline         # processos que escrevem uns aos outros, com os relógios
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. O README de cada trabalho dá os comandos nativos.

Os trabalhos desta área são escritos em Go: goroutines e canais ficam perto dos processos e das mensagens da teoria, e a
biblioteca padrão tem a rede e um relógio simulado para testes.

## Conceitos

| Texto | O que explica |
|---|---|
| [Publicação/assinatura e entrega de mensagens](notes/publish-subscribe.pt-BR.md) | um broker no meio e o que ele desacopla, tópicos e curingas e a árvore que os casa, uma mensagem no fio, no máximo uma vez, pelo menos uma vez e exatamente uma vez, as duplicatas e as duas pontas, a ordem, sessões, mensagens retidas e testamentos, o silêncio e a falha, assinantes lentos, e janelas sobre a hora da medição, com um exemplo resolvido de cada um no broker |
| [Hashing consistente e Chord](notes/consistent-hashing-and-chord.pt-BR.md) | por que o resto de um hash move quase todas as chaves, o anel e o sucessor, quão desigual é a carga e o que os nós virtuais fazem com isso, as tabelas de dedos e o logaritmo, a entrada e a estabilização, despedidas, falhas, listas de sucessores e cópias, e o que o Chord não promete, com um exemplo resolvido de cada um no anel que o programa desenha |
| [Relógios lógicos e a eleição de um líder](notes/logical-clocks-and-election.pt-BR.md) | o que "antes" quer dizer sem um relógio comum, caminhos causais e eventos concorrentes, os relógios de Lamport e a ordem total, os relógios vetoriais e por que precisam de uma entrada para cada processo, o que uma eleição precisa supor sobre o tempo, a eleição do valentão, uma num anel e quantas mensagens elas levam, limites errados e redes que se partem, com um exemplo resolvido de cada um tirado da simulação |

Um assunto ainda não tem trabalho: a replicação e a consistência
([#152](https://github.com/ruanpato/computer-science-studies/issues/152)). Os textos dizem onde ele começa.

Os livros, artigos e padrões estão nas [referências de sistemas distribuídos](../docs/references/distributed-systems.md).
