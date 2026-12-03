[English](README.md) · **Português**

# Busca e jogos

Busca em largura, busca de custo uniforme e A* no tabuleiro do campo minado, e minimax com poda alfa-beta no
dominó: os dois jogos que este repositório já tinha. Dá para ver a Jurema, uma capivara com um alicate, desarmar um
campo pelo caminho mais barato, ver dois jogadores à mesa do dominó, ou sentar e jogar.

| | |
|---|---|
| Área | [Inteligência artificial](../README.pt-BR.md) |
| Linguagem e ferramentas | Python 3.10 ou mais novo, só com a biblioteca padrão; SciPy para uma comparação nos testes; ruff |
| Roda em | `python` |

Python foi escolhido porque os algoritmos ficam quase iguais ao pseudocódigo, e porque os estados dos dois jogos são
inteiros e tuplas pequenas que ele sabe usar como chave.

## O que pede

- Escrever um jogo como um problema de busca: estados, ações, teste de objetivo e custos dos passos.
- Implementar a busca em largura e o A* com pelo menos duas heurísticas, contando os estados que expandem.
- Mostrar se cada heurística é admissível.
- Implementar o minimax e a poda alfa-beta para um jogo de dois jogadores, com limite de profundidade e uma função de
  estimativa.
- Comparar o trabalho da busca em largura com o do A*, e o do minimax com e sem poda.
- Jogar ou resolver um jogo no terminal.

## Conteúdo

| Arquivo | O que contém |
|---|---|
| [searchgames/search.py](searchgames/search.py) | `breadth_first`, `a_star` e `uniform_cost` para qualquer problema, e `exact_costs` para os pequenos |
| [searchgames/minefield.py](searchgames/minefield.py) | os campos, o problema do sapador com dois modelos de custo e seis heurísticas |
| [searchgames/adversarial.py](searchgames/adversarial.py) | `minimax`, `alpha_beta` e `iterative_deepening` para qualquer jogo de dois jogadores |
| [searchgames/domino.py](searchgames/domino.py), [searchgames/evaluation.py](searchgames/evaluation.py) | as regras do dominó, quatro funções de estimativa e uma ordenação das jogadas |
| [searchgames/players.py](searchgames/players.py), [searchgames/tournament.py](searchgames/tournament.py) | o que um jogador pode ver, quatro jogadores e o torneio |
| [searchgames/view.py](searchgames/view.py), [searchgames/cli.py](searchgames/cli.py) | tabuleiros, tabelas, a animação e a linha de comando |
| [fields/](fields/) | dois campos em arquivos de texto |
| [tests/](tests/) | testes de unidade, as jogadas gravadas do programa em C e as execuções de ponta a ponta |
| [demo.sh](demo.sh) | a sessão roteirizada de `./run ... demo` |

## Como rodar

### Em um container

Na raiz do repositório (veja o [guia de execução](../../docs/running.pt-BR.md) para a primeira configuração):

