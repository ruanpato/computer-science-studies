[English](README.md) · **Português**

# Meta-heurísticas

Planos para buscar entre mais respostas do que alguém consegue olhar: construção gulosa, busca local, busca tabu,
recozimento simulado, colônias de formigas e evolução. Eles são escritos sobre um problema, o do caixeiro-viajante, e
comparados com a mesma conta de trabalho, a partir de sementes fixas, e depois com a estatística que diz que diferenças não são
sorte.

| Trabalho | O que mostra | Roda em |
|---|---|---|
| [travelling-salesman](travelling-salesman/README.pt-BR.md) | o `tsp` e a sua biblioteca C++: um leitor de instâncias da TSPLIB com os arredondamentos delas, oito técnicas atrás de uma só interface com um orçamento de cálculos de custo que conta toda olhada em uma distância, o registro de cada execução, a solução exata de instâncias pequenas, um limite inferior por árvores geradoras, comparações de muitas execuções em tabelas e CSV, ajuste de parâmetros, e percursos desenhados no terminal enquanto a busca roda. `tsp solve examples/lakes.tsp --watch` desenha o recozimento simulado trabalhando | `c-cpp` |
| [heuristic-comparison](heuristic-comparison/README.pt-BR.md) | o pacote `comparison` em Python: 2.880 execuções das oito técnicas em 24 mapas, por um plano escrito antes; o teste de Friedman, os postos sinalizados de Wilcoxon com a distribuição exata, a correção de Holm, tamanhos de efeito e intervalos, cada um comparado com o SciPy; curvas de convergência, diagramas de caixa e o diagrama de diferenças críticas; e uma simulação do que dá errado quando execuções são tomadas por pares independentes | `python` |
| [heuristic-comparison/experiment](heuristic-comparison/experiment/README.pt-BR.md) | o plano, o comando que o roda com o `tsp`, e os resultados brutos em CSV, que o teste faz outra vez byte a byte | `c-cpp` |

Da raiz do repositório:

```sh
./run metaheuristics/travelling-salesman test                                 # o formato, os testes e a demonstração
./run metaheuristics/travelling-salesman demo                                 # um passeio pelos comandos, sem entrada
./run metaheuristics/travelling-salesman run compare examples/lakes.tsp       # todas as técnicas, 20 vezes, com o mesmo orçamento
./run metaheuristics/heuristic-comparison test                                # o ruff e os 50 testes
./run metaheuristics/heuristic-comparison demo                                # dez cenas, cada uma conferida
./run metaheuristics/heuristic-comparison run pairs                           # que técnicas diferem, e em quanto
./run metaheuristics/heuristic-comparison/experiment test                     # as 2.880 execuções outra vez, e os mesmos arquivos
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. O README do trabalho dá os comandos nativos.

## Conceitos

| Texto | O que explica |
|---|---|
| [Heurísticas de busca](notes/search-heuristics.pt-BR.md) | o problema do caixeiro-viajante e a sua solução exata, o orçamento de uma busca, a busca aleatória e o vizinho mais próximo, a vizinhança 2-opt e os ótimos locais, a busca tabu, o recozimento simulado, as colônias de formigas, a recombinação de percursos e os algoritmos meméticos, o limite inferior de Held e Karp, e como comparar técnicas, com um exemplo resolvido de cada um |
| [Comparar heurísticas](notes/comparing-heuristics.pt-BR.md) | o plano de um experimento e o que é uma observação, os postos sinalizados de Wilcoxon contados à mão e as regras para os zeros, o teste de Friedman, por que muitas comparações pedem a correção de Holm, tamanhos de efeito, diferenças críticas, e o que nenhum teste pode dizer |

Os livros e artigos estão nas [referências de meta-heurísticas](../docs/references/metaheuristics.md).

O lado exato dos problemas difíceis está na [teoria da computação](../theory-of-computation/README.pt-BR.md):
[NP-completude, SAT e reduções](../theory-of-computation/notes/np-completeness.pt-BR.md).
