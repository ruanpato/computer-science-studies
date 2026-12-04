[English](README.md) · **Português**

# Índice de técnicas das soluções de problemas

Um índice das soluções de problemas de juízes deste repositório pela técnica que cada uma usa, dos
primeiros exercícios de entrada e aritmética a algoritmos gulosos, teoria dos números e caminhos mínimos.
Cada técnica tem uma ou duas frases sobre quando se aplica, e uma tabela lista cada problema com o seu juiz,
o seu número, a sua técnica e os seus arquivos em cada linguagem.

| | |
|---|---|
| Área | [Programação competitiva](../README.md) e [técnicas avançadas de programação](../../algorithms-and-data-structures/advanced-programming-techniques/README.pt-BR.md) |
| Linguagem e ferramentas | Markdown; Python 3, para o script que monta e confere o índice |
| Roda em | `python` |

## O que pede

- Ler cada solução dos [trabalhos do URI Online Judge](../uri-online-judge/README.pt-BR.md) e das
  [técnicas avançadas de programação](../../algorithms-and-data-structures/advanced-programming-techniques/README.pt-BR.md)
  e marcá-la com a sua técnica principal.
- Dar a cada técnica uma seção com links para os arquivos das soluções, e uma ou duas frases sobre quando
  ela se aplica.
- Acrescentar uma tabela por problema com o juiz, o número, a linguagem e a técnica.

## Índice

O índice cobre os 167 arquivos de código dos quatro trabalhos do URI e das doze listas e nove aulas de
técnicas avançadas de programação. Um arquivo aparece sob uma técnica quando o seu código a usa, ou quando
um comentário nele a nomeia; os esboços e rascunhos cujo código não indica uma técnica aparecem sob o tema
da sua lista. Um esboço é um arquivo que compila e ainda não resolve o seu problema; "não compila" marca os
rascunhos que as compilações deixam de lado.

<!-- build_index.py writes from here -->
### Entrada, saída e aritmética

Quando a resposta é uma fórmula da entrada: ler os valores, calcular e imprimir no formato exato que o problema pede, com o número de casas decimais que ele dá. A divisão inteira e o resto separam uma quantidade em unidades, como segundos em horas, minutos e segundos.

Soluções:

- URI 1001: [C++](../uri-online-judge/cpp/1001.cpp), [Pascal](../uri-online-judge/pascal/1001.pas), [Python](../uri-online-judge/python/1001.py)
- URI 1003: [C++](../uri-online-judge/cpp/1003.cpp), [Pascal](../uri-online-judge/pascal/1003.pas), [Python](../uri-online-judge/python/1003.py)
- URI 1004: [C++](../uri-online-judge/cpp/1004.cpp), [Pascal](../uri-online-judge/pascal/1004.pas), [Python](../uri-online-judge/python/1004.py)
- URI 1005: [C++](../uri-online-judge/cpp/1005.cpp), [Pascal](../uri-online-judge/pascal/1005.pas), [Python](../uri-online-judge/python/1005.py)
- URI 1006: [C++](../uri-online-judge/cpp/1006.cpp), [Pascal](../uri-online-judge/pascal/1006.pas), [Python](../uri-online-judge/python/1006.py)
- URI 1007: [C++](../uri-online-judge/cpp/1007.cpp), [Pascal](../uri-online-judge/pascal/1007.pas), [Python](../uri-online-judge/python/1007.py)
- URI 1008: [C++](../uri-online-judge/cpp/1008.cpp), [Pascal](../uri-online-judge/pascal/1008.pas), [Python](../uri-online-judge/python/1008.py)
- URI 1009: [C++](../uri-online-judge/cpp/1009.cpp), [Pascal](../uri-online-judge/pascal/1009.pas), [Python](../uri-online-judge/python/1009.py)
- URI 1010: [C++](../uri-online-judge/cpp/1010.cpp), [Pascal](../uri-online-judge/pascal/1010.pas), [Python](../uri-online-judge/python/1010.py)
- URI 1013: [C++](../uri-online-judge/cpp/1013.cpp), [Python](../uri-online-judge/python/1013.py)
- URI 1014: [C++](../uri-online-judge/cpp/1014.cpp), [Pascal](../uri-online-judge/pascal/1014.pas), [Python](../uri-online-judge/python/1014.py)
- URI 1016: [C++](../uri-online-judge/cpp/1016.cpp), [Pascal](../uri-online-judge/pascal/1016.pas), [Python](../uri-online-judge/python/1016.py)
- URI 1017: [C++](../uri-online-judge/cpp/1017.cpp), [Pascal](../uri-online-judge/pascal/1017.pas), [Python](../uri-online-judge/python/1017.py)
- URI 1019: [C++](../uri-online-judge/cpp/1019.cpp), [Python](../uri-online-judge/python/1019.py)
- URI 1020: [C++](../uri-online-judge/cpp/1020.cpp), [Python](../uri-online-judge/python/1020.py)
- URI 1578: [list-01/uri_1578.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-01/uri_1578.cpp)
- URI 1930: [C](../uri-online-judge/c/1930.c)
- URI 2749: [Python](../uri-online-judge/python/2749.py)

### Ad hoc: condições e laços

Quando o problema dá a sua própria regra e nenhuma técnica conhecida se encaixa: traduzir a regra em condições e laços, e testá-la nos limites da entrada, como o primeiro e o último valor.

Soluções:

