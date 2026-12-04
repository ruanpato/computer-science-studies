[English](README.md) · **Português**

# Lista 12

A 12ª lista de problemas de [técnicas avançadas de programação](../README.pt-BR.md), que não dá assunto. Cada
número leva à página do problema no seu juiz, onde está o texto dele; um arquivo tem no nome o seu juiz e o
número do seu problema.

| Juiz | Problema | Título na lista | Arquivo | Estado | Casos de teste |
|---|---|---|---|---|---|
| URI | [1127](https://judge.beecrowd.com/en/problems/view/1127) | Plágio Musical | [`uri_1127.cpp`](uri_1127.cpp) | solução | 1 |
| URI | [1284](https://judge.beecrowd.com/en/problems/view/1284) | Digitando no Telefone Celular | [`uri_1284.cpp`](uri_1284.cpp) | solução | 1 |
| URI | [1406](https://judge.beecrowd.com/en/problems/view/1406) | Jukebox | [`uri_1406.cpp`](uri_1406.cpp) | solução | 1 |
| URI | [1491](https://judge.beecrowd.com/en/problems/view/1491) | Linguagem de Blogger | [`uri_1491.cpp`](uri_1491.cpp) | solução | 1 |
| URI | [1859](https://judge.beecrowd.com/en/problems/view/1859) | Arqueologia Congelante | [`uri_1859.cpp`](uri_1859.cpp) | solução | 3 |
| URI | [1904](https://judge.beecrowd.com/en/problems/view/1904) |  | [`list-11/uri_1904.cpp`](../list-11/uri_1904.cpp) | solução | 5 |

- Uma **solução** resolve o seu problema; um **esboço** é um `main` que devolve na hora; um arquivo que **não
  compila** fica fora da compilação pelo nome; **sem arquivo** quer dizer que a lista dá o problema e esta
  pasta não tem arquivo para ele.
- Uma linha sem título é um problema que a lista não dá; a solução dele está na [lista 11](../list-11/README.pt-BR.md).
- Os links foram escritos a partir do número de cada problema; os do UVa abrem o PDF do problema, e os do
  beecrowd não foram abertos um a um.

## Os problemas

O que cada problema pede, em palavras deste repositório; o texto completo está no juiz.

### URI 1127: Plágio Musical

Uma música tem até 100 000 sons e um trecho até 10 000, cada um com o nome de uma letra de A a G, com # para
meio tom acima ou b para meio tom abaixo. A pergunta é se o trecho está em algum lugar da música, no mesmo tom
ou em outro, em que todo som anda a mesma distância.

**Técnica:** busca de Knuth, Morris e Pratt sobre os passos entre sons vizinhos, módulo 12, que são iguais em
qualquer tom; O(m + t) para uma música de m sons e um trecho de t.

### URI 1284: Digitando no Telefone Celular

Um telefone com um dicionário de até 100 000 palavras digita uma letra sozinho sempre que todas as palavras
que começam com o que já está escrito continuam com aquela mesma letra. A primeira letra sempre pede uma
tecla. A resposta é a média de teclas para as palavras do dicionário, com duas casas decimais.

**Técnica:** trie com contagens: cada palavra paga uma tecla nos prefixos depois dos quais há mais de um
caminho; O(26 s) para s letras. O texto não diz como arredondar uma média no meio, como 1.125: o programa
imprime o vizinho par, 1.12, e o teste aceita os dois.

### URI 1406: Jukebox

Uma busca encontra as músicas com um pedaço de texto no título ou no nome do artista. Há até 30 músicas e 6
artistas, e o artista pode ser tirado de qualquer uma das músicas. Para cada música há um pedaço mais curto
que encontra só ela, e a resposta é a menor soma dos comprimentos desses pedaços.

**Técnica:** todo conjunto de artistas que ficam, cada um numa só música, já que um artista de duas músicas
não encontra nenhuma sozinha; para cada conjunto, a música que economiza mais letras mantém o artista. O(n^2
l^4 + 2^a n l^2) para n músicas, a artistas e nomes de l letras.

### URI 1491: Linguagem de Blogger

Um texto de até 100 000 letras mistura maiúsculas e minúsculas, e uma palavra T tem até 5 letras. Cada uma de
até 100 000 seleções pega um trecho do texto, e a resposta é o maior número de letras na caixa errada entre os
lugares do trecho em que T aparece em qualquer caixa, ou -1 quando não aparece. Depois a caixa do trecho
inteiro é invertida.

**Técnica:** árvore de segmentos com o menor e o maior número de letras erradas, que se trocam quando uma
ocorrência é invertida inteira, e uma árvore de Fenwick para as ocorrências que uma ponta do trecho corta;
O((p + n t^2) log p) para p letras, n seleções e t letras em T.

### URI 1859: Arqueologia Congelante

Até 50 pessoas têm códigos genéticos do mesmo comprimento, de até 10 000 letras, lidos como círculos. Duas
pessoas são parentes quando os códigos delas têm em comum um pedaço com pelo menos P% desse comprimento. As
pessoas vão para duas famílias, nenhuma delas vazia, e a resposta é o menor número de pares de parentes em
famílias diferentes.

**Técnica:** corte mínimo do grafo de parentes com o algoritmo de Stoer e Wagner; os parentes saem da
ordenação de um par de hashes de cada pedaço com o menor comprimento permitido. O(n l log(n l) + n^3) para n
pessoas e códigos de l letras. Dois pedaços diferentes poderiam ter o mesmo par de hashes, o que é muito
improvável e não é conferido.

O [README do trabalho](../README.pt-BR.md) descreve as doze listas e as aulas, e o [índice de
técnicas](../../../competitive-programming/techniques/README.pt-BR.md) lista estes arquivos por técnica. Na
raiz do repositório, os testes do trabalho rodam com:

```sh
./run algorithms-and-data-structures/advanced-programming-techniques test
```
