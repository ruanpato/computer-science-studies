[English](consistent-hashing-and-chord.md) · **Português**

# Hashing consistente e Chord

Mil computadores dividem uma tabela de chaves e valores, e nenhum deles está no comando. Qual deles tem uma dada
chave? Como alguém a acha sem uma lista de todos os outros? E o que se move quando um computador chega ou vai embora?
Este texto explica a resposta do hashing consistente à primeira pergunta e a do Chord às outras duas, no anel que o
programa desta área desenha.

**Antes de ler:** funções e tabelas hash ([ordenação e
busca](../../algorithms-and-data-structures/notes/sorting-and-searching.pt-BR.md)), e logaritmos.
**Neste repositório:** [a simulação de uma tabela hash distribuída](../chord/README.pt-BR.md), e
[publicação/assinatura e entrega de mensagens](publish-subscribe.pt-BR.md), sobre um sistema que tem, sim, alguém no
meio.

## Quem tem uma chave?

Com $n$ computadores numerados a partir de 0, a primeira ideia é dar a chave $k$ ao computador $h(k) \bmod n$. Isso
espalha bem as chaves, e quebra quando $n$ muda. Uma chave só fica onde está se $h(k) \bmod n = h(k) \bmod (n + 1)$.
Num ciclo de $n (n + 1)$ valores do hash isso acontece $n$ vezes, então, fora

$$
\frac{n}{n (n + 1)} = \frac{1}{n + 1}
$$

das chaves, todas se movem: com 50 computadores e mais um, 98 % da tabela passa pela rede.

O **hashing consistente** aplica o hash também aos computadores. Os nomes dos nós e as chaves recebem um lugar num
anel de $2^m$ lugares, depois dos quais vem o 0 de novo. Uma chave pertence ao seu **sucessor**: o primeiro nó no
lugar dela ou depois dele, no sentido horário.

### Exemplo resolvido

Oito nós num anel de $2^6 = 64$ lugares, como o `chord ring` os desenha. Os lugares são os primeiros 6 bits do SHA-1
de cada nome:

```text
                                    1
                                          3
                           · · ·  · ● · ●
                    · · ·                  · · ·
                 ··               0              ··
               ·                                    ·    10
            · ·                                      ● ·    12
           ·                                            ●
          ··                                            ··
          ·                                              ·
          ·                                               ·
          ·                                              ·
          ··                                            ··
           ●                                            ·
      44    ● ●                                      · ·
       4342    ·                                    ●
                 ··                              ··     23
                    · · ·                  · · ·
                           · · ·  · · · ·
```

| Nó | Lugar | É dono dos lugares | Chaves, com os seus lugares |
|---|---:|---|---|
| `badger-0` | 1 | 45 a 1 | `snack-10` (1), `snack-3` (54), `snack-5` (48), `snack-7` (63), `snack-8` (47) |
| `beaver-0` | 3 | 2 a 3 | `snack-0` (2) |
| `pangolin-0` | 10 | 4 a 10 | `snack-1` (8) |
| `otter-0` | 12 | 11 a 12 | |
| `wombat-0` | 23 | 13 a 23 | `snack-11` (13) |
| `tapir-0` | 42 | 24 a 42 | `snack-2` (24), `snack-4` (36), `snack-6` (39), `snack-9` (33) |
| `quokka-0` | 43 | 43 | |
| `capybara-0` | 44 | 44 | |

O `badger-0` é dono de um intervalo que passa pelo 0. Agora o `teapot` entra em 40. Ele tira de `tapir-0` os lugares
24 a 40, com as chaves `snack-2`, `snack-4`, `snack-6` e `snack-9`, e nenhum outro nó percebe. Quando um nó sai, o
sucessor fica com o intervalo dele. Em média, uma mudança move $K / n$ de $K$ chaves, a parte de um nó.

### Quão parelho é isso?

Pouco. Um anel aleatório tem arcos de comprimentos muito diferentes, e a carga os acompanha. Acima, o `badger-0` é
dono de 21 dos 64 lugares, e o `quokka-0` de um. Com $n$ nós, o comprimento de um arco tem aproximadamente uma
distribuição exponencial, cujo desvio padrão é tão grande quanto a média, e o maior dos $n$ arcos tem cerca de

$$
H_n = 1 + \frac{1}{2} + \dots + \frac{1}{n} \approx \ln n + 0{,}58
$$

vezes a média: 5,2 para cem nós.

O remédio é dar a cada nó vários lugares, os seus **nós virtuais**. Com $v$ lugares, a carga de um nó é uma soma de
$v$ arcos, e o desvio de uma soma cresce mais devagar que a própria soma:

