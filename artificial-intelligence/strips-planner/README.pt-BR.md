[English](README.md) · **Português**

# Planejador STRIPS

Um planejador que lê de um arquivo de texto o que pode ser verdadeiro e o que pode ser feito, e encontra as ações que levam de um início a um objetivo. Ele move
blocos em uma mesa, leva um piano e um almoço pela cidade com uma kombi e uma cabra, e carrega os petiscos até o sofá antes de um filme, sem uma linha
de código sobre blocos, cabras ou filmes. Todo plano é conferido por um validador que não compartilha nada com a busca.

| | |
|---|---|
| Área | [Inteligência artificial](../README.pt-BR.md) |
| Linguagem e ferramentas | Python 3.12 ou mais novo, só a biblioteca padrão; ruff; unittest |
| Roda em | `python` |

Ele é escrito em Python porque os números inteiros dele têm quantos bits for preciso, o que faz de um estado um número e de um passo da busca duas operações com ele.

## O que pede

- um formato de texto para domínios e problemas STRIPS: predicados, ações com precondições e listas do que acrescentam e apagam, um início e um objetivo;
- a instanciação das ações, e os sucessores de um estado;
- busca para a frente no espaço de estados, em largura e com A* e uma estimativa que conta os fatos do objetivo que faltam;
- o mundo dos blocos, com problemas de tamanho crescente;
- o plano de cada problema, e quantos estados foram expandidos para encontrá-lo.

## Conteúdo

| Arquivo | O que tem |
|---|---|
| [strips/model.py](strips/model.py) | fatos, esquemas de ação, domínios e problemas |
| [strips/language.py](strips/language.py) | os formatos de texto, e os leitores que informam todos os erros com a linha |
| [strips/ground.py](strips/ground.py) | de esquemas a ações sobre objetos, e de conjuntos de fatos a bits |
| [strips/heuristics.py](strips/heuristics.py) | quatro estimativas das ações que faltam |
| [strips/search.py](strips/search.py) | o espaço de estados, entregue aos algoritmos de busca de [search-and-games](../search-and-games/README.pt-BR.md) |
| [strips/validate.py](strips/validate.py) | a conferência de um plano, só com os esquemas e conjuntos de fatos |
| [strips/measure.py](strips/measure.py) | a distância verdadeira de cada estado de um problema pequeno, e os objetivos um de cada vez |
| [strips/view.py](strips/view.py), [strips/cli.py](strips/cli.py) | os desenhos das torres e a linha de comando |
| [worlds/blocks/](worlds/blocks/), [worlds/delivery/](worlds/delivery/), [worlds/sofa/](worlds/sofa/) | três domínios e os seus problemas |
| [tests/](tests/), [demo.sh](demo.sh) | testes de unidade e execuções de ponta a ponta; a sessão roteirizada de `./run ... demo` |

A busca em largura e o A* são as funções `breadth_first` e `a_star` de
[searchgames/search.py](../search-and-games/searchgames/search.py), usadas como estão. Elas pedem a um problema um início, um teste de objetivo e os
sucessores de um estado, e `Space`, em `strips/search.py`, responde com as ações instanciadas. Os dois trabalhos contam os estados expandidos do mesmo jeito: um estado conta quando é tirado da fronteira e os seus sucessores são calculados.

## Como rodar

### Em container

Da raiz do repositório (veja o [guia de execução](../../docs/running.md) para a preparação da primeira vez):

