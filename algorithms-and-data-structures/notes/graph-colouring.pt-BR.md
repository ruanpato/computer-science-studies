[English](graph-colouring.md) · **Português**

# Coloração de grafos

Pinte cada vértice de um grafo de modo que nenhuma aresta junte dois da mesma cor, com o menor número de cores que conseguir.
Muitas vezes as cores nem são cores: são mesas para convidados que não se dão, horários para reuniões que dividem uma pessoa,
ou registradores para os valores de um programa. Achar o menor número é difícil, e regras simples chegam perto.

**Antes de ler:** [Grafos](graphs.pt-BR.md), pelas representações.
**Neste repositório:** [fluxo máximo e coloração de grafos](../graphs/flow-and-colouring/README.pt-BR.md), cujos grafos de
exemplo são os exemplos daqui. O [resolvedor SAT](../../theory-of-computation/sat-and-reductions/README.pt-BR.md) faz a mesma
pergunta como fórmula, e [Geração de código](../../compilers/notes/code-generation.pt-BR.md) tem os registradores.

$V$ é o número de vértices e $E$ o de arestas.

## O menor número de cores

Uma **coloração** dá uma cor a cada vértice, com duas diferentes nas pontas de cada aresta. O menor número de cores que basta
é o **número cromático** $\chi$. Direções, pesos e arestas paralelas não mudam nada, e um vértice com um laço seria vizinho
de si mesmo, então um grafo com um laço não tem coloração.

Alguns grafos têm um número fácil de ver.

| Grafo | $\chi$ | Porque |
|---|---|---|
| sem arestas | 1 | ninguém tem vizinho |
| bipartido, com alguma aresta | 2 | uma cor para cada lado |
| um anel com um número ímpar de vértices | 3 | duas cores se alternam, e o último vértice fica entre as duas |
| $k$ vértices, cada um ao lado de todos os outros | $k$ | nenhum par pode dividir uma cor |

A última linha dá um limite. Se alguns $k$ vértices estão todos ao lado uns dos outros, um **clique**, então $\chi \geq k$.
Não é uma igualdade: um anel de cinco não tem três vértices assim e precisa de 3 cores, e Mycielski (1955) constrói grafos
sem triângulo que precisam de quantas cores se quiser.

Perguntar se $k$ cores bastam é um problema NP-completo para todo $k$ a partir de 3, então não se conhece algoritmo exato
rápido ([P, NP e NP-completude](../../theory-of-computation/notes/np-completeness.pt-BR.md)). Com $k = 2$ é fácil: busque a
partir de qualquer vértice e alterne.

## Coloração gulosa

Numere as cores 1, 2, 3 e assim por diante, pegue os vértices em alguma ordem, e dê a cada um a primeira cor que nenhum dos
vizinhos tem.

### Como funciona

```text
gulosa(ordem):
    para cada vértice v da ordem:
        marque as cores dos vizinhos de v
        cor[v] = a primeira cor sem marca
```

Um vértice com $d$ vizinhos acha no máximo $d$ cores ocupadas, então uma das primeiras $d + 1$ está livre. Com $\Delta$ como
o maior número de vizinhos de um vértice, toda ordem dá

$$
\text{cores} \leq \Delta + 1
$$

### Exemplo resolvido: a ordem é tudo

No baile de máscaras, cada conde (Count) recusa a mesa de toda condessa (Countess) menos a sua. Com quatro casais:

```mermaid
graph LR
    CO[Count Owl] --- KN[Countess Newt] & KM[Countess Moth] & KC[Countess Crab]
    CN[Count Newt] --- KO[Countess Owl] & KM & KC
    CM[Count Moth] --- KO & KN & KC
    CC[Count Crab] --- KO & KN & KM
```

| Ordem | Mesas |
|---|---|
| Count Owl, Countess Owl, Count Newt, Countess Newt e assim por diante | 4, uma para cada casal |
| os quatro condes, e depois as quatro condessas | 2 |

