[English](search-heuristics.md) · **Português**

# Heurísticas de busca

Alguns problemas têm tantas respostas possíveis que ninguém consegue olhar todas, e nenhum programa conhecido encontra a
melhor rapidamente em toda instância. Uma *heurística* olha algumas e devolve a melhor que viu. Uma *meta-heurística* é
um plano para essa busca que não depende do problema: como andar de uma resposta para a próxima, quando aceitar uma
pior, como combinar as boas. Este texto constrói os planos mais conhecidos sobre um problema, o do caixeiro-viajante, e
diz como compará-los de forma justa.

**Antes de ler:** o que é um grafo, e por que problemas NP-difíceis resistem à busca exata:
[NP-completude, SAT e reduções](../../theory-of-computation/notes/np-completeness.pt-BR.md).
**Neste repositório:** [heurísticas de busca para o caixeiro-viajante](../travelling-salesman/README.pt-BR.md), cujo
comando `tsp` roda todos os exemplos abaixo; os nomes de arquivo em `examples/` são os desse trabalho.

## O problema

Há $n$ cidades e uma distância $d(a, b)$ entre cada duas. Um *percurso* visita cada cidade uma vez e volta à primeira.
Encontre o mais curto.

Um percurso é uma ordem circular, em qualquer dos dois sentidos, e por isso há $(n-1)!/2$ deles. Para 13 cidades são
239.500.800, e para 100 cidades, cerca de $10^{156}$.

A pergunta "há um percurso de comprimento no máximo $L$?" é NP-completa: um percurso é um certificado fácil de conferir, e
o problema do ciclo hamiltoniano se reduz a ela. Dê comprimento 1 às arestas do grafo e 2 às que faltam, e pergunte por um
percurso de comprimento $n$.

### Quando a resposta pode ser exata

Um caminho que começa em uma cidade fixa, visita o conjunto $S$ e termina em $c \in S$ tem algum comprimento. Só o mais
curto importa, seja qual for a ordem das cidades no meio. Chame o comprimento dele de $D(S, c)$:

```math
D(\{c\}, c) = d(\text{início}, c)
\qquad
D(S, c) = \min_{b \in S \setminus \{c\}} D(S \setminus \{c\}, b) + d(b, c)
```

O percurso mais curto fecha o melhor dos caminhos completos. Essa é a programação dinâmica de Held e Karp, com
$O(n^2 2^n)$ passos e $O(n 2^n)$ números para guardar: muito menos do que $(n-1)!/2$, e ainda o dobro a cada cidade a
mais. `tsp exact` para em 18 cidades, e `tsp exact examples/cafes.tsp` encontra 3.482.

## Pagar por uma olhada

Para comparar duas buscas, dê a elas a mesma quantidade de trabalho. O tempo depende da máquina e de quem programou, e por
isso o trabalho é contado: aqui, as olhadas em uma distância.

Calcular um percurso do zero leva $n$ olhadas, que são *um cálculo de custo*. Uma mudança pequena leva menos. Se as
estradas $ab$ e $cd$ saem de um percurso e $ac$ e $bd$ entram, o resto fica, e

$$
\Delta = d(a, c) + d(b, d) - d(a, b) - d(c, d)
$$

leva 4 olhadas, ou $4/n$ de um cálculo de custo. Com 100 cidades, 25 mudanças custam o mesmo que um percurso. É por essa
diferença que as buscas abaixo que andam a passos pequenos vão tão bem.