```sh
./run artificial-intelligence/strips-planner test                                                # todos os testes
./run artificial-intelligence/strips-planner run plan worlds/blocks/sussman.problem --draw       # um plano, desenhado
./run artificial-intelligence/strips-planner run animate worlds/blocks/fridge.problem            # um plano, em movimento
./run artificial-intelligence/strips-planner demo                                                # onze cenas, sem entrada
./run artificial-intelligence/strips-planner shell                                               # um shell em que python -m strips roda
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos. `./run <pasta> run` inicia `python -m strips` nesta pasta e acrescenta os
seus próprios argumentos.

### Nativo

Nesta pasta, dentro de uma cópia inteira do repositório, com Python 3.12 ou mais novo. Não há nada a instalar.

| Sistema | Requisitos | Rodar |
|---|---|---|
| Linux | `python3` | `python3 -m strips plan worlds/blocks/sussman.problem --draw` |
| macOS | Python do python.org ou do Homebrew | `python3 -m strips plan worlds/blocks/sussman.problem --draw` |
| Windows | Python do python.org | `py -m strips plan worlds/blocks/sussman.problem --draw` |

`python -m unittest discover -s tests` roda os testes de unidade; `sh tests/run-tests.sh` roda tudo e precisa também do ruff. Tudo foi rodado no
container, com Python 3.14; nada foi rodado nativamente.

### Comandos

| Comando | O que faz |
|---|---|
| `show ARQUIVO` | descreve um domínio ou um problema |
| `plan ARQUIVO...` | encontra um plano e o confere; `--draw` desenha as torres depois de cada ação, e `--bare` imprime só as ações |
| `compare ARQUIVO...` | os estados que cada método expande, em vários problemas |
| `relax ARQUIVO` | o mesmo problema quando nada nunca é apagado, rodada por rodada |
| `in-turn ARQUIVO` | toma os fatos do objetivo um de cada vez, em todas as ordens |
| `measure ARQUIVO` | visita todos os estados e compara as estimativas com a distância verdadeira |
| `validate ARQUIVO PLANO` | confere um plano escrito em um arquivo de texto, e diz onde ele falha |
| `animate ARQUIVO` | mostra um plano em movimento no terminal; `--delay` define os segundos entre os desenhos |

`plan` e `animate` aceitam `--method`: `breadth-first`, que é o padrão, ou uma das estimativas do A*: `goal-count`, `goal-share`, `rounds` e `relaxed-plan`.
Uma busca para em 200.000 estados, e `--limit` muda isso. `--no-color` e a variável `NO_COLOR` desligam as cores. O código de saída é 0, 1 quando não há plano ou um plano
é recusado, ou 2 para um erro em um arquivo ou em um comando.

### Exemplo

```text
$ python -m strips plan worlds/blocks/sussman.problem --draw
sussman: the Sussman anomaly
  breadth-first: 6 actions, 21 states expanded, 42 generated

    1. unstack(c, a)  take c from the top of a
    2. put-down(c)    put c on the table
    3. pick-up(b)     take b from the table
    4. stack(b, c)    put b on c
    5. pick-up(a)     take a from the table
    6. stack(a, b)    put a on b

  start         1. unstack    2. put-down   3. pick-up    4. stack      5. pick-up    6. stack
                <c>                             <b>                     <a>
                                                                                              [a]
  [c]                                                             [b]           [b]           [b]
  [a] [b]       [a] [b]       [a] [b] [c]   [a]     [c]   [a]     [c]           [c]           [c]
  -----------   -----------   -----------   -----------   -----------   -----------   -----------

  Checked without the planner: each action can happen, and the goal is there at the end.
  No plan is shorter: this method never gives a longer one for this problem.
```

`[c]` é um bloco e `<c>` é um bloco na mão. Cada bloco tem o seu lugar na mesa, e uma torre fica no lugar do seu bloco mais baixo.

## O formato dos arquivos

Um domínio, em um arquivo `.domain`, diz o que pode ser verdadeiro e o que pode ser feito. Esta é uma ação de [worlds/blocks/blocks.domain](worlds/blocks/blocks.domain), com
aquilo de que ela fala:

```text
domain blocks: blocks on a table, and a hand that holds one at a time

predicate on(x, y): {x} is on {y}
predicate clear(x): nothing is on {x}
predicate holding(x): the hand holds {x}
predicate hand-empty: the hand is empty

