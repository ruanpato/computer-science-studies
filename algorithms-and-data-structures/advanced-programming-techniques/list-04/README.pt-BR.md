[English](README.md) · **Português**

# Lista 4: backtracking, algoritmos gulosos e divisão e conquista

A 4ª lista de problemas de [técnicas avançadas de programação](../README.pt-BR.md), sobre backtracking,
algoritmos gulosos e divisão e conquista. Cada número leva à página do problema no seu juiz, onde está o texto
dele; um arquivo tem no nome o seu juiz e o número do seu problema.

| Juiz | Problema | Título na lista | Arquivo | Estado | Casos de teste |
|---|---|---|---|---|---|
| URI | [1843](https://judge.beecrowd.com/en/problems/view/1843) | O Enigma do Príncipe | [`uri_1843.cpp`](uri_1843.cpp) | solução | 2 |
| UVa | [183](https://onlinejudge.org/external/1/183.pdf) | Bit maps | [`uva_183.cpp`](uva_183.cpp) | solução | 1 |
| UVa | [10026](https://onlinejudge.org/external/100/10026.pdf) | Shoemaker's Problem | [`uva_10026.cpp`](uva_10026.cpp) | solução | 1 |

- Uma **solução** resolve o seu problema; um **esboço** é um `main` que devolve na hora; um arquivo que **não
  compila** fica fora da compilação pelo nome; **sem arquivo** quer dizer que a lista dá o problema e esta
  pasta não tem arquivo para ele.
- Os links foram escritos a partir do número de cada problema; os do UVa abrem o PDF do problema, e os do
  beecrowd não foram abertos um a um.

## Os problemas

O que cada problema pede, em palavras deste repositório; o texto completo está no juiz.

### URI 1843: O Enigma do Príncipe

Um tabuleiro de até 4 x 5 células tem até dez cores. Um clique numa célula dá a cor dela ao canto superior
esquerdo e a toda célula que o canto alcança, nas quatro direções, por células da cor antiga dele ou da nova.
A resposta é o menor número de cliques que deixa o tabuleiro com uma cor só.

**Técnica:** busca em largura sobre estados: as células fora da região do canto mantêm as primeiras cores,
então um estado é a região, em 20 bits, e a cor dela; no máximo 10 * 2^20 estados, e muito menos na prática. O
tema da lista é backtracking; aqui duas ordens de cliques muitas vezes chegam ao mesmo estado, que a busca
visita uma vez só.

### UVa 183: Bit maps

Um mapa de até 200 x 200 bits vem num de dois formatos e precisa ser escrito no outro. O primeiro lista os
bits por linhas. O segundo escreve um bit só para uma região de bits todos iguais e, para as outras, um D e os
quatro quartos da região, em que uma linha ou coluna ímpar fica com os primeiros quartos. Os símbolos ficam em
linhas de 50.

**Técnica:** divisão e conquista: os dois sentidos seguem a mesma divisão em quartos, um escrevendo os
símbolos e o outro os lendo; O(n log n) para n bits.

### UVa 10026: Shoemaker's Problem

Um sapateiro tem até 1000 trabalhos e faz um de cada vez. O trabalho i leva T dias, e custa uma multa de S
centavos por dia antes de começar. A resposta é a ordem dos trabalhos com a menor multa total, e a primeira em
ordem lexicográfica entre as empatadas.

**Técnica:** guloso, por um argumento de troca: trocar dois vizinhos muda o total só em T_i S_j - T_j S_i,
então os trabalhos vão por T / S, comparados sem divisão; O(n log n) para n trabalhos.

O [README do trabalho](../README.pt-BR.md) descreve as doze listas e as aulas, e o [índice de
técnicas](../../../competitive-programming/techniques/README.pt-BR.md) lista estes arquivos por técnica. Na
raiz do repositório, os testes do trabalho rodam com:

```sh
./run algorithms-and-data-structures/advanced-programming-techniques test
```
