[English](planning.md) · **Português**

# Planejamento

Planejar é escolher as ações antes de agir, pensando no que cada uma faz. Um planejador recebe as ações e o objetivo como dados, e serve para qualquer mundo que possa ser
descrito assim. Este texto segue a mais antiga dessas descrições, o STRIPS, desde o agente que precisa de um plano até as estimativas que tornam rápida a busca por um.

**Antes de ler:** conjuntos; busca em largura e A*, em [busca heurística](heuristic-search.pt-BR.md).
**Neste repositório:** [strips-planner](../strips-planner/README.pt-BR.md), sobre os algoritmos de busca de [search-and-games](../search-and-games/README.pt-BR.md).

## O agente que planeja

Um agente percebe um mundo, decide e age. O que ele precisa saber para decidir separa um tipo do outro:

| Agente | Decide | Nesta área |
|---|---|---|
| reativo | por uma regra que vai do que ele percebe a uma ação | o ventilador do [controlador fuzzy](fuzzy-control.pt-BR.md) |
| com modelo | do mesmo jeito, com uma memória do que não vê agora | |
| com objetivo | procurando ações que terminem onde ele quer estar | este texto |
| com utilidade | comparando quão bons são os finais possíveis | os jogadores de [jogos](game-playing.pt-BR.md) |

Um agente com objetivo não precisa de uma regra nova para cada situação: com outro objetivo, o mesmo conhecimento das ações dá outro comportamento. O preço disso é a busca.

O planejamento clássico deixa o mundo o mais simples possível. Ele é **totalmente observável** (o início é conhecido), **determinístico** (uma ação sempre faz o mesmo), **estático** (nada
muda a não ser pelas ações do agente) e **discreto**, e as ações não têm duração. Com essas suposições, um plano é uma sequência de ações, e pode ser executado de olhos fechados.

## Estados, ações e objetivos no STRIPS

Um **fato** é um predicado com objetos, como `on(c, a)`, ou sem nenhum, como `hand-empty`. Um **estado** é o conjunto dos fatos que são verdadeiros. Tudo o que não está no conjunto é falso: essa é a
**hipótese do mundo fechado**, e é por ela que um estado pode ser escrito.

Um **esquema de ação** tem parâmetros e três listas de fatos sobre eles: o que ele **precisa** (`needs`), o que ele **acrescenta** (`adds`) e o que ele **apaga** (`deletes`). Com objetos no lugar dos parâmetros, ele é uma
ação $a$. Ela pode acontecer em um estado $s$ quando $\text{needs}(a) \subseteq s$, e então

$$
\text{result}(s, a) = (s \setminus \text{deletes}(a)) \cup \text{adds}(a)
$$

Um **objetivo** é um conjunto de fatos $G$, e um estado $s$ chega a ele quando $G \subseteq s$. Ele não diz nada sobre os fatos que não estão nele. Um **plano** é uma sequência de ações que podem acontecer uma depois da outra desde o início,
e cujo último estado chega ao objetivo.

### Exemplo resolvido

O mundo dos blocos tem uma mesa, blocos e uma mão que segura um bloco. No início da anomalia de Sussman, `c` está sobre `a`, e `a` e `b` estão na mesa:

```text
$ python -m strips show worlds/blocks/sussman.problem
...
  start
  [c]
  [a] [b]
  -----------

  objects  a, b, c
  start    on-table(a), on(c, a), clear(c), on-table(b), clear(b), hand-empty
  goal     on(a, b), on(b, c)
...
```

O esquema `unstack(x, y)` precisa de `on(x, y)`, `clear(x)` e `hand-empty`, acrescenta `holding(x)` e `clear(y)`, e apaga aquilo de que precisa. Com `c` no lugar de `x` e `a` no de `y`:

| Fato | antes | preciso | apagado | acrescentado | depois |
|---|---|---|---|---|---|
| `on(c, a)` | verdadeiro | sim | sim | | falso |
| `clear(c)` | verdadeiro | sim | sim | | falso |
| `hand-empty` | verdadeiro | sim | sim | | falso |
| `holding(c)` | falso | | | sim | verdadeiro |
| `clear(a)` | falso | | | sim | verdadeiro |
| `on-table(a)`, `on-table(b)`, `clear(b)` | verdadeiro | | | | verdadeiro |

A última linha é a importante. Uma ação diz só o que muda, e o resto fica. Dizer em lógica o que *não* muda, para cada ação e cada fato, é longo e fácil de errar: é o **problema do
quadro** (*frame problem*), e as duas listas do STRIPS são um jeito de contorná-lo.