Na primeira ordem Count Owl e Countess Owl, que se dão bem, sentam os dois na mesa 1. Count Newt não suporta Countess Owl e
Countess Newt não suporta Count Owl, então eles abrem a mesa 2, e assim vai. Com $n$ casais a primeira ordem precisa de $n$
mesas e a segunda sempre de 2, então não há limite para o quanto uma ordem ruim pode se afastar da melhor.

Alguma ordem é sempre perfeita. Pegue uma coloração com $\chi$ cores e dê os vértices ao algoritmo uma cor depois da outra:
quando ele chega a um vértice da cor $i$, os vizinhos que vieram antes têm no máximo $i - 1$ cores. O problema é achar essa
ordem, e isso é tão difícil quanto a coloração.

Um palpite simples, usado por Welsh e Powell (1967), é começar pelos vértices com mais vizinhos, os mais difíceis de
encaixar, enquanto ainda há escolha.

### Custo

Cada vértice e cada aresta são olhados um número fixo de vezes: $O(V + E)$.

## DSATUR

Brélaz (1979) escolhe o próximo vértice enquanto pinta. O **grau de saturação** de um vértice é o número de cores diferentes
que os vizinhos já têm. O vértice com o maior é o que tem menos escolha, então é o próximo.

### Como funciona

```text
dsatur():
    enquanto algum vértice não tem cor:
        v = o que tem o maior grau de saturação;
            entre iguais, o que tem mais vizinhos sem cor;
            entre iguais, o primeiro do grafo
        cor[v] = a primeira cor que nenhum vizinho de v tem
```

### Exemplo resolvido

Os reinos em volta do lago (Lake). O lago faz fronteira com cinco deles, que fazem fronteira entre si num anel:

```mermaid
graph TD
    Lake --- Marmalade & Turnip & Pyjama & Gravel & Teapot
    Marmalade --- Turnip
    Turnip --- Pyjama
    Pyjama --- Gravel
    Gravel --- Teapot
    Teapot --- Marmalade
    Marmalade --- FM[Far-Marmalade]
    Turnip --- FM
    Moon
```

| Passo | Vértice | Cores em volta | Vizinhos sem cor | Recebe |
|---|---|---|---|---|
| 1 | Lake | 0 | 5 | 1 |
| 2 | Marmalade | 1 | 3 | 2 |
| 3 | Turnip | 2 | 2 | 3 |
| 4 | Teapot | 2 | 1 | 3 |
| 5 | Gravel | 2 | 1 | 2 |
| 6 | Pyjama | 3 | 0 | 4 |
| 7 | Far-Marmalade | 2 | 0 | 1 |
| 8 | Moon | 0 | 0 | 1 |

Quatro cores, e nenhuma coloração tem menos: os cinco em volta do lago são um anel ímpar, que precisa de 3, e o lago faz
fronteira com todos eles. Na ordem do arquivo, o algoritmo guloso começa por reinos longe uns dos outros, vê tarde demais que
eles se encontram em Turnip e no lago, e usa 5.

### Duas cores são sempre achadas

Quando o grafo é bipartido, o DSATUR usa no máximo 2 cores. Depois do primeiro vértice de um componente conexo, o próximo
sempre toca a parte pintada, porque a saturação dele é pelo menos 1 e a dos vértices distantes é 0. A parte pintada é conexa,
então as cores dela são as dos dois lados. Um vértice ao lado dela tem vizinhos de um lado só, vê uma única cor, e recebe a
outra. O baile de máscaras fica com duas mesas em qualquer ordem do arquivo.

### Onde ele erra

O DSATUR é uma regra, e não uma garantia. No acampamento dos magos, três tendas bastam para sete magos:

```mermaid
graph LR
    Clover --- Yarrow
    Clover --- Sorrel
    Yarrow --- Sorrel
    Bramble --- Clover
    Bramble --- Sorrel
    Bramble --- Nettle
    Nettle --- Fennel
    Nettle --- Thistle
    Fennel --- Thistle
    Fennel --- Yarrow
```

Clover, Yarrow e Sorrel são três tendas sozinhos. Bramble tem uma briga com dois deles, então numa coloração com três tendas
Bramble está com Yarrow. Fennel tem uma briga com Yarrow, então Fennel **não pode** estar na tenda de Bramble. Mas o DSATUR
pega Bramble, Nettle e Fennel nessa ordem, quando ninguém perto de Yarrow tem tenda ainda. Fennel não toca Bramble, recebe a
tenda 1 também, e quando o algoritmo chega a Sorrel há três cores em volta.