```sh
./run artificial-intelligence/search-and-games test                  # formato, lint, testes de unidade e de ponta a ponta
./run artificial-intelligence/search-and-games run solve --animate   # ver o A* desarmar um campo
./run artificial-intelligence/search-and-games run play              # jogar dominó
./run artificial-intelligence/search-and-games demo                  # todos os comandos, sem entrada
./run artificial-intelligence/search-and-games shell                 # um shell em que python -m searchgames roda
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos. `./run <pasta> run` inicia
`python -m searchgames` e acrescenta os próprios argumentos.

### Nativamente

Nesta pasta, com Python 3.10 ou mais novo e nada mais. A comparação com o SciPy é pulada sem ele.

| Sistema | Requisitos | Rodar |
|---|---|---|
| Linux | `python3` | `python3 -m searchgames solve` |
| macOS | `python3` | `python3 -m searchgames solve` |
| Windows | Python de python.org ou `uv` | `py -m searchgames solve` |

`python3 -m unittest discover -s tests` roda os testes de unidade; `sh tests/run-tests.sh` roda tudo e também precisa
do ruff. Tudo foi conferido no container com Python 3.14. Os testes de unidade e o `match` também rodaram nativamente no
Windows com Python 3.12; nada foi rodado nativamente no Linux nem no macOS.

### Comandos

| Comando | O que faz |
|---|---|
| `solve` | desarma um campo e imprime o caminho, bomba por bomba, e o trabalho que deu; `--frames` imprime o tabuleiro depois de cada ação e `--animate` o redesenha |
| `compare` | roda todas as buscas nos mesmos campos: média de estados expandidos, custo médio e em quantos campos o caminho foi um dos mais baratos |
| `admissible` | compara cada heurística com o custo exato de todos os estados de campos pequenos |
| `play` | uma partida de dominó contra o computador; `hint` pede um conselho |
| `match` | dois jogadores jogam uma partida inteira, uma linha por vez, ou com `--frames` ou `--animate` |
| `think` | posições expandidas pelo minimax, pelo alfa-beta, pelo alfa-beta com ordenação e pelo aprofundamento iterativo |
| `tournament` | todos os pares de jogadores nas mesmas distribuições de peças, cada uma jogada dos dois lados |

| Opção | Significado | Padrão |
|---|---|---|
| `--seed N` | semente do campo ou da distribuição das peças | 1 |
| `--size N` | linhas do campo; o jogo tem 5, 7 e 9 | 7 (5 em `admissible`) |
| `--costs steps\|nerves` | toda ação custa 1, ou um movimento custa 1 mais as bombas ativas em volta da célula em que se entra | steps |
| `--algorithm bfs\|uniform\|astar`, `--heuristic`, `--weight` | `solve`: a busca, a sua heurística e o $w$ de $f = g + w h$ | astar, both, 1 |
| `--field ARQUIVO` | `solve`: lê um campo, com `S` para o início, `*` para uma bomba, `.` para uma célula segura e `#` para um comentário | sorteia um |
| `--boards N`, `--deals N` | quantos campos, ou quantas distribuições | depende do comando |
| `--against JOGADOR`, `--second` | `play`: o outro jogador, e deixá-lo começar | fair |
| `--depth N`, `--evaluation` | `think`: a maior profundidade e a função de estimativa | 8, mobility |
| `--no-color` | sem cores; a variável `NO_COLOR` faz o mesmo | cores em um terminal |

| Jogador | O que faz |
|---|---|
| `random` (Dazed Damião) | joga qualquer peça que caiba |
| `course` (Seu Clodoaldo) | escolhe como o jogador do computador de [domino-game](../../algorithms-and-data-structures/data-structures/domino-game/README.pt-BR.md) |
| `fair` (Dona Zuleide) | alfa-beta em 20 posições imaginadas que combinam com o que viu |
| `open` (Nosy Neide) | alfa-beta na posição real: vê as duas mãos e o monte |

`fair` e `open` aceitam uma estimativa e uma profundidade: `open:pips:6`, `fair:mobility:4`.

### Exemplo

```text
$ python -m searchgames solve --seed 4 --size 5
A 5x5 field with 5 bombs
    1 2 3 4 5
  1 @ . 1 2 *
  2 1 1 2 * 3
  3 * 1 2 * 2
  4 1 1 1 2 2
  5 . . . 1 *
  @ Jurema, * a live bomb, a number: the live bombs around the cell

The path found by A* with the heuristic 'both', cost model 'steps'
  bomb  actions                 cost  total  left
     1  down, disarm down          2      2     4
     2  right x2, disarm right     3      5     3
     3  right, disarm down         2      7     2
     4  right, disarm up           2      9     1
     5  down x2, disarm down       3     12     0

  12 actions, cost 12
  18 states expanded, 64 generated, at most 30 in the frontier
```

```text
$ python -m searchgames play --seed 2
...
  [0|0][0|6]
  the other hand: 11, the pile: 9
  your hand: [0|3] [0|4] [2|4] [2|6] [3|5] [4|6]
your piece> 4 6
  Dona Zuleide (fair) plays [4|4].
```

Como pacote, com qualquer outro problema ou jogo:

```python
from searchgames.adversarial import alpha_beta
from searchgames.search import a_star

# Um problema tem start, is_goal(state) e successors(state).
result = a_star(problem, heuristic)

# Uma posição tem turn, moves(), play(move), is_over() e result(player).
choice = alpha_beta(position, depth, evaluate)
```

## Que jogo virou que problema

**A busca usa o campo minado.** Jogar campo minado é um problema de informação incompleta: a pergunta é onde pode haver
uma bomba, todo clique custa o mesmo e não há caminho. Por isso o trabalho fica com o tabuleiro do
[jogo deste repositório](../../computer-organization/mips/README.pt-BR.md), com os seus tamanhos, o seu jeito de pôr as
bombas e os seus números, e faz outra pergunta sobre ele, em que custos e heurísticas têm sentido: **as bombas são conhecidas; qual é
o jeito mais barato de desarmar todas?**

