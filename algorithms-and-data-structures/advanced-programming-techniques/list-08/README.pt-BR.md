[English](README.md) · **Português**

# Lista 8: Dijkstra, Bellman-Ford e Floyd-Warshall

A 8ª lista de problemas de [técnicas avançadas de programação](../README.pt-BR.md), sobre Dijkstra,
Bellman-Ford e Floyd-Warshall. Cada número leva à página do problema no seu juiz, onde está o texto dele; um
arquivo tem no nome o seu juiz e o número do seu problema.

| Juiz | Problema | Título na lista | Arquivo | Estado | Casos de teste |
|---|---|---|---|---|---|
| URI | [1148](https://judge.beecrowd.com/en/problems/view/1148) | Países em Guerra | [`uri_1148.cpp`](uri_1148.cpp) | solução | 1 |
| URI | [1391](https://judge.beecrowd.com/en/problems/view/1391) | Quase Menor Caminho | [`uri_1391.cpp`](uri_1391.cpp) | solução | 2 |
| URI | [1423](https://judge.beecrowd.com/en/problems/view/1423) | A aventura de Super Mário | [`uri_1423.cpp`](uri_1423.cpp) | solução | 1 |
| URI | [1655](https://judge.beecrowd.com/en/problems/view/1655) | 106 Milhas Para Chicago | [`uri_1655.cpp`](uri_1655.cpp) | solução | 1 |
| URI | [1972](https://judge.beecrowd.com/en/problems/view/1972) | Nêmesis | [`uri_1972.cpp`](uri_1972.cpp) | solução | 2 |
| URI | [1972](https://judge.beecrowd.com/en/problems/view/1972) | Nêmesis | [`uri_1972_buckets.cpp`](uri_1972_buckets.cpp) | solução | 2 |

- Todo problema tem uma **solução**. As desta pasta têm casos de teste escritos para este repositório e uma
  comparação com força bruta em entradas sorteadas, menos a 1391, que só tem casos de teste, e não foram
  enviadas aos juízes.
- As páginas do beecrowd pedem login.

## Os problemas

O que cada problema pede, em palavras deste repositório; o texto completo está no juiz.

### URI 1148: Países em Guerra

Cartas entre até 500 cidades seguem acordos, cada um com um sentido e um tempo em horas. Entre duas cidades
que conseguem mandar cartas uma à outra, por qualquer rota, uma carta chega na hora. A resposta a cada uma de
até 100 perguntas é o menor tempo de uma cidade a outra, ou uma mensagem quando não há caminho.

**Técnica:** componentes fortemente conexas, para que cada país vire um vértice, e depois o algoritmo de
Dijkstra para cada pergunta; O(n^2) para uma pergunta sobre n cidades, com uma matriz em vez de fila de
prioridade porque todo par pode ter um acordo.

### URI 1423: A aventura de Super Mário

Um mapa tem até 50 vilas e 50 castelos ligados por ruas. A pé, cada unidade de comprimento leva uma unidade de
tempo. Botas mágicas percorrem até L unidades em tempo zero, no máximo K vezes, de um lugar a outro, e nunca
passam de um castelo. A resposta é o menor tempo do último castelo até a vila 1.

**Técnica:** o algoritmo de Floyd-Warshall por todos os lugares, para as caminhadas, e só pelas vilas, para as
corridas, e depois o melhor tempo até cada lugar com mais um uso das botas; O(n^3 + K n^2) para n lugares.

### URI 1655: 106 Milhas Para Chicago

Cada rua entre dois de até 100 cruzamentos tem uma chance, em porcentagem, de ser usada sem que ninguém seja
pego. A resposta é a chance do caminho mais seguro do primeiro cruzamento ao último, com seis casas decimais.

**Técnica:** o algoritmo de Dijkstra com produtos em vez de somas, que funciona porque nenhuma chance passa de
1; O(n^2) para n cruzamentos. O juiz aceita uma diferença de um milionésimo, e o teste também.

### URI 1972: Nêmesis

Num labirinto de até 500 x 500 posições há paredes, posições livres e posições com uma besta que custa de 1 a
9 de energia para vencer. A resposta é a menor energia de uma posição a outra, nas quatro direções, ou uma
palavra fixa quando não há caminho.

**Técnica:** o algoritmo de Dijkstra sobre as posições, com fila de prioridade; O(p log p) para p posições.

**Segunda solução:** [uri_1972_buckets.cpp](uri_1972_buckets.cpp) usa o algoritmo de Dijkstra com dez baldes
no lugar da fila de prioridade (algoritmo de Dial), O(p + e) para uma resposta e. Um passo custa no máximo 9,
então as posições abertas sempre cabem em dez energias seguidas. Na maior entrada ela levou 0,02 s, e
uri_1972.cpp levou 0,12 s: a mediana de cinco execuções, no container e num notebook ocupado, então só a
proporção diz alguma coisa.

O [README do trabalho](../README.pt-BR.md) descreve as doze listas e as aulas, e o [índice de
técnicas](../../../competitive-programming/techniques/README.pt-BR.md) lista estes arquivos por técnica. Na
raiz do repositório, os testes do trabalho rodam com:

```sh
./run algorithms-and-data-structures/advanced-programming-techniques test
```