action stack(x, y): put {x} on {y}
  needs holding(x), clear(y)
  adds on(x, y), clear(x), hand-empty
  deletes holding(x), clear(y)
```

Um problema, em um arquivo `.problem` ao lado do seu domínio, dá nome aos objetos:

```text
problem sussman: the Sussman anomaly
domain blocks
objects a, b, c
start on-table(a), on(c, a), clear(c)
start on-table(b), clear(b), hand-empty
goal on(a, b), on(b, c)
```

| Comando | Significado |
|---|---|
| `domain NOME: título`, `problem NOME: título` | o nome do que o arquivo descreve; o título é para pessoas |
| `predicate NOME(x, y): frase` | algo que se pode dizer de objetos; a frase tem os parâmetros entre chaves, e pode faltar |
| `action NOME(x, y): frase` | algo que se pode fazer, com as linhas abaixo dele |
| `needs`, `adds`, `deletes` | fatos sobre os parâmetros, separados por vírgulas: o que tem de ser verdadeiro, o que passa a ser e o que deixa de ser |
| `needs x != y` | os dois parâmetros têm de ser objetos diferentes |
| `domain NOME` em um problema | o domínio está em `NOME.domain`, na mesma pasta |
| `objects`, `start`, `goal` | os objetos, os fatos verdadeiros no início, e os fatos que têm de ser verdadeiros no fim |

Uma lista pode continuar em outra linha com a mesma primeira palavra, `#` inicia um comentário, e maiúsculas e recuos não importam. Um fato que não está em `start` é falso. Nada pode
precisar ser falso: um domínio diz o contrário com outro predicado, como `clear` faz com "há um bloco em cima dele". Um plano tem uma ação por linha, como `stack(b, c)`.
Um arquivo com erros é recusado, e todos eles são mostrados:

```text
$ python -m strips show tests/problems/broken.domain
strips: tests/problems/broken.domain:2: the sentence speaks of {z}, which is not in on(x, y)
strips: tests/problems/broken.domain:5: on(x) has 1 name; write it as on(x, y)
strips: tests/problems/broken.domain:6: there is no predicate 'heavy'; there is: on, clear
strips: tests/problems/broken.domain:8: 'y' in 'clear(y)' is not a parameter of throw(x)
strips: tests/problems/broken.domain:10: a line of a domain cannot start with 'wait'; use domain, predicate, action, needs, adds or deletes
```

## Conceitos

Um **agente** percebe um mundo, escolhe ações e age. Este tem um **objetivo**, e escolhe pensando adiante: ele sabe o que as suas ações fazem, encontra uma sequência que termina onde ele
quer, e então age sem olhar de novo. Isso só é seguro quando o mundo é todo conhecido, as ações sempre fazem o que dizem, e nada mais muda o mundo. Essas são as
suposições do STRIPS.

```mermaid
flowchart LR
    W[(mundo)] -->|percepção| S["início<br/>os fatos que são verdadeiros"]
    G([objetivo]) --> P
    D["domínio<br/>o que as ações precisam, acrescentam e apagam"] --> P
    S --> P["planejador<br/>busca"]
    P -->|plano| V["validador"]
    V -->|ações, uma por uma| W
```

Um **estado** é um conjunto de fatos. Uma ação $a$ pode acontecer em um estado $s$ quando $\text{needs}(a) \subseteq s$, e leva a

$$
\text{result}(s, a) = (s \setminus \text{deletes}(a)) \cup \text{adds}(a)
$$

Tudo o que a ação não menciona fica como estava. A **instanciação** troca os parâmetros por objetos: com três blocos, os quatro esquemas do mundo dos blocos viram 24 ações.
Os fatos que nenhuma ação pode mudar, como quem cabe em qual veículo, são conferidos nessa hora e saem dos estados.

A **busca para a frente** começa no início e segue as ações. A busca em largura sempre dá um plano dos mais curtos, e os estados que ela visita crescem muito depressa. O **A\*** toma primeiro o estado com a
menor soma das ações feitas e das ações que faltam, a segunda delas estimada:

| Método | Estimativa das ações que faltam | O plano é sempre dos mais curtos? |
|---|---|---|
| `breadth-first` | nenhuma | sim |
| `goal-count` | os fatos do objetivo que faltam | só quando nenhuma ação pode dar mais de um deles |
| `goal-share` | o mesmo, dividido pelo máximo que uma ação pode dar, arredondado para cima | sim |
| `rounds` | as rodadas até o objetivo aparecer quando nada é apagado e tudo o que é possível acontece ao mesmo tempo | sim |
| `relaxed-plan` | as ações de um plano para o problema sem o que se apaga | não, embora tenha sido na maioria dos problemas daqui |

`plan` diz qual é o caso, no problema dado. A explicação completa está em [Planejamento](../notes/planning.pt-BR.md), com as demonstrações e as estimativas feitas à mão.

### Quantos estados cada método expande

```text
$ python -m strips compare worlds/blocks/turn-?.problem worlds/blocks/sussman.problem worlds/blocks/fridge.problem worlds/blocks/knot.problem worlds/delivery/lookout.problem worlds/sofa/film-night.problem
States expanded by each method

  problem     plan  breadth-first  goal-count  goal-share  rounds  relaxed-plan
  turn-3         6             13           6           6       7             6
  turn-4         8             47           9           9      13             8
  turn-5        10            184          15          15      25            10
  turn-6        12            806          27          27      53            12
  turn-7        14          3,854          53          53     131            14
  turn-8        16         20,078         105         105     382            16
  sussman        6             21          13          13      10            10
  fridge        12            115          60          60      43            17
  knot        none             22          22          22      22            22
  lookout       12            281         218         218     154            17
  film-night     2             11      (+1) 3           5       5        (+1) 3

  plan: the number of actions of the shortest plan found
  (+1): the method gave a plan with one action more than that
```

`turn-N` vira uma torre de N blocos de cabeça para baixo. Os planos têm 2N ações, porque todo bloco tem de ser movido, e cada bloco a mais multiplica o trabalho da busca em
largura, por 3,6 de três para quatro blocos e por 5,2 de sete para oito. O `relaxed-plan` expande os estados do seu plano e nenhum outro. Em `fridge`, dois dos três fatos do objetivo são verdadeiros no início e têm de ser desfeitos para chegar ao bolo, então
contar objetivos manda a busca para o lado errado, e ela ainda ganha, mas menos. `knot` pede dois blocos um em cima do outro: não há plano, e uma estimativa não ajuda a provar isso, porque
todo estado tem de ser visitado.

O próprio mundo dos blocos cresce mais depressa que qualquer um desses números: 22 estados com três blocos, 125 com quatro, 866 com cinco, 7057 com seis, e mais de cem milhões com dez. Os testes que visitam todos os
estados param em cinco blocos.

### Quando contar objetivos perde um plano mais curto

No mundo dos blocos uma ação torna verdadeiro no máximo um fato `on(x, y)`, então, com objetivos feitos desses fatos, a contagem nunca passa da distância, e o A* dá um plano dos mais curtos. Em
[worlds/sofa/](worlds/sofa/) uma viagem leva uma coisa, ou três na bandeja, e a bandeja está em uma prateleira alta:

```text
$ python -m strips plan worlds/sofa/film-night.problem --method goal-count
film-night: everything on the sofa before the film begins
  goal-count: 3 actions, 3 states expanded, 10 generated

    1. carry(popcorn)  carry popcorn to the sofa
    2. carry(guarana)  carry guarana to the sofa
    3. carry(blanket)  carry blanket to the sofa

  Checked without the planner: each action can happen, and the goal is there at the end.
  There may be a shorter plan: one action can give 3 facts of the goal, and the estimate counts 3.
$ python -m strips plan worlds/sofa/film-night.problem
film-night: everything on the sofa before the film begins
  breadth-first: 2 actions, 11 states expanded, 35 generated

    1. fetch-tray                             climb on a chair and get the tray
    2. carry-tray(popcorn, guarana, blanket)  carry popcorn, guarana and blanket on the tray

  Checked without the planner: each action can happen, and the goal is there at the end.
  No plan is shorter: this method never gives a longer one for this problem.
```

