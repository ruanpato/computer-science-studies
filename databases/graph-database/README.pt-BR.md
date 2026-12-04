[English](README.md) · **Português**

# Algoritmos de grafos num banco de grafos

Os arquivos de grafos dos programas em C++ deste repositório, carregados no [Neo4j](https://neo4j.com/docs/), um banco cujas
linhas são nós e relacionamentos. Consultas na linguagem dele, Cypher, acham caminhos mínimos, componentes conexos e os
vértices mais centrais, e um programa compara cada resposta com a dos programas em C++. O trabalho mostra quais dessas
perguntas o banco responde sozinho, quais pedem um algoritmo escrito em Cypher, e quanto custa cada uma.

| | |
|---|---|
| Área | [Bancos de dados](../README.pt-BR.md) |
| Linguagem e ferramentas | Cypher 25, Python 3 com a biblioteca padrão, Make |
| Roda em | `c-cpp`, com o serviço `neo4j` |

## O que pede

Pôr os grafos da área de grafos num banco de grafos e perguntar lá o que os programas daquela área calculam.

- **Carregar** os arquivos de grafos como nós e relacionamentos, num Neo4j que um comando sobe.
- **Consultas em Cypher** para caminhos mínimos, componentes conexos e uma medida de centralidade.
- **Uma comparação** com os programas em C++ nos mesmos grafos, que falha quando um custo ou um componente é diferente.
- **O que o banco faz** em cada consulta, ao lado do algoritmo que faz o mesmo.

## Como rodar

### Num contêiner

Na raiz do repositório (veja o [guia de execução](../../docs/running.pt-BR.md) para a primeira vez). O primeiro comando sobe
o Neo4j, o que leva cerca de meio minuto, e ele continua de pé para os seguintes.

```sh
./run databases/graph-database test     # compila os programas em C++ e roda os testes
./run databases/graph-database demo     # passa uma sessão roteirizada, sem entrada
./run databases/graph-database run      # a ajuda do programa
./run databases/graph-database run compare
./run databases/graph-database shell    # abre um shell na mesma imagem
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos. Os nomes dos arquivos partem da pasta do trabalho, que é
onde o programa roda.

### Carregar, consultar e remover

```sh
./run databases/graph-database run load ../../algorithms-and-data-structures/graphs/shortest-paths/graphs/bread-round.graph
./run databases/graph-database run path ../../algorithms-and-data-structures/graphs/shortest-paths/graphs/bread-round.graph Bakery --cypher
docker compose --profile neo4j exec neo4j cypher-shell -u neo4j -p study-local-only "MATCH (v:BreadRound) RETURN v"
./run databases/graph-database run remove --all
```

O primeiro comando dá ao grafo o rótulo `BreadRound`, tirado do nome do arquivo. O terceiro abre o shell do Neo4j nele, e sem
a consulta entre aspas fica à espera da sua. O último tira o que este programa carregou, e nada mais. Com o Podman, escreva
`podman` no lugar de `docker`.

Os dados ficam num volume quando o Neo4j para. Para pará-lo, para remover o contêiner e para remover também os dados:

```sh
docker compose --profile neo4j stop neo4j
docker compose --profile neo4j rm --force neo4j
docker volume rm computer-science-studies_neo4j-data
```

`./run --stop-services` e `./run --reset-services` fazem o mesmo com todos os serviços do repositório. O usuário e a senha
são os locais e descartáveis do [compose.yaml](../../compose.yaml).

### Nativamente

É preciso um servidor Neo4j (o 2026.10.2 Community foi testado) cuja porta HTTP, a 7474, responda nesta máquina, e o
endereço, o usuário e a senha dele em `NEO4J_URL`, `NEO4J_USER` e `NEO4J_PASSWORD`. Em `databases/graph-database`:

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | `gcc`, `g++`, `make` e Python 3.10 ou mais novo, do gerenciador de pacotes | `make && NEO4J_URL=http://localhost:7474 python3 -m graphdb compare` |
| macOS | Xcode Command Line Tools (`xcode-select --install`) e Python 3.10 ou mais novo | o mesmo |
| Windows | WSL, com os requisitos do Linux | o mesmo |

Esses comandos foram conferidos no Linux, dentro do contêiner e com o servidor do serviço, e não no macOS, no Windows nem com
um servidor instalado. O `make` compila os programas de
[shortest-paths](../../algorithms-and-data-structures/graphs/shortest-paths/README.pt-BR.md) e
[flow-and-colouring](../../algorithms-and-data-structures/graphs/flow-and-colouring/README.pt-BR.md), então precisa do
repositório inteiro e não só desta pasta.

### Comandos

| Comando | O que faz |
|---|---|
| `load <arquivo> ...` | põe grafos no banco, cada um no lugar do que tiver o mesmo rótulo |
| `list` | os grafos que estão lá |
| `remove <arquivo> ...`, `remove --all` | tira grafos |
| `path <arquivo> <de> [<para>]` | o caminho com menos arestas e o de menor custo, ou os custos de um vértice a todos os que ele alcança |
| `components <arquivo>` | os componentes conexos |
| `closeness <arquivo>` | os vértices, do mais ao menos central |
| `compare [<arquivo> ...]` | todas as perguntas ao banco e aos programas em C++; sem arquivos, em doze grafos da área de grafos |
| `times [<vértices> ...]` | quanto tempo levam as consultas e o programa em C++ em grafos aleatórios |

- `path`, `components` e `closeness` precisam do grafo carregado. `--cypher` mostra a consulta antes da resposta, e `--plan`
  os operadores que o banco escolheu para ela.
- `compare` e `times` carregam grafos com rótulos próprios e os removem no fim, então não mexem nos que você carregou.
- `--prefix <palavra>` põe uma palavra na frente do rótulo, para ter duas cópias de um grafo.
- `--no-color` e a variável `NO_COLOR` desligam as cores do terminal.

O programa termina com 0 quando há resposta, com 1 quando não há, porque não existe caminho ou os dois lados diferem, e com 2
quando o comando, o arquivo ou o banco está errado.

### Exemplo

```text
$ ./run databases/graph-database run load ../../algorithms-and-data-structures/graphs/shortest-paths/graphs/bread-round.graph
BreadRound: 8 vertices and 12 edges, undirected
$ ./run databases/graph-database run path ../../algorithms-and-data-structures/graphs/shortest-paths/graphs/bread-round.graph Bakery
  to           fewest edges  lowest cost  its last edge
  Bakery                  0            0  -
  Square                  1            3  Bridge -> Square
  Bridge                  1            2  Bakery -> Bridge
  Mill                    2            9  Square -> Mill
  Castle                  2            8  Square -> Castle
  Swamp                   3           10  Castle -> Swamp
  Dragon-Cave             3           13  Swamp -> Dragon-Cave
$ ./run databases/graph-database run compare
  graph             vertices  edges  fewest edges  costs  every path  components  closeness  colouring  flow
  bread-round              8     12  same          same   same        same        same       -          -
  dragon-tea              12     11  same          same   -           same        same       same       same
  goblin-market            7      7  same          same   -           same        same       same       -
  permit-office            5      5  same          same   same        same        same       same       same
  wizard-errands           5      7  same          same   same        same        same       same       -
  kingdoms                 8     12  same          same   same        same        same       same       -
  masked-ball              8     12  same          same   same        same        same       same       -
  quest-board             15     14  same          same   -           same        same       same       -
  soup-pipes               7     13  same          same   same        same        same       -          same
  wizard-camp              7     10  same          same   same        same        same       same       -
  two-components           5      4  same          same   same        same        same       same       -
  case_0_adjacency         7     11  same          same   same        same        same       same       -

The database and the C++ programs give the same answers. A - is a question that the graph does not have.
```

## O grafo no banco

Cada vértice é um nó com dois rótulos: `StudyGraph`, que marca o que este programa cria, e o do seu grafo. Cada aresta é um
relacionamento do tipo `EDGE`. As três estradas entre a padaria (Bakery), a praça (Square) e a ponte (Bridge) da
[volta do pão](../../algorithms-and-data-structures/graphs/shortest-paths/graphs/bread-round.graph), em desenho e em Cypher:

```mermaid
graph LR
    Bakery((Bakery)) -- "EDGE, weight: 4" --> Square((Square))
    Bakery -- "EDGE, weight: 2" --> Bridge((Bridge))
    Bridge -- "EDGE, weight: 1" --> Square
```

```cypher
CREATE (bakery:StudyGraph:BreadRound {number: 0, name: 'Bakery'}),
       (square:StudyGraph:BreadRound {number: 1, name: 'Square'}),
       (bridge:StudyGraph:BreadRound {number: 2, name: 'Bridge'}),
       (bakery)-[:EDGE {number: 0, weight: 4}]->(square),
       (bakery)-[:EDGE {number: 1, weight: 2}]->(bridge),
       (bridge)-[:EDGE {number: 2, weight: 1}]->(square)
```

O programa manda os vértices e as arestas como parâmetros de dois comandos,
[load-vertices.cypher](queries/load-vertices.cypher) e [load-edges.cypher](queries/load-edges.cypher). Antes deles ele cria
uma restrição, a de que dois vértices de um grafo não têm o mesmo nome, e o índice que vem com a restrição acha as pontas de
cada aresta. Quem lê os arquivos é o programa em C++, com `shortest_paths convert`, então as listas de arestas e as matrizes
funcionam, e não há um segundo leitor que precise concordar com o primeiro.

**Direções.** Um relacionamento sempre tem uma direção, e um padrão pode ignorá-la. Um grafo não direcionado tem um
relacionamento por aresta, na direção do arquivo, e as consultas dele não têm pontas de seta: `-[:EDGE]-` onde um grafo
direcionado tem `-[:EDGE]->`.

**Um banco para tudo.** O Neo4j Community tem um único banco além do de sistema. O rótulo de cada grafo mantém os grafos
separados, e o programa se recusa a carregar por cima de nós que ele não criou.

## As consultas e os seus algoritmos

Os arquivos de [queries/](queries/) estão escritos para um grafo direcionado com o rótulo `Graph`; o programa põe o rótulo do
grafo e, quando ele não é direcionado, tira as pontas de seta. $V$ é o número de vértices e $E$ o de arestas.

| Pergunta | Consulta | O algoritmo em C++ | O que o banco faz do lado dele |
|---|---|---|---|
| o menor número de arestas | [fewest-edges](queries/fewest-edges.cypher), [one-path](queries/one-path.cypher) | Dijkstra ou Floyd-Warshall, com todos os pesos iguais a 1 | uma busca em largura, sozinho: `ANY SHORTEST` a pede |
| o menor custo | [cheapest-by-rounds](queries/cheapest-by-rounds.cypher) | [Bellman-Ford](../../algorithms-and-data-structures/graphs/shortest-paths/src/shortest_paths.h) | o que a consulta diz: ele não tem busca por custo, então as rodadas estão na consulta |
| o menor custo | [cheapest-by-trying](queries/cheapest-by-trying.cypher) | nenhum | percorre todo caminho que não repete vértice |
| os componentes | [components](queries/components.cypher) | os pares com caminho, pelo Floyd-Warshall | uma busca em largura a partir de cada vértice |
| quão central é um vértice | [closeness](queries/closeness.cypher) | a soma a partir dos custos do Floyd-Warshall, com todos os pesos iguais a 1 | uma busca em largura a partir de cada vértice, e uma soma |
| é uma coloração? | [same-colour](queries/same-colour.cypher) | quem acha é o [DSATUR](../../algorithms-and-data-structures/graphs/flow-and-colouring/src/colouring.h) | olha cada aresta uma vez |
| é um fluxo máximo? | [wrong-flow](queries/wrong-flow.cypher), [augmenting-path](queries/augmenting-path.cypher) | quem acha é o [Edmonds-Karp](../../algorithms-and-data-structures/graphs/flow-and-colouring/src/maximum_flow.h) | somas em volta de cada vértice, e uma busca em largura |

### O menor número de arestas

```cypher
MATCH path = ANY SHORTEST (start:Graph)-[:EDGE]->*(end:Graph)
WHERE start.name IN $from
RETURN start.name AS from, end.name AS to, length(path) AS edges
```

`->*` é um caminho de qualquer comprimento, zero também, e `ANY SHORTEST` fica com um dos que têm menos relacionamentos para
cada par de pontas. O plano tem um operador para isso, `ShortestPath` ou um dos dois `StatefulShortestPath`, que o planejador
escolhe pelo número de pares de pontas que espera. Todos vão em largura, então esta é a
[busca da área de grafos](../../algorithms-and-data-structures/notes/graphs.pt-BR.md#busca-em-largura) e não fica dando
voltas nos ciclos. Quando vários caminhos têm o mesmo comprimento, o manual diz que qualquer um deles pode vir, então a
comparação olha o comprimento e não o caminho.

Os pesos não contam. Da padaria à praça a consulta dá a estrada de 4 minutos, e pela ponte são 3.

### O menor custo

O Cypher não tem busca pela soma de uma propriedade; o manual manda os caminhos com peso para a biblioteca Graph Data
Science, que a imagem do serviço não tem. Duas consultas fazem isso sem a biblioteca.

**Tentando todos os caminhos.** `MATCH ACYCLIC` percorre os caminhos que não repetem vértice, e a consulta fica com a menor
soma. É curta e sempre termina, mas com todos os vértices ao lado uns dos outros há mais de $(V - 2)!$ caminhos entre dois
deles. O `compare` a usa até 8 vértices. Quando há um ciclo negativo, ela até responde outra pergunta: o caminho mais barato
que não repete vértice, que os programas em C++ não procuram.

**Em rodadas.** A consulta guarda um custo em cada vértice, e a rodada $r$ segue as arestas dos vértices cujo custo baixou na
rodada $r - 1$:

```cypher
UNWIND range(1, vertices) AS round
WITH round
ORDER BY round
CALL (round) {
  MATCH (u:Graph {round: round - 1})-[e:EDGE]->(v:Graph)
  WITH v, u, e, u.cost + e.weight AS cost
  ORDER BY cost, e.number
  WITH v, collect({cost: cost, from: u.name, weight: e.weight})[0] AS best
  WHERE v.cost IS NULL OR best.cost < v.cost
  SET v.cost = best.cost, v.from = best.from, v.weight = best.weight, v.round = round
}
```

Funciona porque cada execução de uma subconsulta `CALL` vê o que a anterior escreveu, e o `ORDER BY` põe as execuções em
ordem. É o algoritmo de Bellman-Ford com uma lista dos vértices que mudaram. Depois da rodada $V - 1$ nada pode baixar, a não
ser que haja um ciclo negativo, então o que baixa na rodada $V$, e tudo o que se alcança dali, não tem menor custo. As
últimas linhas do arquivo removem as quatro propriedades no mesmo comando, então o grafo termina como estava, também quando o
comando falha, porque aí nada dele fica.

Procurar os vértices de uma rodada percorre todos os nós com o rótulo, então as $V$ rodadas custam $\Theta(V^2)$ mesmo quando
os custos estão prontos depois de três.

### Os componentes

Cada vértice alcança, por arestas em qualquer direção, exatamente os vértices do seu componente. A consulta busca a partir de
cada um e toma o primeiro vértice que ele alcança como nome do componente. É uma busca inteira por vértice, $O(V (V + E))$ no
total, onde uma busca por componente seria $O(V + E)$: uma consulta pergunta o mesmo a todo vértice, e não sabe que outro
acabou de passar por ali. Num grafo direcionado são os componentes fracamente conexos.

### A centralidade

A proximidade (closeness) de um vértice é alta quando os outros estão a poucas arestas dele. Esta é a **proximidade
harmônica** (Boldi e Vigna, 2014), em que todo vértice que não alcança $v$ não soma nada, então ela também serve para grafos
com vários componentes:

$$
H(v) = \sum_{w \neq v} \frac{1}{d(w, v)}
$$

Aqui $d(w, v)$ é o número de arestas do caminho mínimo de $w$ a $v$. Os programas em C++ não têm centralidade. O outro lado
da comparação é a soma, em Python, das distâncias que `shortest_paths matrix` acha quando toda aresta pesa 1.

### Conferir o que é difícil de achar

Não há aqui uma consulta para uma coloração com poucas cores nem para um fluxo máximo, mas conferir um deles leva poucas
linhas. O programa em C++ acha a resposta, e ela vai para a consulta como parâmetro. Uma coloração está certa quando nenhuma
aresta tem a mesma cor nas duas pontas. Um fluxo está certo quando nada fica pelo caminho e nenhuma aresta leva mais do que a
sua capacidade, e é o máximo quando nenhum caminho tem espaço para mais, o teorema de Ford e Fulkerson num padrão:

```cypher
MATCH path = ANY SHORTEST
  (source:Graph {name: $source})
  ((u:Graph)-[e:EDGE]-(v:Graph)
    WHERE (startNode(e) = u AND $flow[e.number] < e.weight) OR (endNode(e) = u AND $flow[e.number] > 0))+
  (sink:Graph {name: $sink})
RETURN [vertex IN nodes(path) | vertex.name] AS vertices
```

A explicação completa está em [Bancos de grafos](../notes/graph-databases.pt-BR.md), que segue as consultas à mão nos grafos
de exemplo e as compara com SQL. Os algoritmos estão em
[Caminhos mínimos e ordenação topológica](../../algorithms-and-data-structures/notes/shortest-paths.pt-BR.md),
[Fluxo máximo](../../algorithms-and-data-structures/notes/maximum-flow.pt-BR.md) e
[Coloração de grafos](../../algorithms-and-data-structures/notes/graph-colouring.pt-BR.md).

## Testes

O `make test` roda três coisas no serviço, com rótulos que começam com `Test`, `Session` e `Demo`:

- **Os testes de unidade**, em [tests/test_graphdb.py](tests/test_graphdb.py).
  - 36 grafos aleatórios de até 9 vértices, com laços, arestas paralelas, vários componentes, pesos negativos e ciclos
    negativos, têm as mesmas respostas no banco e nos programas em C++, em todas as perguntas da tabela.
  - Um peso, uma aresta e um componente mudados no banco, uma coloração errada, e fluxos errados ou pequenos demais são todos
    achados, então "same" quer dizer que algo foi comparado.
  - Carregar e remover deixam o banco com os nós, relacionamentos e restrições que ele tinha, também depois de um erro, e os
    nós de outra pessoa ficam.
  - Custos até o limite dos programas em C++, e um além do que o banco consegue somar.
- **As sessões gravadas**, em [tests/sessions/](tests/sessions/). Cada arquivo diz na primeira linha o que demonstra, e
  depois tem os argumentos, o que o programa imprime e como ele termina. `make record` as escreve de novo.
- **A demonstração**, em que cada passo confere como o programa termina e um pedaço do que ele imprime.

```sh
./run databases/graph-database test
```

Os fontes em Python seguem o `ruff format` e o `ruff check`, com as configurações do [ruff.toml](ruff.toml). O `ruff` está na
imagem `python` e não na `c-cpp`, então o `test` não o roda.

## Limitações

- Nada aqui é para um grafo grande: as consultas de componentes e de proximidade buscam a partir de todo vértice, e as
  rodadas percorrem todos os vértices a cada vez. A biblioteca Graph Data Science, que não está na imagem, tem esses
  algoritmos e trabalha numa cópia do grafo em memória.
- A consulta em rodadas escreve nos vértices enquanto roda. Duas ao mesmo tempo no mesmo grafo misturariam os custos.
- Um ciclo negativo com pesos perto do limite dos arquivos pode levar um custo além de 64 bits. O Neo4j então para com o erro
  `long overflow`, e o grafo fica como estava; o programa em C++ tem resposta nesse caso.
- O `compare` tira os componentes dos custos entre todos os pares, porque nenhum programa em C++ da área imprime componentes.
- Remover um grafo remove os nós, os relacionamentos e a restrição dele. O Neo4j continua a listar em `db.propertyKeys()` os
  nomes das propriedades que já viu.
- O servidor precisa responder em HTTP: o programa não fala Bolt, o protocolo dos drivers oficiais.
- Duas cópias dos testes ao mesmo tempo, no mesmo servidor, atrapalham uma à outra.

## Além do enunciado

- **Conferir colorações e fluxos em Cypher:** as duas últimas colunas do `compare`, e as consultas `same-colour`,
  `wrong-flow` e `augmenting-path`.
- **A consulta e o plano dela antes de cada resposta:** `--cypher` e `--plan`, por exemplo
  `./run databases/graph-database run closeness <arquivo> --plan`.
- **Uma comparação de tempos:** `./run databases/graph-database run times`. De um vértice a todos os outros, em grafos
  direcionados aleatórios com três arestas por vértice, em milissegundos, uma execução numa máquina:

  | Vértices | Arestas | C++, Dijkstra | Menos arestas | Menor custo, em rodadas | Menor custo, tentando |
  |---|---|---|---|---|---|
  | 10 | 30 | 17,6 | 13,4 | 16,8 | 23,3 |
  | 20 | 60 | 31,1 | 15,0 | 16,7 | 52,9 |
  | 100 | 300 | 12,9 | 13,7 | 49,8 | não rodou |
  | 500 | 1500 | 13,7 | 35,6 | 1615,6 | não rodou |

  Outros programas rodavam naquela máquina, então as diferenças pequenas não dizem nada. O programa em C++ começa, lê o
  arquivo, roda o algoritmo de Dijkstra e escreve os caminhos nesse tempo. As consultas vão ao servidor e voltam, num grafo
  que já está lá. Tentar todos os caminhos já é o mais lento com 20 vértices, e as rodadas ficam mais lentas com o quadrado
  dos vértices.

## Referências

- NEO4J. Cypher Manual. Os seletores de caminhos mínimos, os caminhos sem nós repetidos e as subconsultas `CALL`, versão por versão.
- BOLDI, P.; VIGNA, S. Axioms for centrality. Internet Mathematics, 10(3-4), 222-262, 2014. A proximidade harmônica, e o que uma centralidade deveria satisfazer.
- FRANCIS, N. et al. Cypher: an evolving query language for property graphs. Proceedings of the 2018 International Conference on Management of Data, 1433-1445, 2018. O significado formal das consultas.
- ANGLES, R. et al. Foundations of modern query languages for graph databases. ACM Computing Surveys, 50(5), 2017. Padrões e caminhos em várias linguagens de consulta para grafos.

Veja nas [referências de bancos de dados](../../docs/references/databases.md) o DOI de cada um, e as [referências dos algoritmos](../../docs/references/algorithms-and-data-structures.md).
