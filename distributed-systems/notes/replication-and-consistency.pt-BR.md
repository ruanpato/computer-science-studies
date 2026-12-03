[English](replication-and-consistency.md) · **Português**

# Replicação e consistência

Um valor guardado num computador só some quando ele some. Duas cópias sobrevivem a uma queda, e trazem uma pergunta nova: o que recebe
quem lê quando as cópias são diferentes? Este texto explica duas maneiras de manter as cópias juntas, o que cada uma pode prometer, e
como descobrir pelas respostas de um armazenamento se ele cumpriu a promessa.

**Antes de ler:** por que um processo em silêncio pode estar morto ou lento, e como se escolhe um líder
([Relógios lógicos e a eleição de um líder](logical-clocks-and-election.pt-BR.md)).
**Neste repositório:** [o armazenamento chave-valor replicado](../replicated-store/README.pt-BR.md), de onde vêm todos os exemplos.

## O que quem lê pode esperar

Pense numa chave como um **registrador**: uma escrita o define, e uma leitura dá o valor dele. Com uma cópia, e uma operação depois da
outra, uma leitura dá o valor da última escrita. Com várias cópias e vários clientes, "a última escrita" pede algum cuidado, porque uma
operação leva tempo. Ela começa quando o cliente pede, termina quando ele tem a resposta, e ninguém vê o que há no meio.

```text
alice   x = tea     ├────┤
alice   x = soup                ├──────────┤
bob     lê x           ├──┤       ├──┤         ├──┤
                        (1)        (2)          (3)
```

A primeira leitura se sobrepõe à primeira escrita, e por isso pode dar nada ou *tea*. A segunda pode dar *tea* ou *soup*. A terceira
começa depois que o *soup* teve resposta, e por isso tem de dar *soup*. Se ela dá *tea*, o valor é **velho**:

> Uma leitura de um valor $v$ é velha quando outra escrita começou depois que a escrita de $v$ terminou, e ela mesma terminou antes de a
> leitura começar.

Uma escrita está **perdida** quando teve resposta, ninguém escreveu desde então, e nenhuma cópia a devolve.

Uma escrita *sem* resposta não é nenhum dos dois casos. O cliente esperou em vão, e a escrita pode ter chegado a todas as cópias, a uma
ou a nenhuma. Ela pode até chegar mais tarde. Quem a lê está certo, e quem não a lê também está.

### Linearizabilidade

Olhar uma leitura por vez não basta. Neste histórico nenhuma leitura é velha, porque a segunda escrita nunca teve resposta:

```text
alice   x = tea     ├────┤
alice   x = soup             ├────────────────────→
bob     lê x: soup              ├──┤
carol   lê x: tea                      ├──┤
```

Mas bob viu o *soup*, e carol, que perguntou depois dele, recebeu *tea*. Nenhuma cópia única volta atrás assim.

Um histórico é **linearizável** quando todas as suas operações podem ser postas numa ordem em que

1. cada uma que terminou antes de outra começar vem antes dela;
2. cada leitura dá o valor da última escrita antes dela, ou nada se não houver nenhuma.

É como se cada operação acontecesse num único momento entre o seu início e o seu fim. No histórico acima, o *tea* vem primeiro, bob vem
antes de carol, e o *soup* tem de estar antes de bob. Então carol teria de ler *soup*.

Uma leitura velha ou uma escrita perdida torna um histórico não linearizável: as três operações só podem estar numa ordem, e a leitura não
cabe nela. A volta não vale, como carol mostra.

### Verificar um histórico

O verificador tenta construir a ordem da esquerda para a direita. Uma operação pode ser a próxima quando nenhuma outra das que ainda
esperam terminou antes de ela começar.

```text
colocar(resto, valor):
    se toda operação com resposta tem o seu lugar: pronto
    fim = o menor fim do resto
    para cada operação do resto que começou até o fim:
        uma leitura:   só se deu valor; continua com o mesmo valor
        uma escrita:   continua com o valor dela
    se nada funciona: volta
```