| Parte | Definição |
|---|---|
| Estado | a célula do sapador e o conjunto das bombas ativas: no máximo $n^2 \cdot 2^b$ estados |
| Ações | mover-se para cima, para baixo, para a esquerda ou para a direita até uma célula sem bomba ativa; desarmar uma bomba ativa em um desses lados |
| Objetivo | nenhuma bomba ativa |
| Custo | 1 por ação (`steps`), ou, para um movimento, 1 mais as bombas ativas em volta da célula em que se entra (`nerves`) |

Como no jogo, um campo de $n$ linhas tem $n$ sorteios de célula, e uma célula sorteada duas vezes tem uma bomba só. A célula
de cima à esquerda, em que o sapador começa, fica livre, o que o jogo não faz.

**O jogo de dois jogadores é o dominó**, com as regras de
[domino-game](../../algorithms-and-data-structures/data-structures/domino-game/README.pt-BR.md): 28 peças, sete para cada
jogador, uma peça entra em uma ponta com que combina, quem não tem peça que caiba compra até ter e passa quando o monte está
vazio, e ganha a menor mão, em número de peças. Dois detalhes vêm do código dele: uma peça que cabe nas duas pontas entra na
da direita, e mãos iguais são empate. Três coisas são diferentes:

- quem pode jogar tem de jogar (o programa também deixa a pessoa comprar ou passar);
- o jogo acaba assim que a última peça de uma mão é jogada, e não quando o monte termina: o README daquele trabalho
  lista os dois pontos como limitações do programa;
- a ordem do monte é fixada na distribuição das peças.

**O minimax vê as peças escondidas.** Ele precisa de uma posição inteira, então `open` busca com as duas mãos e o monte
abertos, o que ninguém à mesa poderia fazer. Ele é o assunto de `think` e o jogador mais forte, e não é um adversário justo. O
jogador que segue as regras da mesa é `fair`, descrito abaixo.

## Conceitos

**O que é contado.** Um estado é *expandido* quando sai da fronteira, não é um objetivo, e os seus sucessores são calculados.
Todas as buscas testam o objetivo quando o estado sai da fronteira. No minimax e no alfa-beta uma posição é expandida quando os
seus sucessores são calculados; partidas terminadas e posições no limite de profundidade não são. Assim os números de todos
os algoritmos significam a mesma coisa.

O **A\*** tira o estado com o menor $f = g + h$: o custo até ali mais uma estimativa do resto. Com $h = 0$ ele é a busca de
custo uniforme. Se $h$ nunca superestima (é admissível), o caminho é um dos mais baratos.

**As heurísticas.** Seja $L$ o conjunto das bombas ativas, $p$ a célula do sapador e $d$ a distância de Manhattan. Cada bomba
exige uma ação só dela, de custo 1. Um movimento muda uma distância em no máximo 1 e custa no mínimo 1, e as bombas são
desarmadas da distância 1.

| Nome | $h(p, L)$, e 0 sem bombas ativas | Admissível? |
|---|---|---|
| `zero` | 0 | sim: os custos não são negativos |
| `count` | $\lvert L\rvert$ | sim: uma ação por bomba |
| `farthest` | $\lvert L\rvert + \max_{x \in L} (d(p, x) - 1)$ | sim: o sapador tem de chegar ao lado da bomba mais distante, além de desarmar todas |
| `tree` | $\lvert L\rvert + \min_{x \in L} (d(p, x) - 1) + \mathrm{MST}(L)$, com $\max(0, d(x, y) - 2)$ entre as bombas | sim: uma caminhada de bomba em bomba é uma árvore geradora das bombas, e pesa no mínimo o mesmo que a árvore mínima |
| `both` | $\max(\text{farthest}, \text{tree})$ | sim: o maior de dois números que nunca passam do custo exato |
| `sum` | $\lvert L\rvert + \sum_{x \in L} (d(p, x) - 1)$ | **não**: conta a caminhada até cada bomba a partir da mesma célula |

Em `fields/lettuce-patch.txt`, `sum` é 5 no início e o custo exato é 4; o A* com ela devolve um caminho de custo 5. As cinco
primeiras também são consistentes, então o A* nunca expande um estado duas vezes com elas. O argumento inteiro está no
[texto sobre busca heurística](../notes/heuristic-search.pt-BR.md), e os testes conferem as duas propriedades em todos os
estados de 36 campos pequenos.

