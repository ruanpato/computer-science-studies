[English](logical-clocks-and-election.md) · **Português**

# Relógios lógicos e a eleição de um líder

Programas que rodam separados não dividem um relógio, e uma mensagem entre eles leva um tempo desconhecido. Duas perguntas
que são fáceis num programa só ficam difíceis: qual de duas coisas veio primeiro, e quem está no comando agora. Este texto
explica o que "antes" ainda pode querer dizer, dois relógios que contam eventos em vez de segundos, e duas maneiras de
escolher um líder, com a suposição sobre o tempo de que elas precisam.

**Antes de ler:** o que são um grafo e um caminho
([Grafos](../../algorithms-and-data-structures/notes/graphs.pt-BR.md)), e por que um processo em silêncio pode estar morto ou
lento ([Publicação/assinatura e entrega de mensagens](publish-subscribe.pt-BR.md#morreu-ou-está-lento)).
**Neste repositório:** [a simulação de processos, relógios e eleições](../logical-clocks/README.pt-BR.md), de onde vêm todos
os exemplos.

## Antes, sem relógio

Dois computadores nunca mostram exatamente a mesma hora. Uma mensagem que sai às 10:00:00,005 pode chegar às 10:00:00,003
pelo relógio de quem recebe, e um programa que confia nesses números vê um efeito antes da sua causa.

O que é certo é isto: um processo conhece a ordem do que ele mesmo faz, e uma mensagem é enviada antes de ser recebida. A
relação **aconteceu antes** (*happened before*), escrita $a \rightarrow b$, não é feita de mais nada:

- se $a$ e $b$ são eventos do mesmo processo e $a$ vem primeiro, então $a \rightarrow b$;
- se $a$ envia uma mensagem e $b$ a recebe, então $a \rightarrow b$;
- se $a \rightarrow b$ e $b \rightarrow c$, então $a \rightarrow c$.

Quando não vale nem $a \rightarrow b$ nem $b \rightarrow a$, os dois são **concorrentes**, $a \parallel b$. Não quer dizer que
ocorreram no mesmo momento. Quer dizer que nenhum pode ter influenciado o outro, e que nenhum processo consegue descobrir
qual foi mais cedo.

### Exemplo resolvido

Uma lontra (*otter*) tira um cochilo e manda sopa a um vombate (*wombat*), que agradece a uma anta (*tapir*). Cada seta é uma
das duas primeiras regras, e um evento aconteceu antes de outro quando um caminho leva até ele. Os números nas caixas vêm nas
próximas seções.

```mermaid
flowchart LR
    subgraph P0["lontra"]
        e0["o1 cochila<br/>1<br/>1 0 0"]
        e1["o2 envia<br/>2<br/>2 0 0"]
        e0 --> e1
        e6["o3 cantarola<br/>3<br/>3 0 0"]
        e1 --> e6
    end
    subgraph P1["vombate"]
        e3["w1 cantarola<br/>1<br/>0 1 0"]
        e4["w2 recebe<br/>3<br/>2 2 0"]
        e3 --> e4
        e5["w3 envia<br/>4<br/>2 3 0"]
        e4 --> e5
    end
    subgraph P2["anta"]
        e2["t1 cantarola<br/>1<br/>0 0 1"]
        e7["t2 recebe<br/>5<br/>2 3 2"]
        e2 --> e7
    end
    e1 -.->|"sopa"| e4
    e5 -.->|"obrigado"| e7
```

O cochilo o1 aconteceu antes de t2, por o2, w2 e w3. O evento o3 e t2 são concorrentes: nenhum caminho leva de um ao outro.
Dos 28 pares de eventos, 16 são ordenados e 12 são concorrentes.

### No código

`Read`, em [clock/history.go](../logical-clocks/clock/history.go), tira a relação do registro de uma execução. Cada evento
vem depois das suas causas no registro, então o passado de um evento é o passado das suas duas causas diretas, e essas duas.

## Relógios de Lamport

Um relógio de Lamport é um número em cada processo, que começa em 0.

```text
antes de um evento próprio, ou de um envio:  L = L + 1
uma mensagem leva o L do seu envio
ao receber uma mensagem com o valor S:  L = max(L, S) + 1
```

Cada passo da relação aumenta o número, e cada caminho de passos também. Esta é a **condição do relógio**:

$$
a \rightarrow b \quad \Longrightarrow \quad L(a) < L(b)
$$

### Exemplo resolvido

No diagrama, o primeiro número é $L$. O vombate tem $L = 1$ quando a sopa chega com um 2, então w2 recebe
$\max(1, 2) + 1 = 3$. A anta também tem 1, e t2 recebe $\max(1, 4) + 1 = 5$.

A seta da condição só vai num sentido. O evento o3 tem 3 e t2 tem 5, e mesmo assim são concorrentes. Numa execução de três
processos que conversam por 60 tiques (`clocks relations`), 25 dos 35 pares concorrentes têm números diferentes e parecem
ordenados. O que o número diz com certeza é uma negação: se $L(a) \ge L(b)$, então $a$ não aconteceu antes de $b$.

### Uma ordem para todos

Ordene os eventos por $L$, e pelo número do processo onde $L$ é igual:

```math
a \Rightarrow b \quad \text{quando} \quad L(a) < L(b), \; \text{ou} \; L(a) = L(b) \; \text{e} \; P(a) < P(b)
```

Dois eventos de um processo nunca têm o mesmo $L$, então esta é uma **ordem total**: de dois eventos, um sempre é o primeiro.
Ela tem $\rightarrow$ dentro de si, então nenhum evento vem antes da sua causa. E todos os processos que conhecem os eventos
chegam à mesma ordem, sem perguntar uns aos outros. É isso que a torna útil: se todas as cópias de uma estrutura de dados
aplicam as mesmas mudanças nessa ordem, elas terminam iguais.

No exemplo a ordem é o1, w1, t1, o2, o3, w2, w3, t2. No tempo da simulação, o2 foi antes de t1 e de w1. Ninguém no sistema
consegue saber, e nada nele depende disso.

Para *usar* a ordem, um processo precisa saber que nenhum evento com um número menor ainda está a caminho. Ele pode esperar
até ter ouvido algo maior de cada um dos outros processos, o que só funciona enquanto todos estão de pé.

## Relógios vetoriais

Um relógio de Lamport esquece de onde veio o seu valor. Um relógio vetorial guarda um número para cada processo: a entrada
$i$ conta os eventos do processo $i$ que o evento atual pode conhecer.

```text
em cada evento do processo p:            V[p] = V[p] + 1
uma mensagem leva o V do seu envio
ao receber uma mensagem com S:           V[i] = max(V[i], S[i]) para cada i, e V[p] conta este evento também
```

Vetores são comparados entrada por entrada. $V(a) < V(b)$ quando nenhuma entrada de $V(a)$ é maior e pelo menos uma é menor.
Agora a seta vai nos dois sentidos:

$$
a \rightarrow b \quad \Longleftrightarrow \quad V(a) < V(b)
$$

Da esquerda para a direita é o mesmo argumento de antes. Da direita para a esquerda, seja $a$ o evento número $k$ do processo
$p$, de modo que $V(a)[p] = k$. Se $V(b)[p] \ge k$, então $b$ tirou o $k$ de algum lugar. Uma entrada de $p$ só cresce em
eventos do próprio $p$, e só viaja em mensagens, então um caminho leva do evento $k$ de $p$ até $b$. Isso também dá um
atalho: entre eventos de processos diferentes, uma comparação basta.

### Exemplo resolvido

| Par | Vetores | Comparação | Relação |
|---|---|---|---|
| o1, t2 | `1 0 0` e `2 3 2` | nenhuma entrada é maior | o1 antes de t2 |
| o3, t2 | `3 0 0` e `2 3 2` | 3 > 2, e 0 < 3 | concorrentes |
| w1, t1 | `0 1 0` e `0 0 1` | 1 > 0, e 0 < 1 | concorrentes |

O vetor de t2 se lê assim: dois eventos da lontra, três do vombate e dois meus. Então ele conhece o2, e não conhece o3.

**A resposta antes da pergunta.** A lontra pergunta algo à anta, e depois ao vombate. A mensagem para a anta é lenta, e o
vombate conta a sua resposta à anta na mesma hora:

| Evento | Vetor (lontra, anta, vombate) |
|---|---|
| o1: a lontra pergunta à anta | `1 0 0` |
| o2: a lontra pergunta ao vombate | `2 0 0` |
| w2: o vombate envia a resposta à anta | `2 0 2` |
| t1: a anta recebe a resposta | `2 1 2` |
| t2: a anta recebe a pergunta | `2 2 2` |

A pergunta leva `1 0 0` e a resposta leva `2 0 2`. A primeira é menor, então a anta sabe que a pergunta está no passado da
resposta, embora tenha chegado depois. Um programa de conversa que mostra as mensagens numa ordem desse tipo nunca mostra uma
resposta acima da sua pergunta.

### Custo

| | Lamport | Vetorial |
|---|---|---|
| Tamanho de um valor, com $n$ processos | um número | $n$ números |
| Recepção de uma mensagem | $O(1)$ | $O(n)$ |
| Comparar dois eventos | só exclui um dos sentidos | diz a relação, $O(n)$, ou $O(1)$ quando os processos são conhecidos |

Em geral não dá para economizar os $n$ números: existem execuções em que todo vetor que dá a relação dessa maneira precisa
ter $n$ entradas.

### No código

`Lamport`, `Vector` e `Clocks`, em [clock/clock.go](../logical-clocks/clock/clock.go). A rede chama `Clocks.Stamp` em cada
evento que um processo percebe, e põe o carimbo de um envio na mensagem. Os próprios processos não sabem nada de relógios,
então os mesmos relógios servem também para as eleições.

Um relógio não pode voltar atrás numa queda. Se ele recomeça do 0, um evento posterior de um processo ganha um número menor
que o de um anterior. Aqui os relógios sobrevivem a uma queda, como se cada valor estivesse num disco antes que alguém
pudesse vê-lo. `TestAClockThatForgets` tira o disco, e as duas condições se quebram.

## Escolher um líder

Algumas tarefas são simples quando um processo decide: quem fica com uma trava, em que ordem as coisas são escritas, quem
assume um trabalho. Todos conhecem os números de todos os processos, e deve liderar o de número mais alto entre os que estão
de pé. O problema é perceber que o líder sumiu, e concordar sobre o próximo, enquanto mais deles podem cair.

### O que a eleição precisa supor

Um processo percebe uma queda por um silêncio. Sem limite para a demora de uma mensagem, um silêncio não diz nada. Por isso as
duas eleições daqui supõem um limite $D$ que nenhuma mensagem ultrapassa, e que um processo responde na hora. Uma pergunta
sem resposta depois de $2D$ quer dizer, então, que o outro caiu.

O líder manda um sinal de vida, um **heartbeat**, a cada $H$ tiques. O último levou pelo menos um tique e o próximo leva no
máximo $D$, então quem não ouve nada por $H + D$ convoca uma eleição.

### Como funciona: a eleição do valentão (*Bully*)

```text
convocar uma eleição:
    perguntar a todos os processos acima de mim (ELECTION)
    ninguém responde em 2D:    eu lidero, e aviso todos os que estão abaixo (COORDINATOR)
    alguém responde:           esperar um COORDINATOR até 4D depois do começo; se não vier, convocar de novo

ao receber ELECTION de baixo:  responder ANSWER; depois convocar uma eleição, se não houver uma minha em andamento
ao receber COORDINATOR:        seguir quem mandou
no começo, e depois de uma queda:  convocar uma eleição
```

O processo mais alto não tem a quem perguntar, então toma a liderança assim que começa. Daí vem o nome do algoritmo.

Por que $4D$? Digamos que $h$ é o processo mais alto de pé. A pergunta chega a $h$ em no máximo $D$, $h$ espera $2D$ por
respostas que não vêm, e a palavra dele leva mais $D$. Se até lá ela não chegou, $h$ caiu nesse meio tempo.

### Exemplo resolvido

Quatro processos com $D = 20$ e $H = 100$. O líder p4 cai em 150, e p3 em 240, quando acabou de prometer que assumiria
(`clocks election --processes 4 crash:4@150 crash:3@240`):

| Tique | O que acontece |
|---:|---|
| 150 | p4 cai |
| 225 | p1 não ouve nada há 120 tiques, e pergunta a p2, p3 e p4 |
| 229 | p2 também sente falta do líder, e pergunta a p3 e p4 |
| 233 | p3 responde a p1, e pergunta a p4 |
| 240 | p3 cai. A resposta dele a p1 ainda está a caminho |
| 250 | p1 tem uma resposta, e espera uma palavra de cima |
| 270 | ninguém respondeu a p2 em 41 tiques: ele lidera, e avisa p1 |
| 284 | p1 segue p2 |

Se p2 também tivesse caído, p1 teria esperado até o tique 307, convocado de novo, e liderado.

### Quando o limite está errado

Agora as mensagens levam até 20 tiques, e os processos acreditam num limite de 5
(`clocks election --processes 4 --limit 5 crash:4@150`):

| Tique | O que acontece | Quem pensa que lidera |
|---:|---|---|
| 150 | p4 cai | |
| 213 a 222 | p3, p2 e p1 convocam eleições, um depois do outro | |
| 224 | p3 esperou 11 tiques por p4, que caiu, e lidera | p3 |
| 228 | p2 esperou 11 tiques por p3. A pergunta dele ainda está a caminho | p3, p2 |
| 233 | p1 esperou 11 tiques por p2 e p3 | p3, p2, p1 |
| 238 | a palavra de p3 chega | p3 |

Três líderes de uma vez, e nenhum processo fez nada de errado pelas suas próprias regras. Um limite mais longo torna isso
raro, e torna toda eleição mais lenta. Se as mensagens podem levar qualquer tempo, nenhum limite está certo, e então nenhum
algoritmo consegue *garantir* uma decisão: um resultado famoso diz isso do acordo entre processos dos quais um pode cair.

Uma **rede partida** é o caso extremo, em que as mensagens entre dois grupos nunca chegam. Cada grupo elege o mais alto dos
seus (`clocks election split:1,2,3/4,5@150 heal@500`), e os dois líderes ficam até a rede se juntar. Nenhum tempo de espera
ajuda. Sistemas que nunca podem ter dois líderes contam votos: só um grupo com mais da metade de *todos* os processos pode
eleger, e não existem dois grupos assim. O preço é que o lado menor fica parado.

Há uma sobreposição curta mesmo quando o limite está certo. Quando um processo mais alto volta, ele lidera na hora, e o líder
antigo fica sabendo até $D$ depois. O valentão promete quem lidera no fim, e não que nunca haja mais de um.

### Como funciona: a eleição num anel

Os processos formam um anel, e cada um só escreve ao seguinte.

```text
convocar uma eleição:     mandar o meu número ao próximo processo
num número acima do meu:      passar adiante
num número abaixo do meu:     mandar o meu no lugar, se eu ainda não mandei um tão alto
no meu próprio número:        ele deu a volta inteira, então sou o mais alto: eu lidero, e um COORDINATOR dá a volta
```

Na forma simples, uma única queda quebra o anel. Aqui cada mensagem é confirmada, e depois de $2D$ sem confirmação quem
enviou tenta o seguinte ao próximo. Um processo que convoca uma eleição e não ouve um resultado convoca de novo depois de um
tempo que basta para três voltas.

### Quantas mensagens

O mais alto de $n$ processos está caído e o mais baixo percebe. Na eleição do valentão, o processo $i$ pergunta aos $n - i$
acima dele. Cada pergunta a um processo de pé é respondida, e o vencedor avisa os outros:

```math
\underbrace{\frac{n(n-1)}{2}}_{\text{perguntas}} + \underbrace{\frac{(n-1)(n-2)}{2}}_{\text{respostas}} + \underbrace{(n-2)}_{\text{resultado}} = (n-1)^2 + n - 2
```

No anel, com os números em ordem, são $n - 2$ passos até o vencedor, $n - 1$ para o número dele dar a volta e $n - 1$ para o
resultado. Cada passo tem a sua confirmação, e duas mensagens vão ao processo caído: $6n - 6$ ao todo.

| Processos | Valentão, mensagens | Valentão, tiques | Anel, mensagens | Anel, tiques |
|---:|---:|---:|---:|---:|
| 4 | 11 | 66 | 18 | 157 |
| 16 | 239 | 72 | 90 | 659 |
| 64 | 4031 | 72 | 378 | 2522 |

O valentão pergunta a todos ao mesmo tempo, e leva cerca de $3D$, quantos quer que sejam. O anel é lento, e econômico. Quando
quem percebe primeiro é o processo logo abaixo do líder antigo, o valentão só precisa de $n - 1$ mensagens.

### No código

[election/bully.go](../logical-clocks/election/bully.go), [election/ring.go](../logical-clocks/election/ring.go), e o que os
dois têm em comum, os heartbeats, em [election/election.go](../logical-clocks/election/election.go). `Judge`, em
[election/judge.go](../logical-clocks/election/judge.go), olha uma execução de fora: quem deveria liderar, quem pensa que
lidera, e por quanto tempo houve dois.

## Erros comuns

- **Ler "concorrentes" como "ao mesmo tempo".** Dois eventos concorrentes podem estar a horas um do outro.
- **Ler $L(a) < L(b)$ como "$`a`$ aconteceu antes de $b$".** Isso só exclui o contrário.
- **Somar um antes de tirar o máximo.** $\max(L + 1, S)$ dá a uma recepção o mesmo número do seu envio quando $S > L$.
- **Esquecer que a recepção é um evento.** Um vetor que só tira o máximo não a conta, e uma recepção sem novidade fica igual
  ao evento anterior.
- **Guardar o relógio só na memória.** Depois de uma queda, ele volta atrás.
- **Um tempo de espera de exatamente $2D$.** A resposta pode chegar nesse tique. Se vem primeiro o temporizador ou a mensagem
  é então acaso.
- **Esperar para sempre por quem respondeu.** Ele pode cair entre a resposta e a vitória. A espera também precisa de um fim,
  depois do qual o processo convoca de novo.
- **Deixar uma ficha dar voltas para sempre.** Num anel, o número de um processo que caiu nunca mais encontra o dono. Aqui
  cada ficha tem um número aleatório, e um processo age sobre ela uma vez só.
- **Testar uma eleição só com uma queda.** Os erros estão numa queda durante a eleição, em duas de uma vez, e num processo que
  volta enquanto os outros escolhem.

## Confira você mesmo

1. No diagrama, quais eventos aconteceram antes de w2? Leia-os no vetor dele, e confira com os caminhos.
2. Dê uma execução de dois processos com uma recepção cujo valor de Lamport passa em mais de 1 o do evento anterior.
3. Cinco processos, e as mensagens levam de 5 a 20 tiques. Em `clocks election --limit 20 crash:5@150`, por que a eleição pode
   começar até 140 tiques depois da queda? Tente `--heartbeat 20`. Quanto custa?
4. Quantas mensagens o valentão usa com 10 processos quando o mais baixo percebe? E o anel? `clocks messages --processes 10`
   tem as respostas.
5. Sete processos se dividem em grupos de três e quatro. Que grupo pode eleger um líder, se é preciso mais da metade de
   todos? E com seis processos, em dois grupos de três?

## Referências

Onde cada entrada foi conferida está nas [referências de sistemas distribuídos](../../docs/references/distributed-systems.md).

- LAMPORT, L. Time, clocks, and the ordering of events in a distributed system. Communications of the ACM, 21(7), 1978. A
  relação, o relógio e a ordem total, com uma trava como exemplo.
- FIDGE, C. Logical time in distributed computing systems. Computer, 24(8), 1991. Relógios vetoriais, para processos e para
  programas com outras formas de comunicação.
- CHARRON-BOST, B. Concerning the size of logical clocks in distributed systems. Information Processing Letters, 39(1),
  1991. Por que um vetor precisa de uma entrada para cada processo.
- GARCIA-MOLINA, H. Elections in a distributed computing system. IEEE Transactions on Computers, C-31(1), 1982. A eleição do
  valentão, as suposições dela, e outra eleição para quando elas não valem.
- CHANG, E.; ROBERTS, R. An improved algorithm for decentralized extrema-finding in circular configurations of processes.
  Communications of the ACM, 22(5), 1979. A eleição num anel.
- FISCHER, M. J.; LYNCH, N. A.; PATERSON, M. S. Impossibility of distributed consensus with one faulty process. Journal of
  the ACM, 32(2), 1985. O resultado sobre processos sem limite de tempo.
- COULOURIS, G.; DOLLIMORE, J.; KINDBERG, T. Sistemas distribuídos: conceitos e projeto. 4. ed. Bookman, 2007. Tempo e estados
  globais, e coordenação e acordo.
- TANENBAUM, A. S.; VAN STEEN, M. Sistemas distribuídos: princípios e paradigmas. 2. ed. Pearson, 2007. Sincronização.