- URI 1035: [Python](../uri-online-judge/python/1035.py)
- URI 1037: [Python](../uri-online-judge/python/1037.py)
- URI 1038: [Python](../uri-online-judge/python/1038.py)
- URI 1040: [Python](../uri-online-judge/python/1040.py)
- URI 1050: [C](../uri-online-judge/c/1050DDD.c)
- URI 1052: [C](../uri-online-judge/c/1052Month.c)
- URI 1059: [C](../uri-online-judge/c/1059.c)
- URI 1064: [C](../uri-online-judge/c/1064.c)
- URI 1065: [C](../uri-online-judge/c/1065.c)
- URI 1067: [C](../uri-online-judge/c/1067.c)
- URI 1078: [C](../uri-online-judge/c/1078.c)
- URI 1107: [list-01/uri_1107.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-01/uri_1107.cpp)
- URI 1145: [C](../uri-online-judge/c/1145.c)
- URI 1150: [C](../uri-online-judge/c/1150.c)
- URI 1266: [list-01/uri_1266.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-01/uri_1266.cpp)
- URI 1467: [list-01/uri_1467.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-01/uri_1467.cpp)
- URI 2717: [Python](../uri-online-judge/python/2717.py)
- URI 2766: [C](../uri-online-judge/c/2766.c)
- UVa 11498: [list-01/uva_11498.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-01/uva_11498.cpp)

### Matemática: sequências, fórmulas e contagem

Quando a resposta é uma soma, uma sequência, uma contagem ou a raiz de uma equação: escrever a fórmula fechada ou a recorrência, e cuidar dos casos que ela não cobre, como um discriminante negativo ou uma divisão por zero. Uma recorrência linear ou os passeios num grafo pequeno, para um número enorme de passos, saem da potência de uma matriz em O(log n) produtos. Combinações módulo um primo saem de fatoriais e dos inversos deles.

Soluções:

- URI 1036: [Python](../uri-online-judge/python/1036.py)
- URI 1115: [C](../uri-online-judge/c/1115.c)
- URI 1151: [C](../uri-online-judge/c/1151.c)
- URI 1153: [C](../uri-online-judge/c/1153.c)
- URI 1323: [list-10/uri_1323.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-10/uri_1323.cpp)
- URI 1474: [list-10/uri_1474.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-10/uri_1474.cpp)
- URI 1580: [list-10/uri_1580.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-10/uri_1580.cpp)
- URI 1687: [list-10/uri_1687.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-10/uri_1687.cpp)
- URI 1839: [list-10/uri_1839.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-10/uri_1839.cpp)
- URI 2066: [list-01/uri_2066.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-01/uri_2066.cpp)

Esboços e rascunhos:

- URI 1022: [C++](../uri-online-judge/cpp/1022.cpp) (esboço)

### Teoria dos números

Quando o problema trata de divisibilidade, primos ou frações: o crivo de Eratóstenes encontra todos os primos até um limite em O(n log log n), o algoritmo de Euclides dá o máximo divisor comum em O(log n), os dígitos de um número dizem se 3 o divide, e os dígitos binários de dois números dizem se um coeficiente binomial é par.

Soluções:

- URI 1165: [C](../uri-online-judge/c/1165.c)
- URI 1602: [list-11/uri_1602_bitset.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-11/uri_1602_bitset.cpp), [list-11/uri_1602_bool_array.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-11/uri_1602_bool_array.cpp)
- URI 1634: [list-11/uri_1634.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-11/uri_1634.cpp)
- URI 1904: [list-11/uri_1904.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-11/uri_1904.cpp)
- URI 1987: [C](../uri-online-judge/c/1987.c)

### Geometria

Quando a entrada é feita de pontos, medidas ou posições num tabuleiro: áreas, volumes e distâncias vêm de fórmulas, os sinais das coordenadas dão o quadrante de um ponto, e a envoltória convexa é o menor polígono convexo em volta de um conjunto de pontos.

Soluções:

- URI 1002: [C++](../uri-online-judge/cpp/1002.cpp), [Pascal](../uri-online-judge/pascal/1002.pas), [Python](../uri-online-judge/python/1002.py)
- URI 1011: [C++](../uri-online-judge/cpp/1011.cpp), [Pascal](../uri-online-judge/pascal/1011.pas), [Python](../uri-online-judge/python/1011.py)
- URI 1012: [C++](../uri-online-judge/cpp/1012.cpp), [Pascal](../uri-online-judge/pascal/1012.pas), [Python](../uri-online-judge/python/1012.py)
- URI 1015: [C++](../uri-online-judge/cpp/1015.cpp), [Pascal](../uri-online-judge/pascal/1015.pas), [Python](../uri-online-judge/python/1015.py)
- URI 1041: [Python](../uri-online-judge/python/1041.py)
- URI 2808: [C](../uri-online-judge/c/2808.c), [Pascal](../uri-online-judge/pascal/2808.pas)

Esboços e rascunhos:

- UVa 109: [lesson-09/uva_109.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/lesson-09/uva_109.cpp) (não compila)

### Cadeias de caracteres

Quando a entrada é texto: percorrer os caracteres uma vez com um índice, guardar o estado que a regra pede (dentro de uma palavra, dentro de uma marcação, a próxima caixa a usar) e ler linhas inteiras quando os espaços importam. Para procurar um padrão sem voltar no texto, o algoritmo de Knuth, Morris e Pratt guarda quanto dele já casou, em O(n + m); uma trie mantém juntas as palavras que começam igual.