O **minimax** dá a uma posição o valor que ela tem quando os dois jogam o melhor possível. O **alfa-beta** acha o mesmo valor e
pula as jogadas que não podem mudá-lo. O limite de profundidade para a busca antes do fim, e uma **função de estimativa** dá
ali um palpite do valor: `pieces`, `pips`, `mobility` ou `zero`.

A explicação completa está em [Busca heurística](../notes/heuristic-search.pt-BR.md) e em
[Jogos](../notes/game-playing.pt-BR.md).

## Resultados

Média de estados expandidos em 100 campos de cada tamanho, sementes 1 a 100
(`python -m searchgames compare --size N --boards 100`):

| Busca | 5x5 | 7x7 | 9x9 | Caminho mais barato no 7x7 |
|---|---|---|---|---|
| em largura, e custo uniforme | 346,9 | 3274,0 | 24387,9 | 100 de 100 |
| A*, `count` | 144,6 | 1439,1 | 11636,8 | 100 de 100 |
| A*, `farthest` | 24,6 | 161,2 | 1000,6 | 100 de 100 |
| A*, `tree` | 36,1 | 189,4 | 699,1 | 100 de 100 |
| A*, `both` | 18,5 | 96,1 | 425,0 | 100 de 100 |
| A*, `sum` (não admissível) | 14,9 | 45,2 | 120,8 | 4 de 100 |

Com `--costs nerves` no 7x7, a busca em largura acha um caminho mais barato em 15 dos 100 campos, porque o caminho com menos
ações nem sempre é o mais barato. O custo uniforme expande 2834,4 estados e o A* com `both`, 364,4.

Média de posições expandidas em 100 posições de dominó, 50 delas na primeira jogada de uma partida
(`python -m searchgames think --depth 10 --deals 50`). Os quatro valores foram iguais em todas as posições:

| Profundidade | Minimax | Alfa-beta | Com ordenação | Aprofundamento iterativo |
|---|---|---|---|---|
| 4 | 50,1 | 31,1 | 22,5 | 40,5 |
| 6 | 284,6 | 106,6 | 55,6 | 129,6 |
| 8 | 1180,6 | 287,1 | 118,9 | 315,8 |
| 10 | 3508,8 | 605,5 | 197,8 | 638,0 |

O aprofundamento iterativo soma as suas passadas, e no dominó, em que a maioria das posições tem uma ou duas jogadas, elas
custam mais do que a ordem melhor economiza.

## Testes

`./run artificial-intelligence/search-and-games test` roda [tests/run-tests.sh](tests/run-tests.sh), que imprime uma linha
por verificação com o que ela demonstra:

- `ruff format --check` e `ruff check`;
- [tests/test_search.py](tests/test_search.py): grafos resolvidos à mão; o custo exato de todos os estados de 36 campos
  pequenos, com os dois modelos de custo, contra todas as heurísticas, e a consistência em todas as ações; o A* com o custo da
  busca em largura quando toda ação custa 1, e com o do custo uniforme nos outros casos; o Dijkstra do SciPy nos mesmos grafos;
- [tests/test_adversarial.py](tests/test_adversarial.py): árvores resolvidas à mão; as 549.946 posições do jogo da velha; 381
  posições de dominó em que o alfa-beta, sem ordem, com uma boa e com uma ruim, dá o valor do minimax em cada uma das quatro
  estimativas, e em que a jogada escolhida tem esse valor;
- [tests/test_domino.py](tests/test_domino.py) e [tests/test_players.py](tests/test_players.py): as regras, uma de cada vez; o
  que cada jogador pode saber, que tem de ser verdade em todas as partidas sorteadas; e 600 posições gravadas do programa em
  C, em que as regras mudam as pontas do mesmo jeito e `course` escolhe a mesma peça;
- execuções de ponta a ponta de todos os comandos, comparadas com [tests/expected/](tests/expected/), e a demonstração.

Uma falha imprime a diferença para o arquivo esperado, ou a saída do comando que falhou.
`sh tests/run-tests.sh --record` reescreve os arquivos esperados.

As posições de [tests/reference/course_moves.txt](tests/reference/course_moves.txt) vêm de
[course_moves.c](tests/reference/course_moves.c), que chama as funções do jogo de dominó sem mudá-las. Para gravá-las de novo,
em `./run algorithms-and-data-structures/data-structures shell`:

```sh
reference=/work/artificial-intelligence/search-and-games/tests/reference
mkdir -p build
gcc -std=c11 -Idomino-game $reference/course_moves.c domino-game/domino.c domino-game/piece_list.c -o build/course_moves
build/course_moves > $reference/course_moves.txt
```