Duas observações mantêm isso pequeno. Uma leitura que cabe agora pode tomar o seu lugar logo, porque ela não muda nada para as outras. E
o que vem depois depende só de *quais* operações têm lugar e do valor, não da ordem delas, e por isso a mesma situação nunca é olhada
duas vezes. Ainda pode haver um número exponencial delas, quando muitas operações se sobrepõem: a pergunta é NP-completa no caso geral.
Com poucos clientes que fazem uma coisa por vez, ela é rápida.

Um armazenamento com muitos registradores é linearizável exatamente quando cada um deles é. Por isso cada chave é verificada sozinha, o
que ajuda mais que todo o resto.

**No código:** `Check` em [history/check.go](../replicated-store/history/check.go) procura leituras velhas e escritas perdidas, e
`Linearizable` em [history/linear.go](../replicated-store/history/linear.go) procura uma ordem. `Core` tira operações enquanto o resto
continua errado, e deixa as poucas que mostram por quê. Nada disso sabe algo das réplicas.

## Um primário e as suas reservas

Uma réplica é o **primário**. Todas as escritas vão para lá, ele as põe em ordem dando versões a elas, e as passa às outras, as
**reservas**. Quando o primário cai, uma reserva toma o lugar dele. A questão é quando responder ao cliente.

**Assíncrono: na hora.** É tão rápido quanto uma cópia só. Entre a resposta e a chegada às reservas, a escrita existe num lugar só.

**Síncrono: quando todas as reservas a têm.** Toda escrita com resposta está então em todas as réplicas. Quem vira o próximo primário a
tem.

### Exemplo resolvido

Três réplicas, das quais r3 é o primário (`replicas run --store async split:alice,r3/bob,r1,r2@50 write:alice:x=soup@60
crash:r3@80 heal@90 read:bob:x@300 write:bob:x=tea@400`):

| Tique | O que acontece | r1 | r2 | r3 |
|---:|---|---|---|---|
| 50 | a rede se divide: alice e r3 de um lado | | | |
| 65 | r3 recebe o *soup* de alice, e responde a ela | | | soup v1 |
| 71 | r2 sentiu falta dos sinais de vida de r3, e lidera. Há dois primários | | | soup v1 |
| 80 | r3 cai, e o *soup* nunca saiu dele | | | (soup v1) |
| 300 a 335 | bob procura o primário, e não lê nada: velho | | | (soup v1) |
| 405 | r2 recebe o *tea* de bob, responde a ele, e o passa adiante | | tea v1 | (soup v1) |
| no fim | r3 voltou, e lidera de novo | soup v1 | soup v1 | soup v1 |

Duas escritas têm a versão 1, porque r2 não podia saber da outra. Alguma regra tem de escolher, e aqui ganha a réplica de número maior.
Então o *soup* volta dos mortos, e o *tea*, escrito 330 tiques depois dele, está perdido. A regra oposta perderia o *soup*. O erro foi
cometido no tique 65.

No armazenamento síncrono nenhuma das duas escritas tem resposta: r3 nunca ouve r1 e r2, e r2 nunca ouve r3. Nada é velho e nada se
perde, e nada pode ser escrito enquanto falta uma réplica.

### Por que o primário síncrono não dá nada velho

Seja $w$ uma escrita com resposta, com a versão $v$. Todas as N réplicas têm $v$ ou algo mais novo, e os discos delas sobrevivem a uma
queda. Então

- uma réplica que recebe uma escrita posterior dá a ela uma versão acima de $v$, e
- uma réplica que responde a uma leitura posterior tem $v$ ou algo mais novo.

Isso não menciona quem é o primário. Vale também quando a eleição dá dois deles, e quando os clientes leem de uma reserva.

