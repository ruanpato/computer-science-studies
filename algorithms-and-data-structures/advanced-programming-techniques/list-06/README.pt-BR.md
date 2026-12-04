[English](README.md) · **Português**

# Lista 6: BFS, DFS e Dijkstra

A 6ª lista de problemas de [técnicas avançadas de programação](../README.pt-BR.md), sobre BFS, DFS e Dijkstra.
Cada número leva à página do problema no seu juiz, onde está o texto dele; um arquivo tem no nome o seu juiz e
o número do seu problema.

| Juiz | Problema | Título na lista | Arquivo | Estado | Casos de teste |
|---|---|---|---|---|---|
| URI | [1298](https://judge.beecrowd.com/en/problems/view/1298) | Corrija o labirinto | [`uri_1298.cpp`](uri_1298.cpp) | solução | 1 |
| URI | [1706](https://judge.beecrowd.com/en/problems/view/1706) | Pontes Mágicas | [`uri_1706.cpp`](uri_1706.cpp) | solução | 1 |
| URI | [1908](https://judge.beecrowd.com/en/problems/view/1908) | Multicampi | [`uri_1908.cpp`](uri_1908.cpp) | solução | 2 |
| URI | [1910](https://judge.beecrowd.com/en/problems/view/1910) | Ajude Clotilde | [`uri_1910.cpp`](uri_1910.cpp) | solução | 1 |
| URI | [1954](https://judge.beecrowd.com/en/problems/view/1954) | Caminhos Evolucionários Possíveis | [`uri_1954.cpp`](uri_1954.cpp) | solução | 3 |
| URI | [1955](https://judge.beecrowd.com/en/problems/view/1955) | See Word | [`uri_1955.cpp`](uri_1955.cpp) | solução | 3 |
| UVa | [10765](https://onlinejudge.org/external/107/10765.pdf) | Doves and bombs | [`uva_10765.cpp`](uva_10765.cpp) | solução | 1 |

- Uma **solução** resolve o seu problema; um **esboço** é um `main` que devolve na hora; um arquivo que **não
  compila** fica fora da compilação pelo nome; **sem arquivo** quer dizer que a lista dá o problema e esta
  pasta não tem arquivo para ele.
- Os links foram escritos a partir do número de cada problema; os do UVa abrem o PDF do problema, e os do
  beecrowd não foram abertos um a um.

## Os problemas

O que cada problema pede, em palavras deste repositório; o texto completo está no juiz.

### URI 1298: Corrija o labirinto

Um tanque é uma malha de 2N linhas e 2N + 1 colunas de células, com barreiras de dois metros em pontos fixos,
em que cada uma pode ficar na vertical ou na horizontal. Uma máquina precisa ir da célula de cima à esquerda
até a de baixo à esquerda passando por cada célula exatamente uma vez. A resposta é o menor número de
barreiras a virar, para N até 300.

**Técnica:** árvore geradora, com união e busca: uma barreira é uma aresta de um de dois grafos, cada um o
dual do outro, conforme a posição dela, e a máquina passa quando as do primeiro grafo formam uma árvore
geradora. O programa mantém tantas delas quantas cabem numa floresta; O(N^2) barreiras, cada uma com duas
buscas de tempo quase constante.

### URI 1706: Pontes Mágicas

Até 1000 torres tocam um de dois sons, A ou B, e tocar numa ponte entre duas torres muda o som das duas. A
pergunta é se alguns toques deixam todas as torres no A. São até 4000 pontes.

**Técnica:** paridade em cada parte conexa, com união e busca: um toque nunca muda se o número de torres no B
de uma parte é ímpar, e um número par vai a zero de duas em duas; O(n + m log n) para n torres e m pontes.

### URI 1908: Multicampi

Até 1000 linhas de transporte vão e voltam por até 100 lugares cada, de um total de 10 000. Um passe é pago ao
embarcar numa linha, seja qual for a distância. A resposta é o menor número de passes do lugar 1 até o último,
que sempre pode ser alcançado.

**Técnica:** busca em largura num grafo cujos vértices são os lugares e as linhas, para que cada linha seja
aberta uma vez em vez de ligar os seus lugares dois a dois; O(n + s) para n lugares e s paradas.

### URI 1910: Ajude Clotilde

Um controle remoto vai de um canal para o seguinte, o anterior, o dobro ou o triplo do número dele, ou a
metade de um número par. Os canais vão de 1 a 100 000, e até 100 deles não podem aparecer no caminho. A
resposta é o menor número de toques de um canal a outro, ou -1.

**Técnica:** busca em largura sobre os canais, em que cada botão é uma aresta; O(c) para c canais.

### URI 1954: Caminhos Evolucionários Possíveis

Arcos dizem quais de até 100 000 indivíduos podem ser pais de quais. Dois indivíduos são da mesma espécie
quando cada um pode ser ancestral do outro. A resposta é o número de caminhos de espécies da do indivíduo S
até a do indivíduo T, módulo 10^9 + 7, com até um milhão de arcos.

**Técnica:** componentes fortemente conexas com o algoritmo de Kosaraju, que as encontra em ordem topológica,
e depois uma soma sobre os arcos entre duas espécies, cada um contado uma vez; O(n + m log m) para n
indivíduos e m arcos. As buscas têm a sua própria pilha, para caminhos de 100 000 vértices.

### URI 1955: See Word

Uma tabela diz quais pares de até 1000 orcas têm um dialeto em comum. A pergunta é se elas cabem em dois
tanques de modo que duas orcas quaisquer do mesmo tanque tenham um.

**Técnica:** duas cores por busca em largura, no grafo dos pares que não têm nada em comum; O(n^2) para n
orcas.

### UVa 10765: Doves and bombs

Uma rede ferroviária conexa tem até 10 000 estações com no máximo 10 linhas cada. O valor de uma estação é o
número de partes separadas em que a rede se divide sem ela. A resposta são as m estações de maior valor, com o
valor de cada uma, e o menor número primeiro entre estações empatadas.

**Técnica:** pontos de articulação por busca em profundidade: uma subárvore que não alcança nada acima de uma
estação vira uma parte separada sem ela; O(n + e + n log n) para n estações e e linhas.

O [README do trabalho](../README.pt-BR.md) descreve as doze listas e as aulas, e o [índice de
técnicas](../../../competitive-programming/techniques/README.pt-BR.md) lista estes arquivos por técnica. Na
raiz do repositório, os testes do trabalho rodam com:

```sh
./run algorithms-and-data-structures/advanced-programming-techniques test
```