Soluções:

- URI 1024: [C](../uri-online-judge/c/1024.c)
- URI 1127: [list-12/uri_1127.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-12/uri_1127.cpp)
- URI 1234: [C](../uri-online-judge/c/1234.c)
- URI 1235: [C](../uri-online-judge/c/1235.c)
- URI 1238: [C](../uri-online-judge/c/1238.c)
- URI 1239: [C](../uri-online-judge/c/1239.c)
- URI 1241: [C](../uri-online-judge/c/1241.c)
- URI 1272: [C](../uri-online-judge/c/1272.c)
- URI 1284: [list-12/uri_1284.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-12/uri_1284.cpp)
- URI 1406: [list-12/uri_1406.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-12/uri_1406.cpp)
- URI 2242: [C](../uri-online-judge/c/2242.c)
- URI 2765: [Python](../uri-online-judge/python/2765.py)
- UVa 11221: [list-01/uva_11221.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-01/uva_11221.cpp)

### Simulação

Quando o problema descreve um processo passo a passo e os passos são poucos: guardar o estado dele em variáveis e aplicar cada passo como está escrito, como um robô que vira à esquerda ou à direita.

Soluções:

- URI 1437: [C](../uri-online-judge/c/1437.c)
- UVa 161: [list-01/uva_161.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-01/uva_161.cpp)
- UVa 573: [list-01/uva_573.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-01/uva_573.cpp)
- UVa 10284: [list-01/uva_10284.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-01/uva_10284.cpp)

### Algoritmos gulosos

Quando escolher o melhor a cada passo leva à melhor resposta no todo, o que precisa ser mostrado em cada problema: a cédula de maior valor primeiro, ou o trabalho mais curto da fila primeiro, guardado numa fila de prioridade para que cada escolha custe O(log n).

Soluções:

- URI 1018: [C++](../uri-online-judge/cpp/1018.cpp), [Python](../uri-online-judge/python/1018.py)
- URI 1021: [C++](../uri-online-judge/cpp/1021.cpp), [Python](../uri-online-judge/python/1021.py)
- URI 1633: [lesson-01/uri_1633.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/lesson-01/uri_1633.cpp), [lesson-01/uri_1633_stdio.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/lesson-01/uri_1633_stdio.cpp)
- URI 1851: [list-02/uri_1851.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-02/uri_1851.cpp)
- UVa 10026: [list-04/uva_10026.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-04/uva_10026.cpp)

### Ordenação e seleção

Quando a resposta é a entrada numa ordem, ou os seus maiores elementos: ordenar em O(n log n), com uma chave ou uma comparação que traduz a ordem do problema, ou escolher o maior elemento k vezes quando k é pequeno.

Soluções:

- URI 2018: [list-02/uri_2018.py](../../algorithms-and-data-structures/advanced-programming-techniques/list-02/uri_2018.py)
- URI 2252: [C](../uri-online-judge/c/2252.c)

### Estruturas de dados: conjuntos, mapas, árvores de Fenwick e de segmentos

Quando as mesmas perguntas são feitas muitas vezes: um conjunto guarda valores distintos em ordem, um mapa conta ou agrupa por chave, os dois em O(log n) por operação, e uma árvore de Fenwick responde somas de prefixos e atualizações de um ponto em O(log n). Uma árvore de segmentos responde sobre qualquer intervalo, e muda um intervalo inteiro em O(log n) deixando a mudança nos nós que o cobrem até que alguém olhe abaixo deles.

Soluções:

- URI 1112: [list-03/uri_1112.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-03/uri_1112.cpp)
- URI 1215: [list-02/uri_1215.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-02/uri_1215.cpp)
- URI 1356: [list-11/uri_1356.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-11/uri_1356.cpp)
- URI 1477: [list-03/uri_1477.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-03/uri_1477.cpp)
- URI 1491: [list-12/uri_1491.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-12/uri_1491.cpp)
- URI 1587: [list-03/uri_1587.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-03/uri_1587.cpp)
- URI 1804: [lesson-02/uri_1804.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/lesson-02/uri_1804.cpp)
- URI 1861: [list-02/uri_1861_one_map.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-02/uri_1861_one_map.cpp), [list-02/uri_1861_two_maps.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-02/uri_1861_two_maps.cpp)
- URI 2914: [list-09/uri_2914.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-09/uri_2914.cpp)

### Grafos: caminhos mínimos

Quando a entrada é um grafo com pesos e a pergunta é o caminho mais barato entre vértices: o algoritmo de Dijkstra com fila de prioridade, em O((V + E) log V), para pesos que não são negativos; Bellman-Ford, em O(VE), quando podem ser; Floyd-Warshall, em O(V^3), para todos os pares de vértices.

Soluções:

- URI 1148: [list-08/uri_1148.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-08/uri_1148.cpp)
- URI 1391: [list-08/uri_1391.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-08/uri_1391.cpp)
- URI 1423: [list-08/uri_1423.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-08/uri_1423.cpp)
- URI 1655: [list-08/uri_1655.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-08/uri_1655.cpp)
- URI 1972: [list-08/uri_1972.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-08/uri_1972.cpp)

### Divisão e conquista

Quando uma entrada se divide em partes independentes do mesmo tipo, cujas respostas se juntam na resposta do todo: em muitos problemas cada nível da divisão faz um trabalho linear, e há O(log n) níveis quando as partes têm mais ou menos o mesmo tamanho.