Mesmo assim ele não é linearizável. Um primário mostra uma escrita a quem lê antes de todas as reservas a terem. Se ele cai nesse momento,
o próximo primário pode não a ter, e o valor some de novo. Um primário que esconde uma escrita até todos a terem só empurra o problema
para o próximo, que não sabe o que o anterior já mostrou.

Sistemas reais não esperam por uma réplica que caiu. Eles entram em acordo sobre uma lista nova de membros sem ela, e esse acordo precisa
de mais da metade dos antigos. É outro algoritmo, e ele não está aqui.

## Quóruns

Agora nenhuma réplica é especial. Um cliente escreve em todas as N e fica satisfeito quando **W** têm a escrita. Ele lê de todas as N e fica
satisfeito com **R** respostas, das quais usa a mais nova.

$$
R + W > N
$$

Quando isso vale, as W que têm uma escrita e as R que respondem a uma leitura não podem ser todas diferentes: seriam mais que N. Pelo menos
$R + W - N$ réplicas estão nos dois grupos.

| N = 3 | Réplicas em comum | Quedas a que uma leitura resiste | Quedas a que uma escrita resiste |
|---|---:|---:|---:|
| R = 1, W = 1 | 0 | 2 | 2 |
| R = 1, W = 3 | 1 | 2 | 0 |
| R = 2, W = 2 | 1 | 1 | 1 |
| R = 3, W = 1 | 1 | 0 | 0 |

A última linha pode surpreender: com R = 3, uma escrita também não resiste a uma queda, porque ela tem de ler primeiro.

### Versões

Para usar a resposta mais nova, quem lê precisa de uma versão com cada valor. Aqui ela é um par de um número e quem escreveu, comparados
nessa ordem. Para escrever, um cliente pergunta a R réplicas pelas versões delas, pega o maior número, e soma um. O número de quem escreve
decide entre dois que fazem isso ao mesmo tempo.

Um cliente nunca pode usar uma versão duas vezes. Suponha que uma escrita de alice com a versão 5 chega a uma réplica e não tem resposta. A
próxima escrita dela pergunta a duas outras, encontra um 4, e seria a versão 5 também: dois valores com a mesma versão, e cada réplica fica
com o que recebeu primeiro. Por isso um cliente lembra o seu último número, no disco.

### Por que R + W > N não dá nada velho

Seja $w$ uma escrita com resposta, com a versão $v$, e seja $w'$ outra que começa depois dela.

1. $w'$ pergunta a R réplicas. Uma delas está entre as W que têm $v$ ou algo mais novo, e por isso a versão de $w'$ fica acima de $v$.
2. Uma leitura começa depois do fim de $w'$. Uma das R respostas dela é a versão de $w'$ ou algo mais novo. Então ela não dá $w$.

Uma escrita perdida seria uma leitura velha de todas as réplicas. O argumento é o mesmo.

Os passos usam mais que a desigualdade, e cada uma destas coisas os quebra:

- **Versões que não vêm de R réplicas.** Se a versão é a hora no relógio do cliente, o passo 1 falha. Com `--clocks --skew 80`, bob escreve
  *soup* 50 tiques depois do *tea* de alice, e o relógio dele está 80 tiques atrasado. As três réplicas viram a escrita dele, responderam a
  ela, e ficaram com o *tea*. Sistemas que deixam "o último a escrever ganhar" pelo relógio perdem escritas assim.
- **Réplicas que esquecem.** Se a réplica em comum volta com o disco vazio (`--forgetful`), ela já não faz parte das W.
- **Outras réplicas.** Se a escrita vai para uma substituta enquanto uma das N está caída, as W não estão entre as N a que quem lê pergunta.
  Alguns armazenamentos fazem isso para responder mais vezes. Este não faz.

### Por que ele não é linearizável