O quanto isso acontece depende do tamanho. Em 100 grafos aleatórios com metade de todas as arestas possíveis, o DSATUR usa
3,98 cores em média com 10 vértices, onde o menor número é 3,97, e 10,95 com 50 vértices, onde o menor é 9,42. O guloso na
ordem do arquivo usa 4,37 e 12,98.

### Custo

Achar o próximo vértice olhando todos leva $O(V)$ a cada passo, e cada aresta atualiza uma saturação duas vezes:
$O(V^2 + E)$.

## A busca exata

Em grafos pequenos dá para achar o menor número de cores tentando. Pinte os vértices na ordem do DSATUR, e em cada um tente
toda cor que ele pode ter, voltando quando o resto falha. Dois cortes a tornam usável.

- **Uma cor nova basta.** As cores que ninguém tem ainda são todas iguais, então num vértice a busca tenta as que estão em
  uso e mais uma.
- **Só conta o que é melhor.** Ela começa da resposta do DSATUR e larga todo ramo que já usa a mesma quantidade de cores.

O tempo ainda é exponencial no pior caso. Em grafos aleatórios de 50 vértices ela leva alguns milissegundos, e com dez
vértices a mais umas vinte vezes isso.

## No código

`colouring.cpp` tem as três. `greedy_colouring()` marca cada cor com o vértice que não pode tê-la, então não há nada a limpar
entre vértices. `Painter` guarda, para cada vértice, quantos vizinhos têm cada cor, o que deixa a saturação rápida de
atualizar e, em `fewest_colours()`, rápida de desfazer.

## Erros comuns

- **Tomar a resposta de uma regra gulosa por $\chi$.** Ela é um limite superior. Um clique com o mesmo número de vértices, ou
  a busca exata, garante que ela é o menor.
- **Contar vizinhos em vez de cores.** Cinco vizinhos com a mesma cor são uma saturação de 1.
- **Contar arestas paralelas como vizinhos.** O grau fica errado, e a ordem também.
- **Ler as direções.** Um vértice tem de ser diferente também dos que apontam para ele. Só com as arestas que saem de cada
  vértice, uma coloração pode ter duas pontas iguais.

## Confira o que entendeu

1. Pinte um anel de seis vértices com o algoritmo guloso em duas ordens, uma que dá 2 cores e uma que dá 3. Ele pode dar 4?
2. Diga os reinos numa ordem em que o algoritmo guloso usa 4 cores, e tente: `colour graphs/kingdoms.graph` aceita os nomes
   depois do arquivo.
3. Tire uma aresta de uma cópia do acampamento dos magos e rode o DSATUR de novo. Faz diferença qual?
4. Duas reuniões que dividem uma pessoa não podem ser no mesmo horário. O que são os vértices, as arestas e as cores? O que
   diz um clique de quatro reuniões?
5. Por que a busca exata nunca precisa tentar duas cores novas no mesmo vértice?

## Referências

- BRÉLAZ, D. New methods to color the vertices of a graph. Communications of the ACM, 22(4), 1979. O DSATUR, e a busca exata na ordem dele.
- WELSH, D. J. A.; POWELL, M. B. An upper bound for the chromatic number of a graph and its application to timetabling problems. The Computer Journal, 10(1), 1967. Os vértices com mais vizinhos primeiro.
- MYCIELSKI, J. Sur le coloriage des graphs. Colloquium Mathematicum, 3(2), 1955. Grafos sem triângulos que precisam de muitas cores.
- DIESTEL, R. Graph theory. 4. ed. Springer, 2010. O capítulo sobre coloração, com os limites e os teoremas sobre mapas.
- BOAVENTURA NETTO, P. O. Grafos: teoria, modelos, algoritmos. 4. ed. E. Blücher, 2006. Teoria dos grafos e os seus algoritmos, em português.

O DOI ou o ISBN de cada um está nas [referências da área](../../docs/references/algorithms-and-data-structures.md).