Soluções:

- UVa 183: [list-04/uva_183.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-04/uva_183.cpp)

### Programação dinâmica

Quando a melhor resposta de uma entrada é feita das melhores respostas de entradas menores, e as mesmas entradas menores voltam muitas vezes: resolver cada uma uma vez só, guardar a resposta numa tabela, e preencher a tabela numa ordem que deixe pronta toda resposta de que se precisa. O custo é o número de posições vezes o trabalho de cada uma.

Soluções:

- URI 1203: [list-05/uri_1203.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-05/uri_1203.cpp)
- URI 1210: [list-05/uri_1210.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-05/uri_1210.cpp)
- URI 1475: [list-05/uri_1475.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-05/uri_1475.cpp)
- URI 1838: [list-05/uri_1838.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-05/uri_1838.cpp)
- URI 2017: [list-05/uri_2017.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-05/uri_2017.cpp)
- UVa 10131: [list-05/uva_10131.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-05/uva_10131.cpp)

### Grafos: buscas em largura e em profundidade

Quando a pergunta é o que se alcança, em quantos passos, ou o que mantém um grafo conexo: a busca em largura dá o menor número de arestas até cada vértice, e a busca em profundidade encontra componentes, ciclos, pontes e pontos de articulação, as duas em O(V + E). Os vértices podem ser estados, como uma posição num tabuleiro com as chaves que se tem.

Soluções:

- URI 1843: [list-04/uri_1843.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-04/uri_1843.cpp)
- URI 1908: [list-06/uri_1908.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-06/uri_1908.cpp)
- URI 1910: [list-06/uri_1910.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-06/uri_1910.cpp)
- URI 1954: [list-06/uri_1954.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-06/uri_1954.cpp)
- URI 1955: [list-06/uri_1955.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-06/uri_1955.cpp)
- UVa 10765: [list-06/uva_10765.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-06/uva_10765.cpp)

### Grafos: árvores geradoras e união e busca

Quando é preciso ligar tudo com o menor custo total, ou quando grupos se juntam ao longo do tempo: o algoritmo de Kruskal pega as arestas mais baratas que ligam dois grupos, em O(E log E) com união e busca, e o de Prim faz crescer uma árvore só, em O(V^2) sem heap, o que serve a um grafo completo. A maior aresta da árvore é também o menor limite que liga todos os vértices.

Soluções:

- URI 1298: [list-06/uri_1298.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-06/uri_1298.cpp)
- URI 1706: [list-06/uri_1706.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-06/uri_1706.cpp)
- URI 1835: [list-03/uri_1835.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-03/uri_1835.cpp)
- UVa 1174: [list-07/uva_1174.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-07/uva_1174.cpp)
- UVa 10147: [list-07/uva_10147.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-07/uva_10147.cpp)
- UVa 10369: [list-07/uva_10369.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-07/uva_10369.cpp)
- UVa 10600: [list-07/uva_10600.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-07/uva_10600.cpp)

### Grafos: fluxos, cortes e emparelhamentos

Quando coisas são distribuídas em lugares com espaço limitado, ou uma rede tem capacidades: um emparelhamento bipartido por caminhos aumentantes custa O(VE), e o algoritmo de Dinic encontra um fluxo máximo por níveis de caminhos mínimos. Um limite num vértice vira uma aresta entre a entrada e a saída dele, e custos nas arestas pedem o caminho aumentante mais barato. Para dividir um grafo em dois com o menor número de arestas entre as partes, sem origem nem destino dados, o algoritmo de Stoer e Wagner custa O(V^3).

Soluções:

- URI 1362: [list-09/uri_1362.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-09/uri_1362.cpp)
- URI 1447: [list-09/uri_1447.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-09/uri_1447.cpp)
- URI 1490: [list-09/uri_1490.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-09/uri_1490.cpp)
- URI 1859: [list-12/uri_1859.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-12/uri_1859.cpp)
- URI 2014: [list-09/uri_2014.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-09/uri_2014.cpp)
- UVa 11380: [list-09/uva_11380.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-09/uva_11380.cpp)

### Esboços e rascunhos por lista

Arquivos das listas cujo código não indica uma técnica, sob o tema da sua lista.

| Lista | Tema da lista | Arquivos |
|---|---|---|
| [list-10](../../algorithms-and-data-structures/advanced-programming-techniques/list-10) | não informado | [URI 1475](../../algorithms-and-data-structures/advanced-programming-techniques/list-10/uri_1475.cpp) |
| [list-12](../../algorithms-and-data-structures/advanced-programming-techniques/list-12) | não informado | [URI 1904](../../algorithms-and-data-structures/advanced-programming-techniques/list-12/uri_1904.cpp) |

### Índice por problema