### O que a descrição não consegue dizer

No STRIPS puro, um esquema precisa que fatos sejam verdadeiros, e nunca que sejam falsos. "Não há nada sobre x" é, por isso, um predicado próprio, `clear(x)`, e toda ação que põe algo sobre `x` ou tira algo dali tem de mantê-lo em dia. Uma
ação que se esquece disso é o defeito mais comum de um domínio, e nenhum planejador consegue perceber: ele planeja certo no mundo errado.

### No código

`apply`, em [strips/validate.py](../strips-planner/strips/validate.py), é a fórmula acima, com os conjuntos escritos como conjuntos. Um plano é conferido com ela e com nada mais, então um defeito da busca não consegue se esconder ali.

## Instanciação

Uma busca precisa de ações sobre objetos. Um esquema com $k$ parâmetros tem $n^k$ escolhas entre $n$ objetos, e a maioria nunca pode acontecer: `go(piano, letter, lookout)` é uma delas. O trabalho encontra as outras assim:

```text
conhecidos = os fatos do início
repita até não aparecer nada novo
    para cada esquema, e cada escolha de objetos cujas necessidades estão todas em conhecidos
        guarde a ação
        acrescente a conhecidos o que a ação acrescenta
```

Nada nunca sai de `conhecidos`, então ele tem todo fato que pode ser verdadeiro em algum momento, e talvez outros. Uma ação cujas necessidades não estão todas lá nunca pode acontecer: a primeira ação de uma sequência que a
tornasse possível também teria de estar faltando. Três consequências:

- **Constantes.** Um fato do início que nenhuma ação guardada acrescenta ou apaga é sempre verdadeiro, como `fits(piano, kombi)`. Ele fez o seu trabalho na escolha das ações, e sai dos estados.
- **Objetivos sem esperança.** Quando um fato do objetivo não está em `conhecidos`, não existe plano, e não é preciso busca para dizer isso.
- **A volta não vale.** Um objetivo em `conhecidos` ainda pode ser impossível, como dois blocos um sobre o outro. O que é apagado importa, e só a busca vê isso.

Com os fatos numerados, um estado é um número inteiro com um bit por fato, e o resultado de uma ação é `(state & ~deletes) | adds`.

### Custo

Com $n$ blocos, os quatro esquemas dão $2n + 2n^2$ ações e $n^2 + 3n + 1$ fatos: 24 e 19 com três blocos, 144 e 89 com oito. Cada estado expandido compara os seus bits com todas as ações.

## Busca para a frente

Os estados e as ações formam um grafo, e um plano é um caminho nele. A [busca em largura](heuristic-search.pt-BR.md) encontra um dos mais curtos. O problema é o tamanho do grafo, que é
exponencial no tamanho da descrição. No mundo dos blocos ele pode ser contado.

### Exemplo resolvido

Sem um bloco na mão, um estado é um jeito de repartir $n$ blocos diferentes entre torres. Ponha os blocos em fila, em uma de $n!$ ordens, e corte a fila em $k$ partes que não são vazias, o que pode ser feito de $\binom{n-1}{k-1}$ jeitos. Cada parte é uma torre, e as $k!$ ordens
das torres são o mesmo estado. Então

$$
t(n) = \sum_{k=1}^{n} \frac{n!}{k!} \binom{n-1}{k-1}
$$

Com um bloco na mão, há $n$ escolhas para ele e $t(n-1)$ jeitos de empilhar os outros. O total é $t(n) + n \cdot t(n-1)$. Com três blocos, $t(3) = 6 + 6 + 1 = 13$, $t(2) = 3$, e $13 + 3 \cdot 3 = 22$:

| Blocos | Torres | Estados |
|---|---|---|
| 3 | 13 | 22 |
| 4 | 73 | 125 |
| 5 | 501 | 866 |
| 6 | 4.051 | 7.057 |
| 7 | 37.633 | 65.990 |
| 8 | 394.353 | 695.417 |
| 10 | 58.941.091 | 104.906.621 |
| 12 | 12.470.162.233 | 22.359.039.925 |

### Quão difícil é

