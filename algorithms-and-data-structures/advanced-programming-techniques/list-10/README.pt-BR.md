[English](README.md) · **Português**

# Lista 10

A 10ª lista de problemas de [técnicas avançadas de programação](../README.pt-BR.md), que não dá assunto. Cada
número leva à página do problema no seu juiz, onde está o texto dele; um arquivo tem no nome o seu juiz e o
número do seu problema.

| Juiz | Problema | Título na lista | Arquivo | Estado | Casos de teste |
|---|---|---|---|---|---|
| URI | [1323](https://judge.beecrowd.com/en/problems/view/1323) | Feynman | [`uri_1323.cpp`](uri_1323.cpp) | solução | 1 |
| URI | [1474](https://judge.beecrowd.com/en/problems/view/1474) | Ônibus | [`uri_1474.cpp`](uri_1474.cpp) | solução | 2 |
| URI | [1580](https://judge.beecrowd.com/en/problems/view/1580) | Quid Est Veritas? Est Vir Qui Adest! | [`uri_1580.cpp`](uri_1580.cpp) | solução | 1 |
| URI | [1687](https://judge.beecrowd.com/en/problems/view/1687) | Destrave o celular | [`uri_1687.cpp`](uri_1687.cpp) | solução | 2 |
| URI | [1839](https://judge.beecrowd.com/en/problems/view/1839) | A Câmara Secreta | [`uri_1839.cpp`](uri_1839.cpp) | solução | 2 |
| URI | [1475](https://judge.beecrowd.com/en/problems/view/1475) |  | [`list-05/uri_1475.cpp`](../list-05/uri_1475.cpp) | solução | 1 |

- Uma **solução** resolve o seu problema; um **esboço** é um `main` que devolve na hora; um arquivo que **não
  compila** fica fora da compilação pelo nome; **sem arquivo** quer dizer que a lista dá o problema e esta
  pasta não tem arquivo para ele.
- Uma linha sem título é um problema que a lista não dá; a solução dele está na [lista 5](../list-05/README.pt-BR.md).
- Os links foram escritos a partir do número de cada problema; os do UVa abrem o PDF do problema, e os do
  beecrowd não foram abertos um a um.

## Os problemas

O que cada problema pede, em palavras deste repositório; o texto completo está no juiz.

### URI 1323: Feynman

A resposta é quantos quadrados, de qualquer lado, aparecem num quadriculado de N x N quadrados, com N até 100.

**Técnica:** a soma dos N primeiros quadrados, com a fórmula fechada; O(1).

### URI 1474: Ônibus

Uma fila de N metros é feita de micro-ônibus de 5 metros, em K cores, e ônibus de 10 metros, em L cores. A
resposta são os seis últimos dígitos do número de filas diferentes. Os três números vão até 10^15.

**Técnica:** uma recorrência linear pelo último veículo, f(n) = K f(n - 1) + L f(n - 2), calculada com a
potência de uma matriz de 2 x 2; O(log N).

### URI 1580: Quid Est Veritas? Est Vir Qui Adest!

A resposta é o número de palavras diferentes feitas com todas as letras de uma palavra de até 1000 letras
maiúsculas, módulo 10^9 + 7.

**Técnica:** permutações com repetição, n! dividido pelo fatorial de quantas vezes cada letra aparece, em que
a divisão é um produto pelo inverso módulo o primo; O(n + log p) para n letras e o primo p.

### URI 1687: Destrave o celular

Um celular é destravado por um padrão numa malha de N x N pontos, N até 15, que passa por exatamente P pontos,
P até 100 000. Um ponto pode se repetir, mas não duas vezes seguidas, e o dedo só vai direto de um ponto a
outro quando não há outro ponto entre eles. A resposta é o número de padrões módulo 1 300 031.

**Técnica:** a potência da matriz dos movimentos entre pontos, em que os pontos que um giro ou um reflexo da
malha leva um ao outro dividem uma linha: 36 linhas para N = 15; O(c^3 log P) para c linhas, perto de N^2 / 8.

### URI 1839: A Câmara Secreta

Uma planta de até 50 x 50 quadrados marca cada um como parede ou livre. Para cada região dada por dois cantos,
a resposta é de quantas outras formas os quadrados de parede dela podem ser arrumados ali dentro, módulo 10^9
+ 7.

**Técnica:** combinações, menos o arranjo atual, com somas a partir do canto da planta para contar as paredes
de uma região; O(s + log p) para uma planta de s quadrados e o primo p, e O(1) para cada região.

O [README do trabalho](../README.pt-BR.md) descreve as doze listas e as aulas, e o [índice de
técnicas](../../../competitive-programming/techniques/README.pt-BR.md) lista estes arquivos por técnica. Na
raiz do repositório, os testes do trabalho rodam com:

```sh
./run algorithms-and-data-structures/advanced-programming-techniques test
```