| Juiz | Problema | Técnica | Linguagens | Arquivos |
|---|---|---|---|---|
| URI | 1001 | Entrada, saída e aritmética | C++, Pascal, Python | [C++](../uri-online-judge/cpp/1001.cpp), [Pascal](../uri-online-judge/pascal/1001.pas), [Python](../uri-online-judge/python/1001.py) |
| URI | 1002 | Geometria | C++, Pascal, Python | [C++](../uri-online-judge/cpp/1002.cpp), [Pascal](../uri-online-judge/pascal/1002.pas), [Python](../uri-online-judge/python/1002.py) |
| URI | 1003 | Entrada, saída e aritmética | C++, Pascal, Python | [C++](../uri-online-judge/cpp/1003.cpp), [Pascal](../uri-online-judge/pascal/1003.pas), [Python](../uri-online-judge/python/1003.py) |
| URI | 1004 | Entrada, saída e aritmética | C++, Pascal, Python | [C++](../uri-online-judge/cpp/1004.cpp), [Pascal](../uri-online-judge/pascal/1004.pas), [Python](../uri-online-judge/python/1004.py) |
| URI | 1005 | Entrada, saída e aritmética | C++, Pascal, Python | [C++](../uri-online-judge/cpp/1005.cpp), [Pascal](../uri-online-judge/pascal/1005.pas), [Python](../uri-online-judge/python/1005.py) |
| URI | 1006 | Entrada, saída e aritmética | C++, Pascal, Python | [C++](../uri-online-judge/cpp/1006.cpp), [Pascal](../uri-online-judge/pascal/1006.pas), [Python](../uri-online-judge/python/1006.py) |
| URI | 1007 | Entrada, saída e aritmética | C++, Pascal, Python | [C++](../uri-online-judge/cpp/1007.cpp), [Pascal](../uri-online-judge/pascal/1007.pas), [Python](../uri-online-judge/python/1007.py) |
| URI | 1008 | Entrada, saída e aritmética | C++, Pascal, Python | [C++](../uri-online-judge/cpp/1008.cpp), [Pascal](../uri-online-judge/pascal/1008.pas), [Python](../uri-online-judge/python/1008.py) |
| URI | 1009 | Entrada, saída e aritmética | C++, Pascal, Python | [C++](../uri-online-judge/cpp/1009.cpp), [Pascal](../uri-online-judge/pascal/1009.pas), [Python](../uri-online-judge/python/1009.py) |
| URI | 1010 | Entrada, saída e aritmética | C++, Pascal, Python | [C++](../uri-online-judge/cpp/1010.cpp), [Pascal](../uri-online-judge/pascal/1010.pas), [Python](../uri-online-judge/python/1010.py) |
| URI | 1011 | Geometria | C++, Pascal, Python | [C++](../uri-online-judge/cpp/1011.cpp), [Pascal](../uri-online-judge/pascal/1011.pas), [Python](../uri-online-judge/python/1011.py) |
| URI | 1012 | Geometria | C++, Pascal, Python | [C++](../uri-online-judge/cpp/1012.cpp), [Pascal](../uri-online-judge/pascal/1012.pas), [Python](../uri-online-judge/python/1012.py) |
| URI | 1013 | Entrada, saída e aritmética | C++, Python | [C++](../uri-online-judge/cpp/1013.cpp), [Python](../uri-online-judge/python/1013.py) |
| URI | 1014 | Entrada, saída e aritmética | C++, Pascal, Python | [C++](../uri-online-judge/cpp/1014.cpp), [Pascal](../uri-online-judge/pascal/1014.pas), [Python](../uri-online-judge/python/1014.py) |
| URI | 1015 | Geometria | C++, Pascal, Python | [C++](../uri-online-judge/cpp/1015.cpp), [Pascal](../uri-online-judge/pascal/1015.pas), [Python](../uri-online-judge/python/1015.py) |
| URI | 1016 | Entrada, saída e aritmética | C++, Pascal, Python | [C++](../uri-online-judge/cpp/1016.cpp), [Pascal](../uri-online-judge/pascal/1016.pas), [Python](../uri-online-judge/python/1016.py) |
| URI | 1017 | Entrada, saída e aritmética | C++, Pascal, Python | [C++](../uri-online-judge/cpp/1017.cpp), [Pascal](../uri-online-judge/pascal/1017.pas), [Python](../uri-online-judge/python/1017.py) |
| URI | 1018 | Algoritmos gulosos | C++, Python | [C++](../uri-online-judge/cpp/1018.cpp), [Python](../uri-online-judge/python/1018.py) |
| URI | 1019 | Entrada, saída e aritmética | C++, Python | [C++](../uri-online-judge/cpp/1019.cpp), [Python](../uri-online-judge/python/1019.py) |
| URI | 1020 | Entrada, saída e aritmética | C++, Python | [C++](../uri-online-judge/cpp/1020.cpp), [Python](../uri-online-judge/python/1020.py) |
| URI | 1021 | Algoritmos gulosos | C++, Python | [C++](../uri-online-judge/cpp/1021.cpp), [Python](../uri-online-judge/python/1021.py) |
| URI | 1022 | Matemática: sequências, fórmulas e contagem | C++ | [C++](../uri-online-judge/cpp/1022.cpp) (esboço) |
| URI | 1024 | Cadeias de caracteres | C | [C](../uri-online-judge/c/1024.c) |
| URI | 1035 | Ad hoc: condições e laços | Python | [Python](../uri-online-judge/python/1035.py) |
| URI | 1036 | Matemática: sequências, fórmulas e contagem | Python | [Python](../uri-online-judge/python/1036.py) |
| URI | 1037 | Ad hoc: condições e laços | Python | [Python](../uri-online-judge/python/1037.py) |
| URI | 1038 | Ad hoc: condições e laços | Python | [Python](../uri-online-judge/python/1038.py) |
| URI | 1040 | Ad hoc: condições e laços | Python | [Python](../uri-online-judge/python/1040.py) |
| URI | 1041 | Geometria | Python | [Python](../uri-online-judge/python/1041.py) |
| URI | 1050 | Ad hoc: condições e laços | C | [C](../uri-online-judge/c/1050DDD.c) |
| URI | 1052 | Ad hoc: condições e laços | C | [C](../uri-online-judge/c/1052Month.c) |
| URI | 1059 | Ad hoc: condições e laços | C | [C](../uri-online-judge/c/1059.c) |
| URI | 1064 | Ad hoc: condições e laços | C | [C](../uri-online-judge/c/1064.c) |
| URI | 1065 | Ad hoc: condições e laços | C | [C](../uri-online-judge/c/1065.c) |
| URI | 1067 | Ad hoc: condições e laços | C | [C](../uri-online-judge/c/1067.c) |
| URI | 1078 | Ad hoc: condições e laços | C | [C](../uri-online-judge/c/1078.c) |
| URI | 1107 | Ad hoc: condições e laços | C++ | [list-01/uri_1107.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-01/uri_1107.cpp) |
| URI | 1112 | Estruturas de dados: conjuntos, mapas, árvores de Fenwick e de segmentos | C++ | [list-03/uri_1112.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-03/uri_1112.cpp) |
| URI | 1115 | Matemática: sequências, fórmulas e contagem | C | [C](../uri-online-judge/c/1115.c) |
| URI | 1127 | Cadeias de caracteres | C++ | [list-12/uri_1127.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-12/uri_1127.cpp) |
| URI | 1145 | Ad hoc: condições e laços | C | [C](../uri-online-judge/c/1145.c) |
| URI | 1148 | Grafos: caminhos mínimos | C++ | [list-08/uri_1148.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-08/uri_1148.cpp) |
| URI | 1150 | Ad hoc: condições e laços | C | [C](../uri-online-judge/c/1150.c) |
| URI | 1151 | Matemática: sequências, fórmulas e contagem | C | [C](../uri-online-judge/c/1151.c) |
| URI | 1153 | Matemática: sequências, fórmulas e contagem | C | [C](../uri-online-judge/c/1153.c) |
| URI | 1165 | Teoria dos números | C | [C](../uri-online-judge/c/1165.c) |
| URI | 1203 | Programação dinâmica | C++ | [list-05/uri_1203.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-05/uri_1203.cpp) |
| URI | 1210 | Programação dinâmica | C++ | [list-05/uri_1210.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-05/uri_1210.cpp) |
| URI | 1215 | Estruturas de dados: conjuntos, mapas, árvores de Fenwick e de segmentos | C++ | [list-02/uri_1215.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-02/uri_1215.cpp) |
| URI | 1234 | Cadeias de caracteres | C | [C](../uri-online-judge/c/1234.c) |
| URI | 1235 | Cadeias de caracteres | C | [C](../uri-online-judge/c/1235.c) |
| URI | 1238 | Cadeias de caracteres | C | [C](../uri-online-judge/c/1238.c) |
| URI | 1239 | Cadeias de caracteres | C | [C](../uri-online-judge/c/1239.c) |
| URI | 1241 | Cadeias de caracteres | C | [C](../uri-online-judge/c/1241.c) |
| URI | 1266 | Ad hoc: condições e laços | C++ | [list-01/uri_1266.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-01/uri_1266.cpp) |
| URI | 1272 | Cadeias de caracteres | C | [C](../uri-online-judge/c/1272.c) |
| URI | 1284 | Cadeias de caracteres | C++ | [list-12/uri_1284.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-12/uri_1284.cpp) |
| URI | 1298 | Grafos: árvores geradoras e união e busca | C++ | [list-06/uri_1298.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-06/uri_1298.cpp) |
| URI | 1323 | Matemática: sequências, fórmulas e contagem | C++ | [list-10/uri_1323.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-10/uri_1323.cpp) |
| URI | 1356 | Estruturas de dados: conjuntos, mapas, árvores de Fenwick e de segmentos | C++ | [list-11/uri_1356.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-11/uri_1356.cpp) |
| URI | 1362 | Grafos: fluxos, cortes e emparelhamentos | C++ | [list-09/uri_1362.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-09/uri_1362.cpp) |
| URI | 1391 | Grafos: caminhos mínimos | C++ | [list-08/uri_1391.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-08/uri_1391.cpp) |
| URI | 1406 | Cadeias de caracteres | C++ | [list-12/uri_1406.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-12/uri_1406.cpp) |
| URI | 1423 | Grafos: caminhos mínimos | C++ | [list-08/uri_1423.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-08/uri_1423.cpp) |
| URI | 1437 | Simulação | C | [C](../uri-online-judge/c/1437.c) |
| URI | 1447 | Grafos: fluxos, cortes e emparelhamentos | C++ | [list-09/uri_1447.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-09/uri_1447.cpp) |
| URI | 1467 | Ad hoc: condições e laços | C++ | [list-01/uri_1467.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-01/uri_1467.cpp) |
| URI | 1474 | Matemática: sequências, fórmulas e contagem | C++ | [list-10/uri_1474.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-10/uri_1474.cpp) |
| URI | 1475 | Programação dinâmica; tema da lista: não informado | C++ | [list-05/uri_1475.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-05/uri_1475.cpp), [list-10/uri_1475.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-10/uri_1475.cpp) (esboço) |
| URI | 1477 | Estruturas de dados: conjuntos, mapas, árvores de Fenwick e de segmentos | C++ | [list-03/uri_1477.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-03/uri_1477.cpp) |
| URI | 1490 | Grafos: fluxos, cortes e emparelhamentos | C++ | [list-09/uri_1490.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-09/uri_1490.cpp) |
| URI | 1491 | Estruturas de dados: conjuntos, mapas, árvores de Fenwick e de segmentos | C++ | [list-12/uri_1491.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-12/uri_1491.cpp) |
| URI | 1578 | Entrada, saída e aritmética | C++ | [list-01/uri_1578.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-01/uri_1578.cpp) |
| URI | 1580 | Matemática: sequências, fórmulas e contagem | C++ | [list-10/uri_1580.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-10/uri_1580.cpp) |
| URI | 1587 | Estruturas de dados: conjuntos, mapas, árvores de Fenwick e de segmentos | C++ | [list-03/uri_1587.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-03/uri_1587.cpp) |
| URI | 1602 | Teoria dos números | C++ | [list-11/uri_1602_bitset.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-11/uri_1602_bitset.cpp), [list-11/uri_1602_bool_array.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-11/uri_1602_bool_array.cpp) |
| URI | 1633 | Algoritmos gulosos | C++ | [lesson-01/uri_1633.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/lesson-01/uri_1633.cpp), [lesson-01/uri_1633_stdio.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/lesson-01/uri_1633_stdio.cpp) |
| URI | 1634 | Teoria dos números | C++ | [list-11/uri_1634.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-11/uri_1634.cpp) |
| URI | 1655 | Grafos: caminhos mínimos | C++ | [list-08/uri_1655.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-08/uri_1655.cpp) |
| URI | 1687 | Matemática: sequências, fórmulas e contagem | C++ | [list-10/uri_1687.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-10/uri_1687.cpp) |
| URI | 1706 | Grafos: árvores geradoras e união e busca | C++ | [list-06/uri_1706.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-06/uri_1706.cpp) |
| URI | 1804 | Estruturas de dados: conjuntos, mapas, árvores de Fenwick e de segmentos | C++ | [lesson-02/uri_1804.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/lesson-02/uri_1804.cpp) |
| URI | 1835 | Grafos: árvores geradoras e união e busca | C++ | [list-03/uri_1835.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-03/uri_1835.cpp) |
| URI | 1838 | Programação dinâmica | C++ | [list-05/uri_1838.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-05/uri_1838.cpp) |
| URI | 1839 | Matemática: sequências, fórmulas e contagem | C++ | [list-10/uri_1839.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-10/uri_1839.cpp) |
| URI | 1843 | Grafos: buscas em largura e em profundidade | C++ | [list-04/uri_1843.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-04/uri_1843.cpp) |
| URI | 1851 | Algoritmos gulosos | C++ | [list-02/uri_1851.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-02/uri_1851.cpp) |
| URI | 1859 | Grafos: fluxos, cortes e emparelhamentos | C++ | [list-12/uri_1859.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-12/uri_1859.cpp) |
| URI | 1861 | Estruturas de dados: conjuntos, mapas, árvores de Fenwick e de segmentos | C++ | [list-02/uri_1861_one_map.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-02/uri_1861_one_map.cpp), [list-02/uri_1861_two_maps.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-02/uri_1861_two_maps.cpp) |
| URI | 1904 | Teoria dos números; tema da lista: não informado | C++ | [list-11/uri_1904.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-11/uri_1904.cpp), [list-12/uri_1904.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-12/uri_1904.cpp) (esboço) |
| URI | 1908 | Grafos: buscas em largura e em profundidade | C++ | [list-06/uri_1908.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-06/uri_1908.cpp) |
| URI | 1910 | Grafos: buscas em largura e em profundidade | C++ | [list-06/uri_1910.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-06/uri_1910.cpp) |
| URI | 1930 | Entrada, saída e aritmética | C | [C](../uri-online-judge/c/1930.c) |
| URI | 1954 | Grafos: buscas em largura e em profundidade | C++ | [list-06/uri_1954.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-06/uri_1954.cpp) |
| URI | 1955 | Grafos: buscas em largura e em profundidade | C++ | [list-06/uri_1955.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-06/uri_1955.cpp) |
| URI | 1972 | Grafos: caminhos mínimos | C++ | [list-08/uri_1972.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-08/uri_1972.cpp) |
| URI | 1987 | Teoria dos números | C | [C](../uri-online-judge/c/1987.c) |
| URI | 2014 | Grafos: fluxos, cortes e emparelhamentos | C++ | [list-09/uri_2014.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-09/uri_2014.cpp) |
| URI | 2017 | Programação dinâmica | C++ | [list-05/uri_2017.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-05/uri_2017.cpp) |
| URI | 2018 | Ordenação e seleção | Python | [list-02/uri_2018.py](../../algorithms-and-data-structures/advanced-programming-techniques/list-02/uri_2018.py) |
| URI | 2066 | Matemática: sequências, fórmulas e contagem | C++ | [list-01/uri_2066.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-01/uri_2066.cpp) |
| URI | 2242 | Cadeias de caracteres | C | [C](../uri-online-judge/c/2242.c) |
| URI | 2252 | Ordenação e seleção | C | [C](../uri-online-judge/c/2252.c) |
| URI | 2717 | Ad hoc: condições e laços | Python | [Python](../uri-online-judge/python/2717.py) |
| URI | 2749 | Entrada, saída e aritmética | Python | [Python](../uri-online-judge/python/2749.py) |
| URI | 2765 | Cadeias de caracteres | Python | [Python](../uri-online-judge/python/2765.py) |
| URI | 2766 | Ad hoc: condições e laços | C | [C](../uri-online-judge/c/2766.c) |
| URI | 2808 | Geometria | C, Pascal | [C](../uri-online-judge/c/2808.c), [Pascal](../uri-online-judge/pascal/2808.pas) |
| URI | 2914 | Estruturas de dados: conjuntos, mapas, árvores de Fenwick e de segmentos | C++ | [list-09/uri_2914.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-09/uri_2914.cpp) |
| UVa | 109 | Geometria | C++ | [lesson-09/uva_109.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/lesson-09/uva_109.cpp) (não compila) |
| UVa | 161 | Simulação | C++ | [list-01/uva_161.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-01/uva_161.cpp) |
| UVa | 183 | Divisão e conquista | C++ | [list-04/uva_183.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-04/uva_183.cpp) |
| UVa | 573 | Simulação | C++ | [list-01/uva_573.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-01/uva_573.cpp) |
| UVa | 1174 | Grafos: árvores geradoras e união e busca | C++ | [list-07/uva_1174.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-07/uva_1174.cpp) |
| UVa | 10026 | Algoritmos gulosos | C++ | [list-04/uva_10026.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-04/uva_10026.cpp) |
| UVa | 10131 | Programação dinâmica | C++ | [list-05/uva_10131.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-05/uva_10131.cpp) |
| UVa | 10147 | Grafos: árvores geradoras e união e busca | C++ | [list-07/uva_10147.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-07/uva_10147.cpp) |
| UVa | 10284 | Simulação | C++ | [list-01/uva_10284.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-01/uva_10284.cpp) |
| UVa | 10369 | Grafos: árvores geradoras e união e busca | C++ | [list-07/uva_10369.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-07/uva_10369.cpp) |
| UVa | 10600 | Grafos: árvores geradoras e união e busca | C++ | [list-07/uva_10600.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-07/uva_10600.cpp) |
| UVa | 10765 | Grafos: buscas em largura e em profundidade | C++ | [list-06/uva_10765.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-06/uva_10765.cpp) |
| UVa | 11221 | Cadeias de caracteres | C++ | [list-01/uva_11221.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-01/uva_11221.cpp) |
| UVa | 11380 | Grafos: fluxos, cortes e emparelhamentos | C++ | [list-09/uva_11380.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-09/uva_11380.cpp) |
| UVa | 11498 | Ad hoc: condições e laços | C++ | [list-01/uva_11498.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-01/uva_11498.cpp) |
<!-- build_index.py writes up to here -->