No início a contagem diz 3, e duas ações bastam. Buscar a bandeja não dá nenhum fato do objetivo, então o estado depois disso tem 1 ação feita e 3 por fazer, uma soma de 4. Levar as coisas uma por uma mantém a soma em 3 até o
fim, e o A* nunca olha para a bandeja. `measure` compara as estimativas com a distância verdadeira de cada estado:

```text
$ python -m strips measure worlds/sofa/film-night.problem
film-night: everything on the sofa before the film begins
  16 states, 16 of them with a way to the goal
  the farthest is 2 actions from it

  estimate      of the distance  too high  by up to  jumps
  goal-count              114 %         2         2      6
  goal-share               67 %         0         0      0
  rounds                   67 %         0         0      0
  relaxed-plan            114 %         2         2      6

  of the distance: all the estimates added, over all the true distances added
  too high: states whose estimate is above the true distance
  jumps: actions along which the estimate falls by more than one
```

O `relaxed-plan` comete o mesmo erro aqui, por outro motivo: ele procura os fatos do objetivo um por um, e o jeito mais barato de conseguir cada um é uma viagem.

### A anomalia de Sussman

Três blocos, e um objetivo com dois fatos. Cada um deles sozinho é fácil, e quem resolve um e depois o outro desfaz o primeiro:

```text
$ python -m strips in-turn worlds/blocks/sussman.problem
sussman: the Sussman anomaly, one fact of the goal at a time

  on(a, b), then on(b, c)
  for       actions
  on(a, b)        4  unstack(c, a); put-down(c); pick-up(a); stack(a, b)
  on(b, c)        4  unstack(a, b); put-down(a); pick-up(b); stack(b, c)  undoes on(a, b)
  on(a, b)        2  pick-up(a); stack(a, b)
  10 actions

  on(b, c), then on(a, b)
  for       actions
  on(b, c)        2  pick-up(b); stack(b, c)
  on(a, b)        6  unstack(b, c); put-down(b); unstack(c, a); put-down(c); pick-up(a); stack(a, b)  undoes on(b, c)
  on(b, c)        4  unstack(a, b); put-down(a); pick-up(b); stack(b, c)                              undoes on(a, b)
  on(a, b)        2  pick-up(a); stack(a, b)
  14 actions

  With the whole goal in view: 6 actions.
```

O plano de seis ações começa pelo primeiro objetivo, deixa-o pelo segundo, e volta. Gerald Sussman descreveu o problema em 1973, como um que o seu programa HACKER não conseguia resolver com o menor número de ações. Uma busca
no espaço de estados não tem dificuldade com ele, porque um estado ou tem os dois fatos ou não tem.

## Testes

`./run artificial-intelligence/strips-planner test` roda [tests/run-tests.sh](tests/run-tests.sh), que imprime uma linha por verificação com o que ela demonstra:

- `ruff format --check` e `ruff check`;
- [tests/test_planning.py](tests/test_planning.py): em todo estado de cinco problemas e de 150 sorteados, as ações instanciadas são as que os esquemas dão quando são tentados com toda escolha de objetos; os planos de todos os métodos passam pelo
  validador; os planos da busca em largura são tão curtos quanto o primeiro sucesso de uma busca que tenta toda sequência de ações, inclusive a partir de cada um dos 22 estados de três blocos; em 400 problemas sorteados os métodos que prometem um plano dos mais curtos o dão, e
  o `goal-count` é visto perdendo esse plano onde não o promete; as estimativas contra as distâncias verdadeiras, e à mão na anomalia de Sussman;