No caso geral, decidir se um problema STRIPS tem algum plano é PSPACE-completo (Bylander, 1994): um plano pode ter de ser exponencialmente longo. O mundo dos blocos é mais fácil, e mostra que a pergunta importa. *Algum* plano está sempre à mão: ponha todos
os blocos na mesa e depois construa as torres do objetivo de baixo para cima, o que move cada bloco no máximo duas vezes e leva no máximo $4n$ ações. Um plano *mais curto* é NP-difícil de encontrar (Gupta e Nau, 1992), porque depende de quais blocos podem ir
direto para o seu lugar.

## Estimativas

A* expande primeiro o estado com o menor $f = g + h$, em que $g$ conta as ações feitas e $h$ estima as que faltam. Quando $h$ nunca passa da distância verdadeira, ele é **admissível**, e o plano é um dos mais curtos. Quando, além disso, nenhuma ação faz
$h$ cair mais de um, ele é **consistente**, e nenhum estado precisa ser expandido duas vezes.

### Contar objetivos

A estimativa mais simples conta os fatos do objetivo que faltam, $h(s) = \lvert G \setminus s \rvert$. Se ela é admissível depende do problema:

> Seja $m$ o maior número de fatos do objetivo que faltam e que uma só ação pode tornar verdadeiros. Se $m \le 1$, a contagem é consistente. Se não, a contagem dividida por $m$ e arredondada para cima é.