## Como rodar

### Em container

Na raiz do repositório (veja o [guia de execução](../../docs/running.pt-BR.md) para a primeira
configuração):

```sh
./run competitive-programming/techniques test     # confere as marcações, a parte gerada e os links
./run competitive-programming/techniques shell    # abre um shell na mesma imagem
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos.

Para mudar o índice, edite o [index.toml](index.toml) e rode `python3 build_index.py` nesta pasta, que
grava a parte gerada dos dois READMEs.

### Nativo

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | Python 3.11 ou mais novo | `python3 build_index.py --check` |
| macOS | Python 3.11 ou mais novo | `python3 build_index.py --check` |
| Windows | Python 3.11 ou mais novo | `py build_index.py --check` |

Os comandos nativos foram conferidos no Linux, dentro do container, e não no macOS nem no Windows.

### Exemplo

```text
$ python3 build_index.py --check
165 files indexed, every link resolves and both READMEs are up to date.
```

## Conceitos

Cada técnica do índice tem uma ou duas frases sobre quando se aplica. Para as buscas em grafos e as
árvores geradoras que as listas de grafos de técnicas avançadas de programação estudam, a explicação
completa está em [Grafos](../../algorithms-and-data-structures/notes/graphs.pt-BR.md). As outras técnicas
ainda não têm um texto de conceitos próprio neste repositório.

## Testes

```sh
./run competitive-programming/techniques test
```

`python3 build_index.py --check` falha, e diz por quê, quando:

- um arquivo de solução das pastas indexadas não está em nenhuma técnica nem em nenhuma lista;
- um arquivo citado no [index.toml](index.toml) não existe, ou está em duas técnicas;
- a parte gerada do `README.md` ou do `README.pt-BR.md` difere do que o script grava;
- um link relativo de um dos READMEs aponta para um arquivo ou uma pasta que não existe.

O teste do trabalho depois roda `ruff check` e `ruff format --check` no script.

## Limitações

- Cada arquivo tem uma técnica principal. Uma solução que também usa outra, como as filas de prioridade
  das soluções gulosas, aparece só sob a técnica principal.
- As marcações vêm da leitura do código. Esboços e rascunhos não têm código para ler, então ficam no lugar
  que um comentário neles ou o tema da sua lista indica; as listas 10 a 12 não informam tema.
- O índice não traz os títulos dos problemas, e aponta para os arquivos deste repositório, não para os
  juízes.
- A técnica de uma solução nova tem de ser acrescentada à mão no `index.toml`; a conferência só avisa que
  ela falta.

## Além do enunciado

- `build_index.py` grava a parte gerada dos dois READMEs a partir de um arquivo só de marcações, o
  `index.toml`, em vez de comentários de marcação em cada solução, e confere o índice a cada teste: rode
  `python3 build_index.py` depois de editar o `index.toml`.
