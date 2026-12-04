[English](README.md) · **Português**

# Sistemas distribuídos

Programas que rodam separados, só conversam por mensagens e têm de seguir quando uma mensagem ou um programa se perde. E
programas que dividem um mesmo cálculo, como threads ou como processos, para tê-lo mais cedo. Cada pasta abaixo é um trabalho
próprio, com o seu README, o seu `work.toml` e os seus testes.

| Trabalho | O que mostra | Roda em |
|---|---|---|
| [pubsub-broker](pubsub-broker/README.pt-BR.md) | o `pubsub`: um broker MQTT 3.1.1 sobre TCP com curingas nos tópicos, QoS 0 e 1, confirmação e retransmissão, sessões guardadas, mensagens retidas e testamentos; sensores simulados; um nó de borda que resume as leituras em janelas de tempo e retira duplicatas; um comando que sobe tudo isso como processos; um painel, um rastro de cada pacote e um benchmark. Os testes perdem confirmações de propósito, movem um relógio simulado e comparam o broker com o Mosquitto | `go`, com o serviço `mqtt` |
| [chord](chord/README.pt-BR.md) | o `chord` e o pacote Go `chord`: uma simulação de uma tabela hash distribuída num anel, com hashing consistente, tabelas de dedos e a contagem dos saltos; nós que entram, se despedem e falham; estabilização, listas de sucessores e cópias das chaves; um desenho do anel, buscas explicadas passo a passo, uma linguagem de eventos, simulações a partir de uma semente, e gráficos da carga e dos saltos. Toda busca é comparada com uma procura no anel inteiro, e depois de cada simulação se confere tudo o que cada nó sabe | `go` |
| [logical-clocks](logical-clocks/README.pt-BR.md) | o `clocks` e o pacote Go `simnet`: uma rede de processos com tempo simulado e atrasos a partir de uma semente, em que processos caem e recomeçam, mensagens se perdem e a rede se parte. Relógios de Lamport e vetoriais para cada evento, uma linha do tempo, a ordem total, a relação de cada par e um diagrama de espaço e tempo; a eleição do valentão e uma num anel, com quedas aleatórias, a contagem das mensagens, e o que acontece quando o limite do atraso está errado. Os relógios são comparados com os caminhos causais das mensagens | `go` |
| [replicated-store](replicated-store/README.pt-BR.md) | o `replicas`: um armazenamento chave-valor replicado na rede simulada dos relógios lógicos, com um primário e reservas, síncrono ou não, cujo primário é escolhido pela eleição do valentão, ou com quóruns com quaisquer N, R e W, versões, reparo na leitura e leituras que escrevem de volta. Clientes leem e escrevem enquanto réplicas caem, mensagens se perdem e a rede se divide. Um verificador que só sabe o que os clientes fizeram e viram procura valores velhos, escritas perdidas e históricos que não são linearizáveis, e mostra as poucas operações culpadas; tabelas de cada R e W, e de disponibilidade contra consistência | `go` |
| [parallel-speedup](parallel-speedup/README.pt-BR.md) | o `speedup`: multiplicação de matrizes e soma de prefixos, sequenciais, com OpenMP e com MPI, com os mesmos bits para todo número de threads e de processos. Os laços em três ordens, entre elas uma com blocos para a cache; uma soma de prefixos em dois passos, cujo limite vem das adições que ela faz, e um passo entre os processos comparado com o `MPI_Scan`. Tempos, ganho, eficiência e a parte serial da lei de Amdahl, com escalabilidade forte e fraca, em tabelas e gráficos. O Helgrind procura corridas de dados sobre uma pequena biblioteca de OpenMP feita de threads POSIX | `c-cpp` |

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
./run distributed-systems/replicated-store test               # todos os testes do armazenamento replicado
./run distributed-systems/replicated-store demo               # onze cenas, sem entrada
./run distributed-systems/replicated-store run sweep          # que R e W dão valores velhos
./run distributed-systems/parallel-speedup test               # todos os testes dos programas com OpenMP e MPI
./run distributed-systems/parallel-speedup demo               # nove cenas, sem entrada
./run distributed-systems/parallel-speedup run study          # tempos, ganhos e gráficos desta máquina
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. O README de cada trabalho dá os comandos nativos.

A maioria dos trabalhos desta área é escrita em Go: goroutines e canais ficam perto dos processos e das mensagens da teoria, e
a biblioteca padrão tem a rede e um relógio simulado para testes. O `parallel-speedup` é em C, a linguagem em que o OpenMP e o
MPI estão em casa.

## Conceitos

| Texto | O que explica |
|---|---|
| [Publicação/assinatura e entrega de mensagens](notes/publish-subscribe.pt-BR.md) | um broker no meio e o que ele desacopla, tópicos e curingas e a árvore que os casa, uma mensagem no fio, no máximo uma vez, pelo menos uma vez e exatamente uma vez, as duplicatas e as duas pontas, a ordem, sessões, mensagens retidas e testamentos, o silêncio e a falha, assinantes lentos, e janelas sobre a hora da medição, com um exemplo resolvido de cada um no broker |
| [Hashing consistente e Chord](notes/consistent-hashing-and-chord.pt-BR.md) | por que o resto de um hash move quase todas as chaves, o anel e o sucessor, quão desigual é a carga e o que os nós virtuais fazem com isso, as tabelas de dedos e o logaritmo, a entrada e a estabilização, despedidas, falhas, listas de sucessores e cópias, e o que o Chord não promete, com um exemplo resolvido de cada um no anel que o programa desenha |
| [Relógios lógicos e a eleição de um líder](notes/logical-clocks-and-election.pt-BR.md) | o que "antes" quer dizer sem um relógio comum, caminhos causais e eventos concorrentes, os relógios de Lamport e a ordem total, os relógios vetoriais e por que precisam de uma entrada para cada processo, o que uma eleição precisa supor sobre o tempo, a eleição do valentão, uma num anel e quantas mensagens elas levam, limites errados e redes que se partem, com um exemplo resolvido de cada um tirado da simulação |
| [Replicação e consistência](notes/replication-and-consistency.pt-BR.md) | o que quem lê pode esperar, leituras velhas, escritas perdidas e escritas sem resposta, a linearizabilidade e como verificar um histórico, um primário que espera pelas reservas e um que não espera, quóruns com R + W > N e do que mais eles precisam, por que não são linearizáveis e como ajuda uma leitura que escreve de volta, e o que custa uma rede dividida, com um exemplo resolvido de cada um tirado da simulação |
| [Programas paralelos e o ganho deles](notes/parallel-programs-and-speedup.pt-BR.md) | threads que dividem uma memória e processos que mandam mensagens, como o trabalho é repartido, ganho e eficiência, a lei de Amdahl e a parte serial que as medidas indicam, problemas que crescem com os trabalhadores, as mensagens de uma multiplicação de matrizes e a ordem dos laços dela, a soma de prefixos em dois passos, por que ela ganha no máximo a metade, dobrar a distância entre processos, inteiros contra doubles, e como achar uma corrida de dados, com exemplos resolvidos |

Os livros, artigos e padrões estão nas [referências de sistemas distribuídos](../docs/references/distributed-systems.md).