- [tests/test_language.py](tests/test_language.py): todo comando dos arquivos, e 33 tipos de erro, cada um com a sua linha e o seu conselho;
- [tests/test_view.py](tests/test_view.py): todo bloco está em todo desenho uma vez, e sobre o lugar certo;
- [tests/test_documents.py](tests/test_documents.py): as sessões e os números de estados deste README e do texto de conceitos, nos dois idiomas, são o que o programa imprime;
- execuções de ponta a ponta de todos os comandos, comparadas com [tests/expected/](tests/expected/), e a demonstração.

Uma falha imprime a diferença com o arquivo esperado, ou a saída do comando que falhou. `sh tests/run-tests.sh --record` reescreve os arquivos esperados.

Não há comparação com outro planejador, porque a imagem não tem nenhum. O validador e a busca que tenta toda sequência de ações ficam no lugar dele, e só compartilham com o planejador a leitura dos arquivos.

## Limitações

- STRIPS puro: sem tipos, sem precondições negativas ou condicionais, sem números, sem tempo e sem custos. Toda ação conta um.
- Os arquivos não são PDDL, a linguagem das competições de planejamento, embora as partes de um domínio e de um problema sejam as mesmas.
- A instanciação tenta os fatos de que cada ação precisa contra todos os que podem vir a ser verdadeiros, e guarda toda ação instanciada em uma lista que a busca percorre em cada estado. Ela não foi escrita para problemas com milhares de objetos.
- A busca guarda na memória todo estado que viu, e para em 200.000 expandidos, a não ser que `--limit` diga outra coisa. Nesse caso ela não sabe nada sobre um plano.
- Um beco sem saída, um estado do qual não se chega ao objetivo, é posto no fim da fila quando `rounds` ou `relaxed-plan` o percebe, e ainda é visitado se não sobrar mais nada.
- Os desenhos e a animação são só para domínios com `on(x, y)`, `on-table(x)` e `holding(x)`.
- O plano é executado às cegas: nada confere o mundo entre duas ações, e nada planeja de novo.

## Além do enunciado

- **Mais três estimativas**, e a medida de todas elas contra a distância verdadeira de cada estado: `compare` e `measure`.
- **Um validador de planos** escrito à parte do planejador, que também lê planos escritos à mão: `validate worlds/blocks/sussman.problem tests/problems/greedy.plan` diz qual ação não pode acontecer, e por quê.
- **Objetivos um de cada vez**, para ver do que trata a anomalia de Sussman: `in-turn`.
- **Mais dois domínios**: entregas, em que veículos com caminhos diferentes têm de se encontrar, e o sofá. `plan worlds/delivery/fair.problem --method relaxed-plan` encontra 28 ações depois de 843 estados, e
  a busca em largura precisa de 36.714.
- **Desenhos e uma animação** das torres: `plan --draw` e `animate`.

As regras do [sistema especialista](../expert-system/README.pt-BR.md) também têm condições e conclusões, e disparam até não aparecer nada novo. Isso é o problema sem o que se apaga, rodada por rodada. O que um planejador acrescenta é que as ações tiram fatos, então
a ordem delas importa, e é preciso escolher entre elas.

## Referências

- FIKES, R. E.; NILSSON, N. J. Strips: a new approach to the application of theorem proving to problem solving. Artificial Intelligence, 2(3-4), 189-208, 1971. DOI 10.1016/0004-3702(71)90010-5.
- SUSSMAN, G. J. A computer model of skill acquisition. American Elsevier, 1975. ISBN 978-0-444-00159-7.
- HOFFMANN, J.; NEBEL, B. The FF planning system: fast plan generation through heuristic search. Journal of Artificial Intelligence Research, 14, 253-302, 2001. DOI 10.1613/jair.855.
- RUSSELL, S.; NORVIG, P. Artificial intelligence: a modern approach. 3. ed. Prentice Hall, 2010. ISBN 978-0-13-604259-4.

Veja as [referências de inteligência artificial](../../docs/references/artificial-intelligence.md).