$$
\frac{\text{desvio}}{\text{média}} \approx \frac{1}{\sqrt{v}}.
$$

O `chord load`, com 100.000 chaves em 100 nós:

| Lugares por nó | Menor | Mediana | Maior | Maior ÷ média | Desvio ÷ média | $1/\sqrt{v}$ |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 6 | 822 | 3785 | 3,79 | 0,83 | 1,00 |
| 8 | 296 | 914 | 2139 | 2,14 | 0,38 | 0,35 |
| 64 | 685 | 985 | 1485 | 1,49 | 0,15 | 0,12 |

Os nós virtuais também deixam uma máquina grande ocupar mais lugares que uma pequena, e, quando uma máquina se vai, a
carga dela se divide entre muitos sucessores em vez de um. Custam memória e mensagens: cada lugar é mais um membro do
anel.

## Achar o dono

Quem tem a lista de todos os nós acha o dono por busca binária, e muitos sistemas com algumas centenas de nós fazem só
isso. A lista tem de estar em dia em todos os nós, a cada mudança. O Chord pergunta quão pouco um nó pode saber.

**Conhecer só o sucessor** basta: uma pergunta dá a volta no anel até chegar. Leva $n/2$ passos em média.

**Conhecer $m$ nós** torna a busca rápida. O **dedo** $i$ do nó $x$ é o sucessor de $x + 2^i$, para $i$ de 0 a $`m -
1`$. Os dedos são densos perto do nó e esparsos longe dele. Os dedos de `capybara-0`, em 44:

| Dedo | Primeiro nó a partir de | Que é |
|---:|---|---|
| 0 | 44 + 1 = 45 | `badger-0` (1) |
| 1 | 44 + 2 = 46 | `badger-0` (1) |
| 2 | 44 + 4 = 48 | `badger-0` (1) |
| 3 | 44 + 8 = 52 | `badger-0` (1) |
| 4 | 44 + 16 = 60 | `badger-0` (1) |
| 5 | 44 + 32 = 12 | `otter-0` (12) |

Com $n$ nós espalhados ao acaso, só cerca de $\log_2 n$ dos dedos são diferentes, qualquer que seja $m$.

### Como funciona

```text
acha(x, id):                          # x quer saber o dono de id
    em = x
    enquanto id não está em (em, sucessor de em]:
        em = o nó em (em, id) mais perto de id, entre os que em conhece
    devolve o sucessor de em
```

`(a, b]` é o intervalo que vai no sentido horário de $a$, sem o $a$, até $b$. Ele pode passar pelo 0, e é aí que está
a maioria dos erros.

### Exemplo resolvido

O `capybara-0` (44) procura o `snack-9`, que está em 33, 53 lugares adiante:

```mermaid
flowchart LR
    C["capybara-0 (44)<br/>faltam 53 lugares"] -->|"dedo 5"| O["otter-0 (12)<br/>faltam 21"]
    O -->|"dedo 0"| W["wombat-0 (23)<br/>faltam 10"]
    W -->|"33 está em (23, 42]"| T["tapir-0 (42)<br/>o dono"]
```

1. O nó 44 não conhece o dono. O nó que ele conhece mais perto de 33, e antes dele, é o 12.
2. O nó 12 conhece 23, 42, 43 e 44, e o mais perto antes de 33 é o 23.
3. O sucessor do nó 23 é o 42, e 33 está entre os dois: o 42 é o dono.

### Custo

Digamos que o lugar esteja $d$ adiante, com $2^i \le d < 2^{i+1}$. O dedo $i$ está a $2^i$ lugares ou mais, então há
dois casos. Se o dedo $i$ está antes do lugar, o passo anda pelo menos $2^i > d/2$ lugares, e sobra menos da metade da
distância. Se está depois, não há nó entre $2^i$ adiante e o lugar. Então o resto do caminho é mais curto que $2^i$, e
vale o mesmo argumento com um dedo menor. Assim, depois de $\log_2 n$ passos a distância é no máximo $2^m / n$, onde
só se esperam alguns nós, e

$$
\text{passos} = O(\log n)
$$

com alta probabilidade. Em média é metade disso: um passo de um dedo é necessário quando o bit correspondente da
distância é 1, e metade dos bits é. O `chord hops`, com 20.000 buscas em cada rede, conta os nós consultados, o dono
entre eles:

