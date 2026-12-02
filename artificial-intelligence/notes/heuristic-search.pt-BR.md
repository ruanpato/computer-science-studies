[English](heuristic-search.md) · **Português**

# Busca heurística

Muitos problemas podem ser escritos como estados ligados por ações, e resolvê-los é achar um caminho. As
buscas cegas olham em todas as direções; uma heurística, uma estimativa de quanto falta, diz à busca onde
olhar primeiro. O A* usa essa estimativa e ainda garante um caminho mais barato, desde que ela nunca exagere.

**Antes de ler:** grafos, busca em largura, filas e heaps.
**Neste repositório:** [search-and-games](../search-and-games/README.pt-BR.md), em que o tabuleiro do
[campo minado](../../computer-organization/mips/README.pt-BR.md) é o problema.

## Um problema como espaço de estados

Um problema de busca tem cinco partes: o estado **inicial**, as **ações** de cada estado com o estado a que cada
uma leva, o **teste de objetivo** e o **custo** de cada ação. Os estados e as ações formam um grafo que em geral
é grande demais para ser escrito, então a busca o constrói à medida que avança.

No trabalho, um sapador tem de desarmar todas as bombas de um campo minado em que elas são conhecidas:

- um estado é a célula do sapador e o conjunto das bombas ativas;
- as ações são os movimentos para cima, para baixo, para a esquerda e para a direita até uma célula sem bomba
  ativa, e desarmar uma bomba ativa em um desses quatro lados;
- um objetivo é um estado sem bombas ativas;
- uma ação custa 1. Em um segundo modelo, `nerves`, um movimento custa 1 mais as bombas ativas em volta da
  célula em que se entra.

Com $n \times n$ células e $b$ bombas há no máximo $n^2 \cdot 2^b$ estados: 49 · 128 = 6272 para um campo 7x7 com 7
bombas, e 81 · 512 = 41.472 para um campo 9x9 com 9.

### Exemplo resolvido

Neste campo (`fields/lettuce-patch.txt`) o sapador `S` está na linha 1, coluna 1, e as bombas estão em (1,2),
(2,2) e (3,1):

```text
S * .
. * .
* . .
```

```mermaid
flowchart LR
    A["em (1,1)<br/>3 bombas"] -->|desarma a da direita| B["em (1,1)<br/>(2,2) (3,1) ativas"]
    A -->|desce| C["em (2,1)<br/>3 bombas"]
    B -->|desce| D["em (2,1)<br/>(2,2) (3,1) ativas"]
    D -->|desarma a de baixo| E["em (2,1)<br/>(2,2) ativa"]
    E -->|desarma a da direita| F["em (2,1)<br/>sem bombas: objetivo"]
    C -->|desarma a de baixo| G["em (2,1)<br/>(1,2) (2,2) ativas"]
    G -->|desarma a da direita| H["em (2,1)<br/>(1,2) ativa"]
    H -->|sobe e desarma a da direita| I["em (1,1)<br/>sem bombas: objetivo"]
```

O caminho de cima tem quatro ações e o de baixo, cinco: descer primeiro obriga a voltar.

## Busca em largura e busca de custo uniforme

Uma busca guarda uma **fronteira** de estados que alcançou e ainda não expandiu. **Expandir** um estado é tirá-lo
da fronteira e calcular os seus sucessores. O que distingue uma busca da outra é o estado que ela tira.

- A **busca em largura** tira o estado com menos ações desde o início, com uma fila. O caminho dela tem o menor
  número de ações, e só é o mais barato quando todas as ações custam o mesmo.
- A **busca de custo uniforme**, que é o algoritmo de Dijkstra em um grafo construído aos poucos, tira o estado
  com o menor custo $g$ desde o início, com um heap. O caminho dela é sempre um mais barato, para custos que não
  são negativos.

### Como funciona

```text
busca(problema):
    fronteira <- { início }, g(início) <- 0
    enquanto a fronteira não está vazia:
        s <- o estado da fronteira que vem primeiro na ordem desta busca
        se s é um objetivo: devolve o caminho até s
        expande s: para cada ação de s para t com custo c
            se t é novo, ou g(s) + c < g(t):
                g(t) <- g(s) + c, pai(t) <- s
                põe t na fronteira
    não há solução
```

