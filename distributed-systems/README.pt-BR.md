[English](README.md) · **Português**

# Sistemas distribuídos

Programas que rodam separados, só conversam por mensagens e têm de seguir quando uma mensagem ou um programa se perde. Cada
pasta abaixo é um trabalho próprio, com o seu README, o seu `work.toml` e os seus testes.

| Trabalho | O que mostra | Roda em |
|---|---|---|
| [pubsub-broker](pubsub-broker/README.pt-BR.md) | o `pubsub`: um broker MQTT 3.1.1 sobre TCP com curingas nos tópicos, QoS 0 e 1, confirmação e retransmissão, sessões guardadas, mensagens retidas e testamentos; sensores simulados; um nó de borda que resume as leituras em janelas de tempo e retira duplicatas; um comando que sobe tudo isso como processos; um painel, um rastro de cada pacote e um benchmark. Os testes perdem confirmações de propósito, movem um relógio simulado e comparam o broker com o Mosquitto | `go`, com o serviço `mqtt` |

Da raiz do repositório:

```sh
./run distributed-systems/pubsub-broker test                  # todos os testes, com o detector de corrida
./run distributed-systems/pubsub-broker demo                  # dez cenas, sem entrada
./run distributed-systems/pubsub-broker run up --dashboard    # um broker, dez sensores, um nó de borda e o painel
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. O README de cada trabalho dá os comandos nativos.

Os trabalhos desta área são escritos em Go: goroutines e canais ficam perto dos processos e das mensagens da teoria, e a
biblioteca padrão tem a rede e um relógio simulado para testes.

## Conceitos

| Texto | O que explica |
|---|---|
| [Publicação/assinatura e entrega de mensagens](notes/publish-subscribe.pt-BR.md) | um broker no meio e o que ele desacopla, tópicos e curingas e a árvore que os casa, uma mensagem no fio, no máximo uma vez, pelo menos uma vez e exatamente uma vez, as duplicatas e as duas pontas, a ordem, sessões, mensagens retidas e testamentos, o silêncio e a falha, assinantes lentos, e janelas sobre a hora da medição, com um exemplo resolvido de cada um no broker |

Dois assuntos ainda não têm trabalho: o tempo, a ordem e a eleição de um líder
([#151](https://github.com/ruanpato/computer-science-studies/issues/151)), e a replicação e a consistência
([#152](https://github.com/ruanpato/computer-science-studies/issues/152)). O texto diz onde cada um começa.

Os livros, artigos e padrões estão nas [referências de sistemas distribuídos](../docs/references/distributed-systems.md).