| Nós | Média | $\frac{1}{2} \log_2 n$ | 99 % das buscas | Maior | De sucessor em sucessor |
|---:|---:|---:|---:|---:|---:|
| 16 | 2,40 | 2 | 4 | 4 | 8 |
| 64 | 3,56 | 3 | 5 | 6 | 32 |
| 256 | 4,57 | 4 | 7 | 8 | 128 |
| 1024 | 5,56 | 5 | 9 | 10 | 512 |
| 4096 | 6,62 | 6 | 10 | 12 | 2048 |

## Entrar, e ficar sabendo

Um nó que entra conhece o próprio nome e um membro. Ele procura o próprio lugar, e a resposta é o seu sucessor. Se o
sucessor tem exatamente esse lugar, o nome tem de mudar: dois nós não podem ser donos do mesmo intervalo.

Três coisas ficam desatualizadas: o sucessor do nó anterior, os dedos de muitos outros e o lugar das chaves. O Chord
as acerta uma a uma, com rodadas de **estabilização** que cada nó faz de tempos em tempos:

```text
estabiliza(x):
    s = sucessor de x
    p = predecessor de s
    se p está em (x, s): s = p               # alguém entrou entre os dois
    sucessor de x = s
    avisa(s, x)

avisa(s, x):                                 # x acha que é o predecessor de s
    se s não tem predecessor, ou x está em (predecessor de s, s):
        predecessor de s = x
        dá a x as chaves que não estão em (x, s]

acerta_dedos(x):
    para cada i: dedo i de x = acha(x, x + 2^i)
```

Só os sucessores são necessários para uma resposta certa. Um dedo desatualizado leva a um nó mais longe do lugar que o
melhor, e a busca dá um ou dois passos a mais.

### Exemplo resolvido

O `teapot` entra em 40, num anel com os nós 12, 23, 43 e 44 (`chord play --nodes 4 join:teapot@40 get:snack-4
settle`):

```mermaid
sequenceDiagram
    participant W as wombat-0 (23)
    participant T as teapot (40)
    participant Q as quokka-0 (43)
    T->>Q: entrada: acha(40) deu 43
    Q->>T: chaves em (23, 40], e "antes de você vinha o 23"
    Note over W: ainda acha que o 43 vem depois dele
    W->>Q: estabiliza: quem vem antes de você?
    Q->>W: 40
    W->>T: avisa: eu venho antes de você
    Note over W: agora o 40 vem depois dele
```

Entre a segunda mensagem e a terceira, uma busca de `snack-4` (36) chega ao nó 43 passando pelo 23. O nó 43 já não tem
a chave. Mas ele sabe que o seu predecessor é o 40 e que 36 não está em $(40, 43]$, então manda a pergunta um nó para
trás. Na simulação cada nó confere isso, e as buscas estão certas também quando muitos nós entram um depois do outro
sem uma rodada no meio. Os testes experimentam isso com milhares de entradas.

## Sair, e falhar

Um nó que **se despede** entrega as chaves ao sucessor e apresenta os seus dois vizinhos um ao outro. Um nó que
**falha** não diz nada, e faltam duas coisas: um sucessor para o nó anterior, e as chaves dele.

Para a primeira, cada nó guarda uma **lista de $r$ sucessores**. Quando o primeiro não responde, o seguinte toma o
lugar dele. O anel só pode se quebrar quando todos os $r$ somem entre duas rodadas. Se cada nó falha com a probabilidade
$q$, independentemente, isso é $q^r$: com $q = 0{,}5$ e $r = 4$ são 6 %, e com $r = 16$ são 0,0015 %.

Para a segunda, o dono deixa **cópias** das suas chaves com os nós que o seguem. São os certos, pois o primeiro deles
é quem vira o dono quando ele falha:

```mermaid
flowchart LR
    P["12"] --> O["23<br/>dono de snack-11"] --> A["42<br/>cópia"] --> B["43<br/>cópia"] --> C["44"]
    P -. "o 23 falha: o 42 é o dono, e tem a chave" .-> A
```

Em cada rodada o dono mostra a quem tem as cópias que ainda precisa delas, e as põe em dia. Uma cópia que ninguém pede
mais é oferecida ao nó que hoje é dono da chave, e depois descartada.

### Quanto valem as rodadas

O `chord simulate` roda 200 rodadas num anel de cerca de 100 nós. Em cada rodada dois nós entram, um se despede e um
falha, e 50 buscas passam antes que alguém faça a manutenção:

| Cópias de uma chave | Buscas com o dono certo | Chaves perdidas, de 2000 |
|---:|---:|---:|
| 1, só o dono | 100,0 % | 1778 |
| 3 | 100,0 % | 0 |

O anel fica de pé nos dois casos. O que ele guarda depende das cópias. Com três, cada nó fez cerca de 32 perguntas por
rodada, a maioria para procurar os seus dedos.

