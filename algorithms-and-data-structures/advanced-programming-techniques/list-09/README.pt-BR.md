[English](README.md) · **Português**

# Lista 9: Ford-Fulkerson, emparelhamento bipartido e fluxos

A 9ª lista de problemas de [técnicas avançadas de programação](../README.pt-BR.md), sobre Ford-Fulkerson,
emparelhamento bipartido e fluxos. Cada número leva à página do problema no seu juiz, onde está o texto dele;
um arquivo tem no nome o seu juiz e o número do seu problema.

| Juiz | Problema | Título na lista | Arquivo | Estado | Casos de teste |
|---|---|---|---|---|---|
| URI | [1362](https://judge.beecrowd.com/en/problems/view/1362) | Minha Camiseta Me Serve | [`uri_1362.cpp`](uri_1362.cpp) | solução | 1 |
| URI | [1447](https://judge.beecrowd.com/en/problems/view/1447) | Back to the Future | [`uri_1447.cpp`](uri_1447.cpp) | solução | 3 |
| URI | [1490](https://judge.beecrowd.com/en/problems/view/1490) | Torres que Atacam | [`uri_1490.cpp`](uri_1490.cpp) | solução | 1 |
| URI | [2014](https://judge.beecrowd.com/en/problems/view/2014) | Grupos Sanguineos | [`uri_2014.cpp`](uri_2014.cpp) | solução | 2 |
| UVa | [11380](https://onlinejudge.org/external/113/11380.pdf) | Down Went The Titanic | [`uva_11380.cpp`](uva_11380.cpp) | solução | 1 |
| URI | [2914](https://judge.beecrowd.com/en/problems/view/2914) | Procurando pelo Fator de Risco | [`uri_2914.cpp`](uri_2914.cpp) | solução | 2 |

- Uma **solução** resolve o seu problema; um **esboço** é um `main` que devolve na hora; um arquivo que **não
  compila** fica fora da compilação pelo nome; **sem arquivo** quer dizer que a lista dá o problema e esta
  pasta não tem arquivo para ele.
- Uma linha sem título é um arquivo desta pasta cujo problema a lista não dá.
- Os links foram escritos a partir do número de cada problema; os do UVa abrem o PDF do problema, e os do
  beecrowd não foram abertos um a um.

## Os problemas

O que cada problema pede, em palavras deste repositório; o texto completo está no juiz.

### URI 1362: Minha Camiseta Me Serve

Há N camisetas, até 36, o mesmo número de cada um de seis tamanhos, e até 30 voluntários, cada um com dois
tamanhos que servem. A pergunta é se todo mundo pode receber uma camiseta que serve.

**Técnica:** emparelhamento bipartido com caminhos aumentantes, em que um tamanho atende tantos voluntários
quantas camisetas tem; O(m^2) para m voluntários.

### URI 1447: Back to the Future

Um grupo de D amigos viaja da primeira de até 100 cidades até a última. Entre duas cidades há no máximo uma
rota, usada em qualquer sentido, com um preço por pessoa e o mesmo número K de lugares livres em todas. A
resposta é o menor preço total, ou uma palavra quando os lugares não bastam.

**Técnica:** fluxo de custo mínimo com caminhos mínimos sucessivos, cada um achado pelo algoritmo de Dijkstra
com potenciais; O(n^3) para n cidades, já que cada caminho, menos o último, enche uma rota que sai da primeira
cidade.

### URI 1490: Torres que Atacam

Um tabuleiro de até 100 x 100 casas tem peões em algumas delas. Duas torres se atacam quando estão na mesma
linha ou coluna e não há peão entre elas. A resposta é o maior número de torres em casas livres sem nenhum
ataque.

**Técnica:** emparelhamento bipartido máximo com o algoritmo de Hopcroft e Karp, entre os trechos de linhas e
os trechos de colunas que os peões separam, em que cada casa livre é uma aresta; O(n^3) para um tabuleiro de n
x n.

### URI 2014: Grupos Sanguineos

Grupos sanguíneos são conjuntos de antígenos, num mundo com N pais, N alelos em cada indivíduo e N antígenos,
até 100. Um alelo carrega um antígeno ou nenhum, e um filho recebe um alelo de cada pai. Dados os grupos dos
pais, a resposta para cada um de até 40 grupos é se um filho pode tê-lo.

**Técnica:** emparelhamento bipartido com caminhos aumentantes, entre os antígenos do grupo perguntado e os
pais que os têm; o grupo vazio só precisa que nenhum pai tenha todos os antígenos. O(q n^3) para q grupos e n
pais.

### UVa 11380: Down Went The Titanic

Um mapa de até 30 x 30 posições mostra pessoas em cima de gelo flutuante, água que ninguém atravessa, gelo
flutuante que afunda atrás da primeira pessoa que sai dele, icebergs por onde dá para passar mas não ficar, e
madeiras grandes onde P pessoas podem ficar. As pessoas andam nas quatro direções, e um gelo ou um iceberg
aguenta uma de cada vez. A resposta é o maior número de pessoas que terminam numa madeira.

**Técnica:** fluxo máximo com o algoritmo de Dinic, com cada posição dividida em uma entrada e uma saída para
que o gelo deixe passar uma pessoa; O(E f) para E arestas e f pessoas.

### URI 2914: Procurando pelo Fator de Risco

Cada uma de até 50 000 perguntas dá N e K, até 100 000, e quer saber quantos números de 2 a N não têm divisor
primo maior que K.

**Técnica:** árvore de Fenwick sobre o maior divisor primo de cada número, achado com um crivo, e as perguntas
respondidas em ordem de N; O(m log m + q log q) para números até m e q perguntas.

O [README do trabalho](../README.pt-BR.md) descreve as doze listas e as aulas, e o [índice de
técnicas](../../../competitive-programming/techniques/README.pt-BR.md) lista estes arquivos por técnica. Na
raiz do repositório, os testes do trabalho rodam com:

```sh
./run algorithms-and-data-structures/advanced-programming-techniques test
```