O passo 2 só fala de uma escrita que tem resposta. Uma que está a caminho, ou cujo cliente caiu, pode estar em menos de W réplicas, e aí
depende das R que respondem se uma leitura a encontra. Esta é a história de bob e carol (`replicas run` com os eventos do
[README](../replicated-store/README.pt-BR.md#r--w--n-não-é-linearizável)):

| | r1 | r2 | r3 |
|---|---|---|---|
| alice escreveu *tea* | tea v1 | tea v1 | tea v1 |
| alice escreve *soup*, e cai | soup v2 | tea v1 | tea v1 |
| bob lê de r1 e r2: *soup* | **soup v2** | **tea v1** | tea v1 |
| carol lê de r2 e r3: *tea* | soup v2 | **tea v1** | **tea v1** |

O remédio é que **uma leitura termina o que viu**. Antes de entregar o *soup* a alguém, bob o escreve, com a versão dele, nas réplicas que
não o têm, até W o terem. É a leitura que escreve de volta (*write-back*). Aí toda leitura posterior o encontra, ou algo mais novo:

1. Todas as leituras e escritas têm uma versão: a do valor que dão ou definem.
2. Quando uma operação com a versão $v$ termina, W réplicas têm $v$ ou algo mais novo. Para uma escrita essa é a regra, e para uma leitura é
   o *write-back*.
3. Então uma leitura posterior tem uma versão de pelo menos $v$, e uma escrita posterior uma acima de $v$.

Ordene as operações por versão, primeiro a escrita de cada versão e depois as leituras dela na ordem em que começaram. Essa ordem respeita os
tempos por causa do passo 3, e cada leitura dá a última escrita antes dela. Ele é linearizável. As execuções aleatórias mostram as duas
coisas: 6 de 200 não eram linearizáveis com R = W = 2, e nenhuma com o *write-back*.

Com R = N o *write-back* não faz falta. Toda leitura pergunta a todas as réplicas, e o que uma leitura encontrou numa delas, cada leitura
posterior encontra lá também.

**O reparo na leitura** é a forma fraca. Um cliente que vê um valor velho entre as respostas manda o novo para lá, e não espera. As cópias
ficam iguais mais cedo, e não há promessa.

**No código:** as réplicas de um armazenamento com quóruns só respondem a `GET` e `PUT`, em
[store/store.go](../replicated-store/store/store.go). Todo o resto é feito pelo cliente, `voter` em
[store/client.go](../replicated-store/store/client.go). O primário é `server` em
[store/primary.go](../replicated-store/store/primary.go).

## O que custa uma rede dividida

Quando a rede se divide, um cliente do lado menor tem duas escolhas: agir com as réplicas que alcança, ou esperar. Se ele escreve lá e tem
resposta, um cliente do outro lado não tem como saber, e uma leitura lá é velha. Isso vale para todo armazenamento, por mais esperto que
seja: de consistência e uma resposta para todos, uma divisão deixa uma só. É o que diz o teorema CAP.

A tabela é de 200 execuções aleatórias com três divisões e nenhuma queda cada (`replicas compare --crashes 0`):

| Armazenamento | Escritas respondidas | Valores velhos | Execuções não linearizáveis |
|---|---:|---:|---:|
| primário, assíncrono, leituras nele | 98,4 % | 336 | 108 |
| primário, síncrono, leituras nele | 93,4 % | 0 | 15 |
| quóruns, R=1 W=1 | 99,4 % | 735 | 172 |
| quóruns, R=2 W=2 | 97,4 % | 0 | 0 |
| quóruns, R=2 W=2, leitura que escreve | 97,4 % | 0 | 0 |

O teorema fala só de uma divisão. No resto do tempo, a escolha é entre uma resposta rápida e uma cuidadosa: a escrita de um primário síncrono
espera pela reserva mais lenta, e levou 64 tiques aqui, contra 30 da assíncrona.

## Erros comuns

- **Ler "R + W > N" como "consistência forte".** Ele exclui leituras velhas, sob condições, e não é linearizável.
- **Tomar um tempo esgotado por uma falha.** Uma escrita sem resposta pode ter acontecido. Mandá-la de novo como uma escrita nova pode pôr um
  valor velho depois que outra pessoa escreveu. Aqui a segunda mensagem tem o mesmo número, e o primário a faz uma vez.
- **Tentar outro primário depois de um tempo esgotado.** O primeiro ainda pode fazer a escrita. Só uma resposta que diz "não fiz nada, e nunca
  farei" torna isso seguro.
- **Fazer versões a partir dos relógios** de computadores diferentes.
- **Testar só que as cópias são iguais no fim.** Elas podem concordar no valor errado, como fazem com o *soup* acima.
- **Testar um armazenamento com um verificador que pergunta a ele.** O verificador daqui só lê o que os clientes fizeram e viram.
- **Tomar uma execução sem erro por um argumento.** Com R = 2 e W = 3, 200 execuções não acharam nada, e outras acham.

## Confira você mesmo

1. No desenho da primeira seção, o que a segunda leitura pode dar se a primeira escrita nunca teve resposta?
2. Isto é linearizável: alice escreve 1 de 0 a 10, bob escreve 2 de 0 a 10, carol lê 2 de 11 a 12, dave lê 1 de 13 a 14? E se dave lê de 11 a
   14? Pergunte a `replicas check alice:x=1@0-10 bob:x=2@0-10 carol:x?2@11-12 dave:x?1@13-14`.
3. Cinco réplicas, e duas delas podem estar caídas a qualquer momento. Que R e W ainda respondem a tudo e não dão nada velho? O
   `replicas sweep --n 5` tem os números.
4. No exemplo do primário assíncrono, deixe bob escrever duas vezes antes de r3 voltar. O que há no fim, e alguma escrita se perde?
   Experimente.
5. Com N = 3, R = 1 e W = 3, uma leitura pergunta a uma réplica. Por que duas leituras, uma depois da outra, ainda podem dar *soup* e depois
   *tea*?

## Referências

Onde cada entrada foi conferida está nas [referências de sistemas distribuídos](../../docs/references/distributed-systems.md).

- GIFFORD, D. K. Weighted voting for replicated data. In: Proceedings of the 7th ACM Symposium on Operating Systems Principles,
  1979. Quóruns com R e W, e versões.
- HERLIHY, M. P.; WING, J. M. Linearizability: a correctness condition for concurrent objects. ACM Transactions on Programming
  Languages and Systems, 12(3), 1990. A definição, e por que cada objeto pode ser verificado sozinho.
- WING, J. M.; GONG, C. Testing and verifying concurrent objects. Journal of Parallel and Distributed Computing, 17(1–2), 1993. A
  busca por uma ordem.
- GIBBONS, P. B.; KORACH, E. Testing shared memories. SIAM Journal on Computing, 26(4), 1997. O quanto é difícil verificar um histórico.
- ATTIYA, H.; BAR-NOY, A.; DOLEV, D. Sharing memory robustly in message-passing systems. Journal of the ACM, 42(1), 1995. Um registrador
  numa maioria de réplicas, cujas leituras escrevem de volta.
- GILBERT, S.; LYNCH, N. Brewer's conjecture and the feasibility of consistent, available, partition-tolerant web services. ACM
  SIGACT News, 33(2), 2002. O teorema CAP.
- DECANDIA, G. et al. Dynamo: Amazon's highly available key-value store. In: Proceedings of the 21st ACM SIGOPS Symposium on
  Operating Systems Principles, 2007. N, R e W num armazenamento em uso, com substitutas e reparo na leitura.
- COULOURIS, G.; DOLLIMORE, J.; KINDBERG, T. Sistemas distribuídos: conceitos e projeto. 4. ed. Bookman, 2007. Replicação.
- TANENBAUM, A. S.; VAN STEEN, M. Sistemas distribuídos: princípios e paradigmas. 2. ed. Pearson, 2007. Consistência e replicação.
