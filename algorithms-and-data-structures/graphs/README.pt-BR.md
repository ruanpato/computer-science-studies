[English](README.md) · **Português**

# Grafos

Dois programas em C++ sobre grafos não direcionados lidos como matrizes de adjacência ou de incidência: um
faz buscas em profundidade e em largura, e o outro acha uma árvore geradora mínima com os algoritmos de Prim
e de Kruskal. Cada pasta é um trabalho próprio, com o seu README, os seus testes e os seus comandos.

| Trabalho | O que faz | Roda em |
|---|---|---|
| [graph-search](graph-search/README.pt-BR.md) | busca em profundidade e em largura entre dois vértices | `c-cpp` |
| [minimum-spanning-tree](minimum-spanning-tree/README.pt-BR.md) | árvores geradoras mínimas de Prim e de Kruskal de um grafo com pesos | `c-cpp` |

Na raiz do repositório:

```sh
./run algorithms-and-data-structures/graphs/graph-search test
./run algorithms-and-data-structures/graphs/minimum-spanning-tree test
```

A explicação completa está em [Grafos](../notes/graphs.pt-BR.md): as duas matrizes, as duas buscas e os dois
algoritmos de árvore geradora, com exemplos resolvidos nos grafos de teste desses trabalhos.

## Trabalho relacionado

- Um estudo de algoritmos de grafos num banco de dados de grafos, o Neo4j, está planejado na área de bancos
  de dados: ele carrega os grafos desses trabalhos e compara os resultados das consultas com os programas
  daqui.