## Limitações

- O sapador sabe onde estão as bombas. O trabalho não joga campo minado nem raciocina sobre células escondidas.
- O número de estados dobra a cada bomba. `solve` aceita campos de até 20 linhas, mas com bombas em anel, como em
  `fields/piggy-bank.txt`, o A* já expande 86.487 estados para 15 bombas. Nada limita a memória de uma busca.
- As heurísticas ignoram o custo a mais do modelo `nerves`, então são mais fracas nele.
- `open`, e portanto `think`, vê as mãos e o monte. Os seus valores são os de um jogo com as peças abertas.
- `fair` imagina as peças escondidas de maneira uniforme. Ele não se pergunta por que o outro jogador escolheu uma peça, joga
  em cada posição imaginada como se tudo estivesse à vista e nunca esconde o que tem.
- Uma peça que cabe nas duas pontas entra sempre na da direita, como no programa em C; a maioria das regras de dominó deixa
  o jogador escolher.
- `course` percorre a mão em uma ordem fixa, e o programa em C na ordem em que as peças foram compradas, então os dois podem
  escolher diferente quando duas peças são igualmente boas.
- Não há tabela de transposição, então uma posição alcançada por duas ordens de jogadas é buscada duas vezes.
- Os resultados acima são de um conjunto de sementes. As frações do torneio mudam alguns pontos com outras distribuições.

## Além do enunciado

- **Um jogador que não espia**: `fair` sorteia 20 posições que combinam com as peças que viu, com o tamanho da outra mão e com
  os números que o outro jogador não tinha ao comprar ou passar, busca em cada uma com alfa-beta e joga a peça com o melhor
  total. Experimente `python -m searchgames play`.
- **O jogador do jogo em C**, como adversário, conferido com o original: `python -m searchgames play --against course`.
- **Um torneio** em que cada distribuição é jogada dos dois lados, o que tira da comparação a sorte das peças. Em 200
  distribuições por par (`python -m searchgames tournament --deals 200`), `open` fica com 76,6 % das suas partidas, com um
  empate contando como meia vitória, `fair` com 56,4 %, `course` com 40,3 % e `random` com 26,7 %. `fair` vence `course` por
  247,5 a 152,5.
- **Um torneio entre funções de estimativa**: `python -m searchgames tournament open:pieces open:pips open:mobility open:zero
  --deals 200` dá 55,2 % a `mobility`, 50,3 % a `pips`, 48,1 % a `pieces` e 46,4 % a `zero`. Na profundidade 8 a estimativa
  importa pouco quando todas as peças estão à vista.
- **Aprofundamento iterativo com ordenação das jogadas**, que tenta primeiro a linha da última passada e para quando o jogo está
  resolvido.
- **Custo uniforme, A\* ponderado e um segundo modelo de custo**: `python -m searchgames solve --costs nerves --weight 3` diz a
  que distância do mais barato o seu caminho pode estar.
- **O custo exato de todos os estados** de campos pequenos, calculado de trás para a frente a partir dos objetivos, para ver o
  quanto cada heurística se aproxima: `python -m searchgames admissible`.
- **Uma animação** no terminal: `--animate` em `solve` e em `match`, com `--delay` em segundos.

A busca em largura e o A* deste trabalho também encontram os planos do [planejador STRIPS](../strips-planner/README.pt-BR.md).

## Referências

- RUSSELL, S.; NORVIG, P. Artificial intelligence: a modern approach. 3. ed. Prentice Hall, 2010.
- LUGER, G. F. Artificial intelligence: structures and strategies for complex problem solving. 6. ed. Addison-Wesley, 2008.
- COPPIN, B. Inteligência artificial. LTC, 2010.
- HART, P. E.; NILSSON, N. J.; RAPHAEL, B. A formal basis for the heuristic determination of minimum cost paths. IEEE Transactions on Systems Science and Cybernetics, 4(2), 100-107, 1968. DOI 10.1109/TSSC.1968.300136.
- KNUTH, D. E.; MOORE, R. W. An analysis of alpha-beta pruning. Artificial Intelligence, 6(4), 293-326, 1975. DOI 10.1016/0004-3702(75)90019-3.
- FRANK, I.; BASIN, D. Search in games with incomplete information: a case study using Bridge card play. Artificial Intelligence, 100(1-2), 87-123, 1998. DOI 10.1016/S0004-3702(97)00082-9.

Veja as [referências de inteligência artificial](../../docs/references/artificial-intelligence.md).