O teste de objetivo acontece quando o estado **sai** da fronteira. Um objetivo que só foi gerado ainda pode ser
alcançado por um caminho mais barato, então parar ali seria errado no custo uniforme e no A*. A busca em largura
poderia parar antes, na geração; o trabalho testa no mesmo momento em todas as buscas, para que o número de
estados expandidos signifique a mesma coisa em todas.

### Exemplo resolvido

No campo acima, com todas as ações custando 1, a busca em largura expande 26 dos 54 estados alcançáveis antes
que um objetivo saia da fila. O custo uniforme expande os estados nas mesmas camadas de $g$, e o caminho mais
barato custa 4.

### Custo

As duas guardam todos os estados que alcançam. Com fator de ramificação $b$ e o objetivo na profundidade $d$, a
busca em largura alcança $O(b^d)$ estados, em tempo e memória. Em um grafo finito o limite é o próprio grafo:
$O(V + E)$ com a fila e $O((V + E) \log V)$ com o heap.

## A*

O A* ordena a fronteira por

$$
f(s) = g(s) + h(s)
$$

em que $g(s)$ é o custo do melhor caminho conhecido do início até $s$ e a **heurística** $h(s)$ estima o custo de
$s$ até o objetivo mais próximo. Assim $f(s)$ estima o custo de um caminho inteiro que passa por $s$. Com $h = 0$
ele é a busca de custo uniforme.

### Quando a resposta é um caminho mais barato

Seja $`h^*(s)`$ o custo exato de $s$ até o objetivo mais próximo e $`C^*`$ o custo de uma solução mais barata.

- $h$ é **admissível** quando $`0 \le h(s) \le h^*(s)`$ em todo estado: nunca superestima.
- $h$ é **consistente** quando $h(s) \le c(s, t) + h(t)$ em toda ação de $s$ para $t$, e $h$ vale 0 nos objetivos.
  Uma heurística consistente também é admissível: some a desigualdade ao longo de um caminho mais barato até um
  objetivo.

Com $h$ admissível, o A* devolve um caminho de custo $`C^*`$. Suponha que um objetivo $t$ com $`g(t) > C^*`$ estivesse
para sair da fronteira. Algum estado $s$ de um caminho mais barato está na fronteira com o seu melhor $g$, porque
o início esteve, e cada estado desse caminho entra quando o anterior é expandido. Então

```math
f(s) = g(s) + h(s) \le g(s) + h^*(s) = C^* < g(t) = f(t)
```

e quem sai primeiro é $s$, não $t$.

Com $h$ consistente, $f$ nunca diminui ao longo de um caminho, então na primeira vez em que um estado sai da
fronteira o seu $g$ já é o melhor, e nenhum estado é expandido duas vezes. Com $h$ admissível mas não
consistente, um estado pode ter de ser expandido de novo quando aparece um caminho mais barato, e o código
permite isso.

### Como criar heurísticas

Um bom jeito de conseguir uma heurística admissível é **relaxar** o problema: tirar algumas das suas regras e
calcular o custo exato do que resta. Tirar regras só acrescenta soluções, então o custo relaxado não pode ser
maior.

No campo minado, seja $L$ o conjunto das bombas ativas, $|L|$ o número delas, $d(x, y)$ a distância de Manhattan
entre duas células e $p$ a célula do sapador. Dois fatos valem em qualquer campo:

1. cada bomba ativa exige uma ação só dela, de custo 1;
2. um movimento muda a distância de Manhattan até qualquer célula em no máximo 1 e custa no mínimo 1, e uma bomba
   é desarmada de uma célula à distância 1. Logo, chegar ao lado da bomba $x$ exige pelo menos $d(p, x) - 1$
   movimentos, e ir do lado da bomba $x$ ao lado da bomba $y$ exige pelo menos $\max(0, d(x, y) - 2)$.

Deles saem estas heurísticas, todas iguais a 0 quando $L$ é vazio:

| Nome | $h(p, L)$ | O que foi relaxado |
|---|---|---|
| `count` | $\lvert L\rvert$ | mover-se é de graça |
| `farthest` | $\lvert L\rvert + \max_{x \in L} (d(p, x) - 1)$ | só conta a caminhada até a bomba mais distante |
| `tree` | $\lvert L\rvert + \min_{x \in L} (d(p, x) - 1) + \mathrm{MST}(L)$ | a caminhada vira uma árvore |
| `both` | $\max(\text{farthest}, \text{tree})$ | |