Uma ação torna verdadeiros no máximo $m$ dos fatos que faltam, então $h(s) \le h(s') + m$ quando ela leva de $s$ a $s'$. Dividir por $m$ dá $h(s)/m \le h(s')/m + 1$, e arredondar os dois lados para cima mantém a ordem. No objetivo a estimativa é 0, então um caminho de $d$ ações começa em uma
estimativa de no máximo $d$.

No mundo dos blocos, só `stack(x, y)` acrescenta um fato `on`, e acrescenta um. Com objetivos feitos desses fatos, $m = 1$. Um objetivo que também pede `clear(x)` e `hand-empty` tem $m = 3$, já que `stack` dá os três de uma vez.

### Exemplo resolvido

Três coisas têm de ir da cozinha ao sofá. `carry` leva uma; `carry-tray` leva três, depois de `fetch-tray`. Aqui $m = 3$.

| Estado | $g$ | coisas que faltam | $g$ + contagem | $g$ + parte |
|---|---|---|---|---|
| início | 0 | 3 | 3 | 1 |
| depois de `carry` | 1 | 2 | 3 | 2 |
| depois de dois `carry` | 2 | 1 | 3 | 3 |
| depois de três `carry` | 3 | 0 | **3** | 3 |
| depois de `fetch-tray` | 1 | 3 | 4 | 2 |
| depois de `fetch-tray`, `carry-tray` | 2 | 0 | 2 | **2** |

Com a contagem, todo estado no caminho das três viagens tem soma 3, e o estado com a bandeja tem 4: A* chega ao objetivo com três ações e para. Com a parte, o estado com a bandeja tem soma 2 e é expandido antes
da terceira viagem, e o plano tem duas ações.

Uma contagem alta demais em alguns estados nem sempre custa o plano mais curto. Ela custa a garantia.

### Ignorar o que é apagado

Uma estimativa melhor vem de resolver, exatamente ou quase, um problema mais fácil. Tire as listas do que se apaga: o que é verdadeiro continua verdadeiro, então nada pode ser desfeito, e nunca se perde o que já foi feito. Todo plano do problema de verdade também é um plano do **relaxado**, então o
plano relaxado mais curto nunca é mais longo que o mais curto de verdade. O problema relaxado pode ser desenrolado em rodadas. Em cada uma, tudo o que é possível acontece ao mesmo tempo:

```text
$ python -m strips relax worlds/blocks/sussman.problem
sussman: the Sussman anomaly, with nothing ever deleted

  start    on-table(a), on(c, a), clear(c), on-table(b), clear(b), hand-empty

  round 1
    possible  pick-up(b), unstack(c, a)
    new       holding(b), holding(c), clear(a)

  round 2
    possible  pick-up(a), put-down(b), put-down(c), stack(b, a), stack(b, b), stack(b, c),
              stack(c, a), stack(c, b), stack(c, c)
    new       holding(a), on-table(c), on(b, a), on(b, b), on(b, c), on(c, b), on(c, c)

  round 3
    possible  pick-up(c), put-down(a), unstack(b, a), unstack(b, b), unstack(b, c),
              unstack(c, b), unstack(c, c), stack(a, a), stack(a, b), stack(a, c)
    new       on(a, a), on(a, b), on(a, c)

  The goal is there after 3 rounds: no plan has fewer actions.
  A plan without deletes has 5 actions:
    round 1  unstack(c, a)
    round 1  pick-up(b)
    round 2  stack(b, c)
    round 2  pick-up(a)
    round 3  stack(a, b)
  The shortest plan has 6.
```

Duas estimativas saem daqui.

**Rodadas** (`rounds`). O número de rodadas até o objetivo estar lá, 3 no exemplo. Uma ação só precisa de fatos de rodadas anteriores, então um plano com $d$ ações tem o seu objetivo em até $d$ rodadas. A estimativa é admissível, e consistente: uma ação a mais é, no máximo, uma
rodada a mais. Ela é baixa quando o objetivo tem partes que não dependem umas das outras, porque as rodadas contam a parte mais longa, e não a soma.

**Plano relaxado** (`relaxed-plan`). O número de ações de um plano relaxado, 5 no exemplo. Ele é construído da última rodada para a primeira: cada fato desejado toma uma ação que o dá na rodada em que ele aparece, e as necessidades dessa ação passam a ser desejadas. Um
plano construído assim é fácil de encontrar, e nem sempre é o mais curto dos relaxados, que são NP-difíceis de encontrar. Por isso a estimativa pode ser alta demais.

Um caso está nos mesmos três blocos. A mão segura `b`, e `a` e `c` estão na mesa. Três ações bastam: `stack(b, c)`, `pick-up(a)`, `stack(a, b)`. O plano relaxado tem quatro. Para pegar `a`, a mão tem de estar vazia, e a extração tira isso de
`put-down(b)`, embora `stack(b, c)`, que ela toma por causa de `on(b, c)`, também o dê. Dos 22 estados de três blocos, esse é o único em que a estimativa é alta demais para este objetivo, e ela passa por um.

O planejador FF (Hoffmann e Nebel, 2001) usa uma estimativa desse tipo, com outra busca. O HSP (Bonet e Geffner, 2001) usa outras, também calculadas sem o que se apaga.

### Quão boas elas são

Nos 125 estados de quatro blocos, com o objetivo de virar uma torre de cabeça para baixo:

```text
$ python -m strips measure worlds/blocks/turn-4.problem
turn-4: turn a tower of 4 blocks upside down
  125 states, 125 of them with a way to the goal
  the farthest is 12 actions from it

  estimate      of the distance  too high  by up to  jumps
  goal-count               29 %         0         0      0
  goal-share               29 %         0         0      0
  rounds                   43 %         0         0      0
  relaxed-plan             67 %         3         1      4

  of the distance: all the estimates added, over all the true distances added
  too high: states whose estimate is above the true distance
  jumps: actions along which the estimate falls by more than one
```

Uma estimativa que vê dois terços da distância vale mais do que parece, porque os estados que uma busca expande tendem a crescer exponencialmente com o que a estimativa não vê. Com oito blocos, a busca em largura expande 20.078 estados, a contagem 105, as rodadas 382 e o plano relaxado 16. Na
tabela acima as rodadas veem mais da distância que a contagem, e ainda assim expandem mais estados dessas torres. Estar perto na média não é tudo: uma estimativa também tem de separar os sucessores bons de um estado dos ruins.

## Objetivos que se atrapalham

É tentador resolver os fatos de um objetivo um de cada vez. Na anomalia de Sussman isso dá um plano mais longo em qualquer ordem, com três blocos e dois fatos:

| Ordem | Ações | O que acontece |
|---|---|---|
| `on(a, b)`, depois `on(b, c)` | 4 + 4 + 2 = 10 | `a` tem de sair de cima de `b`, para que `b` possa ser movido |
| `on(b, c)`, depois `on(a, b)` | 2 + 6 + 4 + 2 = 14 | `b` tem de sair de cima de `c`, que está sobre `a` |
| os dois juntos | 6 | `c` para a mesa, `b` sobre `c`, `a` sobre `b` |

O plano de seis ações intercala os dois: as duas primeiras ações são para `on(a, b)`, as duas seguintes para `on(b, c)`, e as duas últimas para `on(a, b)` de novo. Um planejador que só põe planos inteiros de cada objetivo um depois do outro não consegue encontrá-lo. Vários planejadores do começo dos anos 1970 faziam isso, e o exemplo,
do doutorado de Sussman sobre um programa que aprendia a resolver problemas assim, mostrou quanto custa. Uma busca no espaço de estados leva o objetivo inteiro em cada estado, então a ordem dos seus fatos
não significa nada para ela.

## Conferir um plano

Encontrar um plano é difícil, e conferir um é fácil: aplique as ações, procure aquilo de que cada uma precisa, e procure o objetivo no fim. O custo é proporcional ao comprimento do plano. Vale a pena escrever a conferência separada da busca, com os esquemas como estão no arquivo e sem as
ações instanciadas, porque então um erro precisa ser cometido duas vezes, de dois jeitos diferentes, para passar despercebido. A conferência diz que um plano é válido, e não que ele é curto. Isso se confere em problemas pequenos, contra uma busca que tenta toda sequência de ações.

```text
$ python -m strips validate worlds/blocks/sussman.problem tests/problems/greedy.plan
Not a plan for sussman.
  tests/problems/greedy.plan:4: pick-up(a): it needs clear(a)
  The state before it: clear(b), hand-empty, on(b, c), on(c, a), on-table(a)
```

## Erros comuns

- **Esquecer de apagar.** Sem `deletes clear(y)` em `stack`, cabem dois blocos em cima de um. O planejador encontra planos, e eles são válidos em um mundo que não é o pretendido. Olhe para os estados de um plano, e não só para as suas ações.
- **Ler um objetivo como um estado inteiro.** `on(a, b), on(b, c)` não diz que `c` está na mesa. Se isso importa, tem de estar no objetivo.
- **Usar A\* com qualquer estimativa e dizer que o plano é o mais curto.** A garantia é da estimativa, e na contagem de objetivos ela depende do problema.
- **Tomar um limite por uma resposta.** Uma busca que para porque viu estados demais não mostrou que não há plano.
- **Comparar buscas por contagens diferentes.** Estados expandidos, gerados e guardados são três números. Compare o mesmo.

## Confira o que aprendeu

1. Por que `clear(x)` é necessário como predicado, se ele decorre dos fatos `on`? O que `pick-up` teria de dizer sem ele?
2. Aplique `put-down(c)` à última coluna da primeira tabela de fatos. Quais deles mudam?
3. O objetivo é `on(a, b), clear(a), hand-empty`, e a mão segura `a` acima de `b`, que não tem nada em cima. O que diz a contagem de objetivos, e qual é a distância verdadeira?
4. De quantas rodadas e de quantas ações o problema relaxado precisa a partir do estado depois de `unstack(c, a)` da anomalia de Sussman? Confira: escreva um problema que começa ali e rode `relax`.
5. Escreva um domínio para atravessar um rio com uma cabra, um repolho e um lobo. De quais predicados você precisa, para que nenhuma ação precise que um fato seja falso?

## Referências

- FIKES, R. E.; NILSSON, N. J. Strips: a new approach to the application of theorem proving to problem solving. Artificial Intelligence, 2(3-4), 189-208, 1971. DOI 10.1016/0004-3702(71)90010-5. De onde vêm as listas do que se acrescenta e do que se apaga.
- RUSSELL, S.; NORVIG, P. Artificial intelligence: a modern approach. 3. ed. Prentice Hall, 2010. ISBN 978-0-13-604259-4. Capítulo 2 para os tipos de agente, e capítulo 10 para o planejamento clássico e as suas heurísticas.
- SUSSMAN, G. J. A computer model of skill acquisition. American Elsevier, 1975. ISBN 978-0-444-00159-7. O livro do doutorado em que a anomalia é descrita.
- GUPTA, N.; NAU, D. S. On the complexity of blocks-world planning. Artificial Intelligence, 56(2-3), 223-254, 1992. DOI 10.1016/0004-3702(92)90028-V. Por que um plano mais curto é difícil e outro qualquer não é.
- BYLANDER, T. The computational complexity of propositional STRIPS planning. Artificial Intelligence, 69(1-2), 165-204, 1994. DOI 10.1016/0004-3702(94)90081-7. Quão difícil é planejar, com e sem restrições às ações.
- BONET, B.; GEFFNER, H. Planning as heuristic search. Artificial Intelligence, 129(1-2), 5-33, 2001. DOI 10.1016/S0004-3702(01)00108-4. Estimativas calculadas no problema sem o que se apaga.
- HOFFMANN, J.; NEBEL, B. The FF planning system: fast plan generation through heuristic search. Journal of Artificial Intelligence Research, 14, 253-302, 2001. DOI 10.1613/jair.855. O plano relaxado como estimativa.

Os registros das referências estão em [docs/references/artificial-intelligence.md](../../docs/references/artificial-intelligence.md).