## O que o Chord não promete

- **Um anel pode se partir em pedaços que são, cada um, um bom anel.** Um nó que perde a lista inteira de sucessores
  pode seguir sozinho, e a estabilização não junta dois anéis: cada nó só pergunta aos que conhece. O protocolo
  original podia até chegar a estados errados de que não saía, com entradas e falhas numa ordem infeliz; um modelo
  formal os achou anos depois dos artigos, junto com condições em que o protocolo está certo.
- **Cópias não são consistência.** Se um valor muda enquanto um detentor está fora de alcance, a cópia antiga continua
  lá. Quem pode ler o quê, e depois de qual escrita, é o assunto da issue
  [#152](https://github.com/ruanpato/computer-science-studies/issues/152).
- **Tempo.** A simulação tem rodadas, em que cada nó tem a sua vez, e uma resposta vem na hora. Entre nós de verdade
  as mensagens levam qualquer tempo, e ninguém vê uma rodada. Processos com atrasos e os relógios deles são o assunto
  da issue [#151](https://github.com/ruanpato/computer-science-studies/issues/151).
- **Perto no anel não é perto no mapa.** Uma busca pode atravessar um oceano a cada passo.
- **Só entre amigos.** Um nó que escolhe o próprio lugar escolhe as suas chaves, e um que mente manda as buscas para
  onde quiser.

## Erros comuns

- **Comparar lugares com `<`.** Funciona até um intervalo passar pelo 0. Compare distâncias: $x$ está em $(a, b]$
  quando $(x - a) \bmod 2^m \le (b - a) \bmod 2^m$ e $x \ne a$.
- **Esquecer o intervalo $(a, a]$.** Ele é o anel inteiro, e não nada. É do que um nó sozinho é dono.
- **Mover as chaves antes de dizer quem as tem,** ou o contrário, sem uma regra para o momento entre os dois.
- **Entregar as chaves de um nó que sai ao sucessor que ele lembra.** Um mais novo pode ter entrado entre os dois.
- **Testar só um anel em repouso.** Os erros estão entre as rodadas: uma entrada junto de outra, uma falha junto de
  uma entrada, um anel de dois.
- **Confiar que um hash é justo.** Poucos lugares aleatórios são desiguais; é preciso ter muitos.

## Confira o que entendeu

1. Quem é dono do lugar 45 no exemplo resolvido? E depois que `badger-0` sai?
2. Monte a tabela de dedos de `badger-0` (1), e compare com `chord fingers badger-0`.
3. Siga `chord lookup --from quokka-0 snack-9` à mão antes de rodar.
4. Com 50 nós e mais um que entra, que parte das chaves se move com o hashing consistente, e que parte com o resto da
   divisão? O teste `TestFewKeysMove` conta as duas.
5. Que tamanho precisa ter a lista de sucessores para o `chord simulate --fails 10 --joins 12` manter o anel? E
   quantas cópias para manter as chaves?

## Referências

Onde cada entrada foi conferida está nas [referências de sistemas
distribuídos](../../docs/references/distributed-systems.md).

- KARGER, D. et al. Consistent hashing and random trees. Proceedings of the 29th ACM Symposium on Theory of Computing,
  1997. De onde vem o hashing consistente.
- STOICA, I. et al. Chord: a scalable peer-to-peer lookup protocol for Internet applications. IEEE/ACM Transactions on
  Networking, 11(1), 2003. O protocolo, as demonstrações e as medições; uma versão mais curta saiu no SIGCOMM em 2001.
- ZAVE, P. Using lightweight modeling to understand Chord. ACM SIGCOMM Computer Communication Review, 42(2), 2012. Os
  estados de que o protocolo original não sai.
- ZAVE, P. Reasoning about identifier spaces: how to make Chord correct. IEEE Transactions on Software Engineering,
  43(12), 2017. Uma versão com uma demonstração.
- DECANDIA, G. et al. Dynamo: Amazon's highly available key-value store. Proceedings of the 21st ACM Symposium on
  Operating Systems Principles, 2007. Hashing consistente com nós virtuais e cópias num sistema em uso.
- COULOURIS, G.; DOLLIMORE, J.; KINDBERG, T. Sistemas distribuídos: conceitos e projeto. 4. ed. Bookman, 2007. O
  capítulo sobre sistemas peer-to-peer.
- TANENBAUM, A. S.; VAN STEEN, M. Sistemas distribuídos: princípios e paradigmas. 2. ed. Pearson, 2007. Arquiteturas
  peer-to-peer estruturadas, e nomeação com tabelas hash distribuídas.