$\mathrm{MST}(L)$ é o peso de uma árvore geradora mínima sobre as bombas, com peso $\max(0, d(x, y) - 2)$ na aresta
entre $x$ e $y$. Uma solução visita as bombas em alguma ordem $x_1, x_2, \dots, x_k$, então pelo fato 2 ela tem pelo
menos $(d(p, x_1) - 1) + \sum_i \max(0, d(x_i, x_{i+1}) - 2)$ movimentos. O primeiro termo é no mínimo o menor deles
sobre as bombas. A soma é o peso de um caminho que passa por todas as bombas, que é uma das suas árvores
geradoras, então é no mínimo o peso da árvore mínima. Somando o fato 1, `tree` $`\le h^*`$.

`both` é admissível porque o maior de dois números que são no máximo $`h^*`$ também é no máximo $`h^*`$.

As quatro também são consistentes. Mover-se não muda $\lvert L\rvert$ e muda cada distância a partir de $p$ em no
máximo 1, então $h$ cai no máximo 1, e o movimento custa no mínimo 1. Desarmar $y$ custa 1, e $\lvert L\rvert$ cai 1. O
resto não pode cair: em `farthest`, $y$ está à distância 1, então o seu termo era 0 e o máximo sobre as outras é o
mesmo, ou 0 como antes. Em `tree`, o mínimo era 0, por causa de $y$. Ligar $y$ à árvore das outras bombas pela
aresta mais barata dá uma árvore geradora, então

```math
\mathrm{MST}(L) \le \mathrm{MST}(L \setminus \{y\}) + \min_{x \ne y} \max(0, d(x, y) - 2)
\le \mathrm{MST}(L \setminus \{y\}) + \min_{x \ne y} (d(p, x) - 1)
```

em que o último passo usa $d(x, y) \le d(p, x) + 1$ e $d(p, x) \ge 1$. O lado direito é a mesma parte de $h$ depois
da ação.

Uma tentação que falha é `sum`, $\lvert L\rvert + \sum_{x \in L} (d(p, x) - 1)$. Ela conta a caminhada até cada bomba como
se o sapador voltasse a $p$ todas as vezes. No campo acima ela dá $3 + (0 + 1 + 1) = 5$ no início, e o custo exato é
4.

### Exemplo resolvido

O A* com `both` no mesmo campo. No início `count` é 3, `farthest` é $3 + 1 = 4$ e `tree` é $3 + 0 + 0 = 3$, porque
bombas vizinhas são ligadas sem custo. Então `both` é 4, que por acaso é exato.

| Passo | Estado que sai da fronteira | $g$ | $h$ | $f$ | Entraram na fronteira, com $f$ |
|---|---|---|---|---|---|
| 1 | em (1,1), três bombas | 0 | 4 | 4 | descer: 5; desarmar (1,2): 4 |
| 2 | em (1,1), ativas (2,2) (3,1) | 1 | 3 | 4 | descer: 4; direita: 6 |
| 3 | em (2,1), ativas (2,2) (3,1) | 2 | 2 | 4 | desarmar (3,1): 4; desarmar (2,2): 4 |
| 4 | em (2,1), ativa (2,2) | 3 | 1 | 4 | desarmar (2,2): 4; subir: 6; descer: 6 |
| 5 | em (2,1), sem bombas | 4 | 0 | 4 | é um objetivo |

Quatro estados são expandidos, contra 26 da busca em largura. Com `sum` a busca segue o caminho de baixo do
diagrama e devolve um custo de 5.

### Custo

O A* expande todo estado com $`f(s) < C^*`$ que consegue alcançar por estados assim, e alguns dos que têm
$`f(s) = C^*`$. Quanto mais perto $h$ está de $`h^*`$, menos eles são. Se $h_1 \le h_2$ em todo lugar e as duas são
consistentes, o A* com $h_2$ não expande mais estados do que com $h_1$, a não ser por empates em $`f = C^*`$. No pior
caso o número ainda é exponencial no comprimento da solução, e a memória também. Uma heurística melhor leva mais
tempo para calcular; o trabalho guarda a árvore geradora de cada conjunto de bombas, e assim cada uma é calculada
uma vez.

