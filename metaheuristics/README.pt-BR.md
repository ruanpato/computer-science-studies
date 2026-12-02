[English](README.md) · **Português**

# Meta-heurísticas

Planos para buscar entre mais respostas do que alguém consegue olhar: construção gulosa, busca local, busca tabu,
recozimento simulado, colônias de formigas e evolução. Eles são escritos sobre um problema, o do caixeiro-viajante, e
comparados com a mesma conta de trabalho, a partir de sementes fixas.

| Trabalho | O que mostra | Roda em |
|---|---|---|
| [travelling-salesman](travelling-salesman/README.pt-BR.md) | o `tsp` e a sua biblioteca C++: um leitor de instâncias da TSPLIB com os arredondamentos delas, oito técnicas atrás de uma só interface com um orçamento de cálculos de custo que conta toda olhada em uma distância, o registro de cada execução, a solução exata de instâncias pequenas, um limite inferior por árvores geradoras, comparações de muitas execuções em tabelas e CSV, ajuste de parâmetros, e percursos desenhados no terminal enquanto a busca roda. `tsp solve examples/lakes.tsp --watch` desenha o recozimento simulado trabalhando | `c-cpp` |

Da raiz do repositório:

```sh
./run metaheuristics/travelling-salesman test                                 # o formato, os testes e a demonstração
./run metaheuristics/travelling-salesman demo                                 # um passeio pelos comandos, sem entrada
./run metaheuristics/travelling-salesman run compare examples/lakes.tsp       # todas as técnicas, 20 vezes, com o mesmo orçamento
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. O README do trabalho dá os comandos nativos.

## Conceitos

| Texto | O que explica |
|---|---|
| [Heurísticas de busca](notes/search-heuristics.pt-BR.md) | o problema do caixeiro-viajante e a sua solução exata, o orçamento de uma busca, a busca aleatória e o vizinho mais próximo, a vizinhança 2-opt e os ótimos locais, a busca tabu, o recozimento simulado, as colônias de formigas, a recombinação de percursos e os algoritmos meméticos, o limite inferior de Held e Karp, e como comparar técnicas, com um exemplo resolvido de cada um |

Os livros e artigos estão nas [referências de meta-heurísticas](../docs/references/metaheuristics.md).

O lado exato dos problemas difíceis está na [teoria da computação](../theory-of-computation/README.pt-BR.md):
[NP-completude, SAT e reduções](../theory-of-computation/notes/np-completeness.pt-BR.md).
