[English](README.md) · **Português**

# Lista 6: BFS, DFS e Dijkstra

A 6ª lista de problemas de [técnicas avançadas de programação](../README.pt-BR.md), sobre BFS, DFS e Dijkstra.
Cada número leva à página do problema no seu juiz, onde está o texto dele; um arquivo tem no nome o seu juiz e
o número do seu problema.

| Juiz | Problema | Título na lista | Arquivo | Estado | Casos de teste |
|---|---|---|---|---|---|
| URI | [1298](https://judge.beecrowd.com/en/problems/view/1298) | Corrija o labirinto |  | sem arquivo |  |
| URI | [1706](https://judge.beecrowd.com/en/problems/view/1706) | Pontes Mágicas |  | sem arquivo |  |
| URI | [1908](https://judge.beecrowd.com/en/problems/view/1908) |  |  | sem arquivo |  |
| URI | [1910](https://judge.beecrowd.com/en/problems/view/1910) | Ajude Clotilde |  | sem arquivo |  |
| URI | [1954](https://judge.beecrowd.com/en/problems/view/1954) | Caminhos Evolucionários Possíveis |  | sem arquivo |  |
| URI | [1955](https://judge.beecrowd.com/en/problems/view/1955) | See Word |  | sem arquivo |  |
| UVa | [10765](https://onlinejudge.org/external/107/10765.pdf) | Doves and bombs | [`uva_10765.cpp`](uva_10765.cpp) | solução | 1 |

- Uma **solução** resolve o seu problema; um **esboço** é um `main` que devolve na hora; um arquivo que **não
  compila** fica fora da compilação pelo nome; **sem arquivo** quer dizer que a lista dá o problema e esta
  pasta não tem arquivo para ele.
- Os links foram escritos a partir do número de cada problema; os do UVa abrem o PDF do problema, e os do
  beecrowd não foram abertos um a um.

## Os problemas

O que cada problema pede, em palavras deste repositório; o texto completo está no juiz.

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