Em 100 campos de cada tamanho, com custos unitários (`python -m searchgames compare --boards 100`):

| Média de estados expandidos | 5x5 | 7x7 | 9x9 |
|---|---|---|---|
| busca em largura | 346,9 | 3274,0 | 24387,9 |
| A*, `count` | 144,6 | 1439,1 | 11636,8 |
| A*, `farthest` | 24,6 | 161,2 | 1000,6 |
| A*, `tree` | 36,1 | 189,4 | 699,1 |
| A*, `both` | 18,5 | 96,1 | 425,0 |

`farthest` é melhor em campos pequenos e `tree` nos grandes, em que a caminhada entre as bombas pesa mais.

### No código

`searchgames/search.py` tem `breadth_first` e `a_star`, que não sabem nada de campos minados, e `exact_costs`, que
calcula $`h^*`$ em todos os estados de um problema pequeno rodando o algoritmo de Dijkstra de trás para a frente, a
partir dos objetivos. `searchgames/minefield.py` tem o problema e as heurísticas. Os testes comparam cada
heurística com $`h^*`$ em todos os estados de 36 campos pequenos e conferem a consistência em todas as ações.

## Abrir mão do caminho mais barato

O **A\* ponderado** ordena a fronteira por $`g(s) + w\,h(s)`$ com $w > 1$ e assim confia mais na estimativa do que no
custo já pago. Com $h$ admissível a resposta custa no máximo $`w\,C^*`$. O argumento é o de antes: o estado $s$ de um
caminho mais barato que está na fronteira tem $`g(s) + w\,h(s) \le w\,(g(s) + h^*(s)) = w\,C^*`$, então nenhum objetivo
de custo maior sai antes dele.

`python -m searchgames solve --costs nerves --weight 3` acha um caminho de custo 27 e expande 96 estados.

## Erros comuns

- **Testar o objetivo quando o estado é gerado**, no A* ou no custo uniforme. O primeiro caminho até um objetivo
  não é necessariamente o mais barato.
- **Usar uma heurística inadmissível sem perceber.** A busca continua devolvendo um caminho, só que mais caro.
  Compare os custos com os do custo uniforme em problemas pequenos, como fazem os testes.
- **Nunca atualizar um estado já expandido** quando a heurística é admissível mas não consistente.
- **Comparar números que contam coisas diferentes**: estados gerados, estados expandidos e entradas do heap não
  são a mesma coisa.
- **Usar a busca em largura com custos diferentes.** Em 100 campos 7x7 com os custos `nerves`, o caminho dela foi um
  dos mais baratos em 15.

## Confira o que aprendeu

1. Por que $\lvert L\rvert + d(p, x) - 1$ é admissível para a bomba $x$ mais distante, e não para a soma sobre todas?
2. Acrescente movimentos na diagonal com custo 1. `farthest` continua admissível? Que distância resolveria?
3. Duas bombas estão à distância 5. No mínimo, quantos movimentos são necessários entre desarmar uma e a outra?
4. Rode `python -m searchgames admissible --size 6`. Qual heurística chega mais perto do custo exato, e por que não
   é ela que expande menos estados em `compare`?

## Referências

- RUSSELL, S.; NORVIG, P. Artificial intelligence: a modern approach. 3. ed. Prentice Hall, 2010. Espaços de
  estados, busca sem informação, A* e como criar heurísticas.
- LUGER, G. F. Artificial intelligence: structures and strategies for complex problem solving. 6. ed.
  Addison-Wesley, 2008. Busca em espaços de estados e busca heurística, com muitos exemplos pequenos.
- COPPIN, B. Inteligência artificial. LTC, 2010. Métodos de busca, em português.
- HART, P. E.; NILSSON, N. J.; RAPHAEL, B. A formal basis for the heuristic determination of minimum cost paths.
  IEEE Transactions on Systems Science and Cybernetics, 4(2), 100-107, 1968. DOI 10.1109/TSSC.1968.300136. O artigo
  que apresentou o A*, com a demonstração de que ele acha um caminho mais barato.

Veja as [referências de inteligência artificial](../../docs/references/artificial-intelligence.md).