No programa, as técnicas não conseguem ver as distâncias. Elas pedem a um objeto que conta e que termina a busca quando o
orçamento acaba. O README do trabalho tem [as regras exatas](../travelling-salesman/README.pt-BR.md#o-orçamento).

## Dois jeitos de começar

**A busca aleatória** sorteia percursos e guarda o melhor. Um percurso aleatório de 250 cidades é cerca de dez vezes mais
longo do que um bom, e sortear mais quase não ajuda: os comprimentos dos percursos aleatórios são próximos entre si, e os
curtos são raros demais para serem sorteados.

**O vizinho mais próximo** é uma *construção gulosa*. Ele começa em uma cidade, sempre toma a estrada mais curta para uma
cidade que resta, e no fim volta para casa. Olha $n(n-1)/2$ distâncias. Quando as distâncias obedecem à desigualdade
triangular, o percurso dele é no máximo $\frac{1}{2} \lceil \log_2 n \rceil + \frac{1}{2}$ vezes mais longo do que o mais
curto, um limite de Rosenkrantz, Stearns e Lewis. Nos experimentos do trabalho, com uma tentativa a partir de cada cidade,
ele é de 16% a 18% mais longo nas três instâncias mais difíceis.

### Exemplo resolvido

No tabuleiro de `examples/chessboard.tsp`, o melhor percurso do vizinho mais próximo tem comprimento 7.560, e o mais curto
tem 6.400. `tsp solve examples/chessboard.tsp --with nearest --map` o desenha. Ele é perfeito na maior parte do caminho, e
depois precisa atravessar o tabuleiro pelas casas por onde passou ao lado: nenhuma escolha estava errada quando foi feita,
e todas juntas estavam.

## Busca local

### Como funciona

Uma *vizinhança* diz quais percursos estão a um passo. O **2-opt**, de Croes, tira duas estradas e põe as duas únicas
outras que dão de novo um percurso, o que inverte o pedaço entre elas:

```mermaid
flowchart LR
    subgraph antes
        direction LR
        a1((a)) --> b1((b)) -. pedaço .-> c1((c)) --> d1((d))
    end
    subgraph depois
        direction LR
        a2((a)) --> c2((c)) -. o pedaço, invertido .-> b2((b)) --> d2((d))
    end
    antes ==> depois
```

Um percurso tem $n(n-3)/2$ vizinhos. A **busca local monótona** desce:

```text
percurso = um primeiro percurso
enquanto algum vizinho é mais curto:
    percurso = um vizinho mais curto
```

Ela para em um *ótimo local*, que nenhuma troca sozinha melhora. Ele pode estar longe do percurso mais curto, e por isso a
busca começa de novo, de outro primeiro percurso, até o orçamento acabar.

### Exemplo resolvido

Quatro cantos de um quadrado de lado 10: 1 em $(0, 0)$, 2 em $(10, 10)$, 3 em $(10, 0)$ e 4 em $(0, 10)$. O percurso 1 2 3
4 usa as duas diagonais, que são 14 depois de arredondar: $14 + 10 + 14 + 10 = 48$. Tire as diagonais, 1–2 e 3–4, e ponha
1–3 e 2–4:

$$
\Delta = 10 + 10 - 14 - 14 = -8
$$

O percurso novo, 1 3 2 4, tem comprimento 40. No plano, duas estradas que se cruzam sempre podem ser trocadas por um par
mais curto, e por isso um ótimo local do 2-opt não tem cruzamentos, a menos dos efeitos do arredondamento.

### Olhar nos lugares certos

Se um movimento encurta o percurso, uma das estradas novas é mais curta do que uma das antigas, digamos
$d(a, c) < d(a, b)$ do ponto de vista de $a$. Então basta guardar, para cada cidade, uma lista das mais próximas, e olhá-la
só até a estrada que sairia. Com listas de 20 cidades, o trabalho de um passo não cresce com o quadrado de $n$. O preço é
que os movimentos fora das listas nunca são vistos. Em `examples/lakes.tsp`, cujas cidades estão em grupos de cerca de
vinte, listas de 10 escondem as estradas entre os grupos, e o melhor percurso é 3% mais longo:

| `neighbours` | melhor de 20 execuções de `annealing` |
|---|---:|
| 10 | 3.588 |
| 20 | 3.486 |

### No código

`TwoOpt` e `descend`, em [local.cpp](../travelling-salesman/src/local.cpp).

## Sair de um ótimo local

### Busca tabu

Faça o melhor movimento, *mesmo que o percurso fique mais longo*. Só isso não serviria para nada: o melhor movimento depois
de um passo para cima é o passo de volta. Por isso a busca tem uma memória. Depois de um movimento, as estradas que saíram
ficam proibidas, *tabu*, por alguns passos. Um movimento proibido é permitido mesmo assim quando dá o melhor percurso até
então, a regra da *aspiração*.

```text
repita:
    movimento = o melhor movimento permitido
    faça-o, mais curto ou não
    proíba as estradas que ele tirou pelos próximos t passos
```

Uma memória curta deixa a busca andar em círculos, e uma longa proíbe as estradas boas. Cada passo olha a vizinhança
inteira, e por isso os passos são caros: com listas de 20, até 122 cálculos de custo.

### Recozimento simulado

Tente *um movimento aleatório* e olhe $\Delta$. Se ele não é positivo, aceite. Senão, aceite com probabilidade

$$
P(\Delta) = e^{-\Delta / T}
$$

$T$ é a *temperatura*. A regra é a de Metropolis e outros para simular uma substância nessa temperatura, e Kirkpatrick,
Gelatt e Vecchi a levaram para a otimização: esfrie devagar, e ela se acomoda em um estado de energia baixa.

| $\Delta$ | $T = 20$ | $T = 2$ |
|---:|---:|---:|
| 1 | 0,951 | 0,607 |
| 10 | 0,607 | 0,0067 |
| 50 | 0,082 | $1{,}4 \cdot 10^{-11}$ |

Quente, ela anda por quase toda parte; fria, é uma busca local. Entre as duas, acerta primeiro a forma geral do percurso, e
depois os detalhes. No trabalho, a temperatura cai de $T_0$ a $T_1$ pelo mesmo fator em partes iguais do orçamento: depois
da parte $p$ dele, $T = T_0 (T_1 / T_0)^p$.

Um passo custa 4 olhadas, o menor custo de todos, e a temperatura tem de combinar com o orçamento. Esfriado rápido demais,
o recozimento congela em um percurso ruim. `tsp tune examples/lakes.tsp --with annealing --set hot=0.05,0.2,1,5 --set
cold=0.005,0.05` mostra isso.

### No código

`tabu_search` e `simulated_annealing`, em [local.cpp](../travelling-salesman/src/local.cpp).

## Muitos percursos ao mesmo tempo

### Colônias de formigas

As formigas encontram juntas caminhos curtos, sem conversar: cada uma deixa *feromônio* no seu caminho, e prefere caminhos
que cheiram a ele. Os caminhos curtos são percorridos mais vezes, e cheiram mais.

Uma formiga artificial constrói um percurso estrada por estrada. Na cidade $a$, ela vai para $b$, entre as cidades que
restam, com probabilidade

```math
p_{ab} = \frac{\tau_{ab}^{\alpha} \, \eta_{ab}^{\beta}}{\sum_{c} \tau_{ac}^{\alpha} \, \eta_{ac}^{\beta}}
\qquad \eta_{ab} = \frac{1}{d(a, b)}
```

em que $\tau$ é o feromônio, o que a colônia aprendeu, e $\eta$ é o que uma formiga consegue ver. Com $\alpha = 0$ as
formigas não aprendem nada, e com $\beta = 0$ são cegas. Depois de cada iteração,

```math
\tau_{ab} \leftarrow (1 - \rho) \, \tau_{ab} + \begin{cases} 1 / L & \text{se } ab \text{ está no percurso escolhido, de comprimento } L \\ 0 & \text{senão} \end{cases}
```

A evaporação $\rho$ esquece. No *sistema de formigas MAX-MIN*, de Stützle e Hoos, só um percurso deixa feromônio, e $\tau$
fica entre dois limites, aqui

```math
\tau_{\max} = \frac{1}{\rho \, L_{\text{melhor}}} \qquad \tau_{\min} = \frac{\tau_{\max}}{2n}
```

de modo que nenhuma estrada é impossível nem certa. Todo o feromônio começa no máximo.

**Exemplo resolvido.** Em alguma cidade restam duas estradas: $ab$ com comprimento 10 e feromônio 1, e $ac$ com comprimento
20 e feromônio 4. Com $\alpha = 1$ e $\beta = 2$, os pesos são $1 / 100$ e $4 / 400$. São iguais, e a formiga vai para
qualquer lado com probabilidade um meio. O feromônio compensa o dobro da distância.

### Evolução

Um **algoritmo evolutivo** mantém uma população de percursos. Os melhores são pais mais vezes, uma *recombinação* faz um
filho de dois pais, uma *mutação* o muda um pouco, e o filho toma o lugar de um percurso pior.

Um filho deve ter o que os pais têm em comum. Em percursos, isso são estradas, e não posições: 1 2 3 4 e 2 3 4 1 são o
mesmo percurso. A **recombinação de arestas** põe as estradas dos dois pais em uma tabela, anda de cidade em cidade por
elas, e vai primeiro para o vizinho com menos estradas restantes, que de outro modo ficaria isolado.

**Exemplo resolvido.** A mãe é 1 2 3 4 5 6, e o pai, 2 4 3 1 6 5.

| Cidade | Estradas dos pais |
|---|---|
| 1 | 2, 6, 3 |
| 2 | 1, 3, 4, 5 |
| 3 | 2, 4, 1 |
| 4 | 3, 5, 2 |
| 5 | 4, 6, 2 |
| 6 | 5, 1 |

1. Comece em 1, e risque-a de todas as listas. Aos vizinhos dela restam: ao 2, 3, 4 e 5; ao 6, 5; ao 3, 2 e 4. Vá para 6,
   com uma estrada.
2. De 6, a única estrada vai para 5.
3. De 5: ao 4 restam 3 e 2, e ao 2, 3 e 4. Um empate; digamos 2.
4. De 2: ao 3 resta 4, e ao 4, 3. Um empate; digamos 3, e de lá, 4.

O filho é 1 6 5 2 3 4. As estradas 1–6, 6–5, 5–2, 2–3 e 3–4 vêm dos pais. A que o fecha, 4–1, não vem de nenhum: acontece, e
é uma mutação que ninguém pediu.

**Algoritmos meméticos** passam filhos por uma busca local. A recombinação salta para um lugar novo entre dois percursos
bons, e a busca local desce dali. Cada uma faz o que a outra não consegue: sem a busca local, a evolução fica muito atrás
das buscas que usam 2-opt; com ela em um filho de cada dez, é a melhor ou quase.

### No código

`ant_colony`, `recombine_edges`, `recombine_order` e `evolutionary_algorithm`, em
[population.cpp](../travelling-salesman/src/population.cpp).

## Quão bom é um percurso?

Uma busca devolve um comprimento, e não a distância dele até o melhor. Sem o percurso mais curto, um **limite inferior** diz
quanto ainda dá para ganhar, no máximo.

Tire uma cidade. O que resta de um percurso é um caminho por todas as outras, que é uma árvore. Então

```math
\text{percurso mais curto} \;\geq\; \text{menor árvore geradora das outras} + \text{duas estradas mais curtas da cidade tirada}
```

O lado direito é uma *1-árvore*, e leva $O(n^2)$ passos. É um limite fraco, porque uma árvore pode ter cidades com uma
estrada e outras com cinco. Held e Karp o tornaram forte. Dê a cada cidade um preço $\pi_a$ e faça uma estrada custar
$d(a, b) + \pi_a + \pi_b$. Todo percurso fica mais longo pelo mesmo $2 \sum \pi_a$, porque tem duas estradas em cada cidade,
e por isso a ordem dos percursos fica. A menor 1-árvore muda:

```math
\text{percurso mais curto} \;\geq\; w_\pi(\text{menor 1-árvore}) - 2 \sum_a \pi_a \qquad \text{para quaisquer preços } \pi
```

Aumente o preço das cidades com mais de duas estradas, baixe o das pontas, e repita. A árvore fica cada vez mais parecida
com um percurso, e, se virar um, ele é o mais curto.

### Exemplo resolvido

Para `examples/lakes.tsp`, `tsp bound` diz 3.486. Algumas execuções do recozimento e do algoritmo memético encontram um
percurso de comprimento 3.486. Nada é mais curto, e por isso ele é o mais curto, embora nenhuma busca prometesse
encontrá-lo.

### No código

`lower_bound` e `solve_exactly`, em [reference.cpp](../travelling-salesman/src/reference.cpp).

## Comparar de forma justa

- **O mesmo orçamento, contado do mesmo jeito.** Iterações não são um orçamento: uma da busca tabu custa milhares de vezes
  mais do que uma do recozimento.
- **Muitas execuções.** Uma execução é um lance de dados. Compare medianas e espalhamentos, e use um teste estatístico antes
  de dizer que uma técnica é melhor: [Comparar heurísticas](comparing-heuristics.pt-BR.md).
- **Outras instâncias para os ajustes.** Parâmetros escolhidos nas instâncias da tabela final fazem dela uma tabela de quem
  foi mais ajustado.
- **A curva inteira.** Quem está em primeiro depois de um décimo do orçamento muitas vezes não é o primeiro no fim.
- **Nenhum campeão para todo problema.** Os teoremas *no free lunch*, de Wolpert e Macready, dizem que, na média de todos os
  problemas possíveis, todos os métodos de busca vão igualmente bem. O que torna um melhor é o que ele sabe do problema:
  aqui, que percursos curtos são feitos de estradas curtas, e que o efeito de uma mudança pequena é barato de calcular.

## Erros comuns

- Calcular o comprimento inteiro de cada vizinho. Dá a mesma busca, $n/4$ vezes mais cara.
- Comparar técnicas com números diferentes de olhadas, ou contar uma troca e um percurso inteiro como a mesma coisa.
- Devolver o percurso atual da busca tabu ou do recozimento, e não o melhor que foi visto.
- Uma lista tabu que proíbe percursos e não estradas: a busca dá a volta no percurso proibido por percursos quase iguais.
- Uma temperatura que ignora a unidade das distâncias. A mesma instância em metros e em quilômetros precisa de temperaturas
  diferentes, e por isso é melhor medi-las em estradas médias.
- Cruzar dois percursos como se fossem textos, cortando e colando. O filho visita algumas cidades duas vezes e outras
  nunca.
- Distâncias sem o arredondamento da instância. Um percurso "mais curto do que o ótimo publicado" é quase sempre um percurso
  de outra instância.

## Confira você mesmo

1. Quantos vizinhos tem um percurso de 100 cidades pelo 2-opt? Quantos cálculos de custo leva olhar todos?
2. Rode `tsp solve examples/chessboard.tsp --with nearest --map` com `local` no lugar de `nearest`. O que as trocas
   consertaram?
3. O que vira o recozimento quando $T$ é sempre 0? E quando é sempre muito alta?
4. No exemplo resolvido das formigas, quais são as probabilidades depois de uma evaporação de $\rho = 0{,}5$ em que só $ab$
   ganha feromônio novo, de 1?
5. Recombine outra vez os pais do exemplo resolvido, começando em 4. O filho tem alguma estrada que não é de nenhum dos
   pais?
6. Por que a menor árvore geradora de *todas* as cidades também é um limite inferior? Por que a 1-árvore é um melhor?
7. `tsp tune examples/lakes.tsp --with local --set neighbours=5,10,20,40` tenta listas de tamanhos diferentes. Por que mais
   não é sempre melhor?

## Referências

- BLUM, C.; ROLI, A. Metaheuristics in combinatorial optimization. *ACM Computing Surveys*, 35(3), 2003. DOI
  10.1145/937503.937505. Uma visão geral dos planos e do que eles têm em comum.
- EIBEN, A. E.; SMITH, J. E. Introduction to Evolutionary Computing. 2. ed. Springer, 2015. Algoritmos evolutivos,
  recombinação de permutações e algoritmos meméticos.
- CROES, G. A. A Method for Solving Traveling-Salesman Problems. *Operations Research*, 6(6), 1958. DOI
  10.1287/opre.6.6.791. A troca de duas estradas.
- ROSENKRANTZ, D. J.; STEARNS, R. E.; LEWIS, P. M. An Analysis of Several Heuristics for the Traveling Salesman Problem.
  *SIAM Journal on Computing*, 6(3), 1977. DOI 10.1137/0206041. Quão ruim o vizinho mais próximo pode ser.
- BENTLEY, J. J. Fast Algorithms for Geometric Traveling Salesman Problems. *ORSA Journal on Computing*, 4(4), 1992. DOI
  10.1287/ijoc.4.4.387. As listas de cidades próximas e a fila das cidades a olhar.
- GLOVER, F. Tabu Search—Part I. *ORSA Journal on Computing*, 1(3), 1989. DOI 10.1287/ijoc.1.3.190. A memória e a
  aspiração.
- METROPOLIS, N. et al. Equation of State Calculations by Fast Computing Machines. *The Journal of Chemical Physics*,
  21(6), 1953. DOI 10.1063/1.1699114. A regra de aceitação.
- KIRKPATRICK, S.; GELATT, C. D.; VECCHI, M. P. Optimization by Simulated Annealing. *Science*, 220(4598), 1983. DOI
  10.1126/science.220.4598.671. O esfriamento.
- DORIGO, M.; MANIEZZO, V.; COLORNI, A. Ant system: optimization by a colony of cooperating agents. *IEEE Transactions on
  Systems, Man, and Cybernetics, Part B*, 26(1), 1996. DOI 10.1109/3477.484436. As formigas.
- STÜTZLE, T.; HOOS, H. H. MAX–MIN Ant System. *Future Generation Computer Systems*, 16(8), 2000. DOI
  10.1016/S0167-739X(00)00043-1. Os limites do feromônio.
- HELD, M.; KARP, R. M. A Dynamic Programming Approach to Sequencing Problems. *Journal of the Society for Industrial and
  Applied Mathematics*, 10(1), 1962. DOI 10.1137/0110015. A solução exata.
- HELD, M.; KARP, R. M. The Traveling-Salesman Problem and Minimum Spanning Trees. *Operations Research*, 18(6), 1970, DOI
  10.1287/opre.18.6.1138, e *Part II*, *Mathematical Programming*, 1(1), 1971, DOI 10.1007/BF01584070. O limite inferior e a
  sua subida.
- WOLPERT, D. H.; MACREADY, W. G. No free lunch theorems for optimization. *IEEE Transactions on Evolutionary Computation*,
  1(1), 1997. DOI 10.1109/4235.585893. Por que não há uma melhor busca para tudo.
