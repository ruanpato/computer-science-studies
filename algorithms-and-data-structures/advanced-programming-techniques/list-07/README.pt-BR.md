[English](README.md) · **Português**

# Lista 7: grafos

A 7ª lista de problemas de [técnicas avançadas de programação](../README.pt-BR.md), sobre grafos. Cada número
leva à página do problema no seu juiz, onde está o texto dele; um arquivo tem no nome o seu juiz e o número do
seu problema.

| Juiz | Problema | Título na lista | Arquivo | Estado | Casos de teste |
|---|---|---|---|---|---|
| UVa | [1174](https://onlinejudge.org/external/11/1174.pdf) | IP-TV | [`uva_1174.cpp`](uva_1174.cpp) | solução | 1 |
| UVa | [10147](https://onlinejudge.org/external/101/10147.pdf) | Highways | [`uva_10147.cpp`](uva_10147.cpp) | solução | 1 |
| UVa | [10369](https://onlinejudge.org/external/103/10369.pdf) | Artic Network | [`uva_10369.cpp`](uva_10369.cpp) | solução | 1 |
| UVa | [10369](https://onlinejudge.org/external/103/10369.pdf) | Artic Network | [`uva_10369_prim.cpp`](uva_10369_prim.cpp) | solução | 1 |
| UVa | [10600](https://onlinejudge.org/external/106/10600.pdf) | ACM Contest and Blackout | [`uva_10600.cpp`](uva_10600.cpp) | solução | 1 |

- Todo problema tem uma **solução**. As desta pasta têm casos de teste escritos para este repositório e uma
  comparação com força bruta em entradas sorteadas, e não foram enviadas aos juízes.
- Os links do UVa abrem o PDF do problema.

## Os problemas

O que cada problema pede, em palavras deste repositório; o texto completo está no juiz.

### UVa 1174: IP-TV

Ligações entre até 2000 cidades, conhecidas pelo nome, têm um custo de 1 a 30, e há até 50 000 delas. A
resposta é o menor custo total de um conjunto de ligações que une todas as cidades.

**Técnica:** árvore geradora mínima com o algoritmo de Kruskal e união e busca, e um mapa de nomes para
números; O(n log n) para n ligações.

### UVa 10147: Highways

Até 750 cidades são pontos num plano, e alguns pares já têm uma estrada. A resposta é um conjunto de estradas
retas novas, com o menor comprimento total, que deixa toda cidade alcançável a partir de qualquer outra, ou
uma mensagem quando não falta nenhuma. Qualquer conjunto com o menor comprimento é aceito.

**Técnica:** árvore geradora mínima com o algoritmo de Prim, em que as estradas que existem têm comprimento
zero, e comprimentos comparados pelos quadrados; O(n^2) para n cidades.

### UVa 10369: Artic Network

P postos, até 500, recebem rádios com o mesmo alcance D, e S deles recebem também um canal de satélite, que
fala com os outros canais de satélite a qualquer distância. A resposta é o menor D com que todo posto alcança
qualquer outro, com duas casas decimais.

**Técnica:** o algoritmo de Kruskal, parado quando restam S grupos, já que os satélites os unem: a última
ligação que ele pega é D; O(P^2 log P).

**Segunda solução:** [uva_10369_prim.cpp](uva_10369_prim.cpp) usa o algoritmo de Prim, O(P^2), que olha cada
par de postos uma vez e não guarda lista de ligações. Aqui todo par é uma ligação, então ordenar todas, como
faz o algoritmo de Kruskal, custa mais do que fazer a árvore crescer. Na maior entrada ela levou 0,06 s, e
uva_10369.cpp levou 0,26 s: a mediana de cinco execuções, no container e num notebook ocupado, então só a
proporção diz alguma coisa.

### UVa 10600: ACM Contest and Blackout

Menos de 100 escolas precisam de energia, e alguns pares delas podem ser ligados por um custo dado. A resposta
é o custo do plano mais barato que liga todas e o custo do segundo plano mais barato, que é o mesmo quando
dois planos empatam.

**Técnica:** segunda melhor árvore geradora: o algoritmo de Kruskal uma vez, e depois uma vez sem cada ligação
da primeira árvore; O(m log m + n m) para n escolas e m ligações.

O [README do trabalho](../README.pt-BR.md) descreve as doze listas e as aulas, e o [índice de
técnicas](../../../competitive-programming/techniques/README.pt-BR.md) lista estes arquivos por técnica. Na
raiz do repositório, os testes do trabalho rodam com:

```sh
./run algorithms-and-data-structures/advanced-programming-techniques test
```
