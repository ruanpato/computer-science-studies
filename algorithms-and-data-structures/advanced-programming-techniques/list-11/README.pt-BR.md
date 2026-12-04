[English](README.md) · **Português**

# Lista 11

A 11ª lista de problemas de [técnicas avançadas de programação](../README.pt-BR.md), que não dá assunto. Cada
número leva à página do problema no seu juiz, onde está o texto dele; um arquivo tem no nome o seu juiz e o
número do seu problema.

| Juiz | Problema | Título na lista | Arquivo | Estado | Casos de teste |
|---|---|---|---|---|---|
| URI | [1356](https://judge.beecrowd.com/en/problems/view/1356) | Júpiter Ataca! | [`uri_1356.cpp`](uri_1356.cpp) | solução | 1 |
| URI | [1602](https://judge.beecrowd.com/en/problems/view/1602) | Hiperprimos | [`uri_1602_bitset.cpp`](uri_1602_bitset.cpp) | solução | 4 |
| URI | [1602](https://judge.beecrowd.com/en/problems/view/1602) | Hiperprimos | [`uri_1602_bool_array.cpp`](uri_1602_bool_array.cpp) | solução | 4 |
| URI | [1634](https://judge.beecrowd.com/en/problems/view/1634) | Outra Loteria | [`uri_1634.cpp`](uri_1634.cpp) | solução | 1 |
| URI | [1904](https://judge.beecrowd.com/en/problems/view/1904) | Par ou Ímpar 2.0 | [`uri_1904.cpp`](uri_1904.cpp) | solução | 5 |

- Uma **solução** resolve o seu problema; um **esboço** é um `main` que devolve na hora; um arquivo que **não
  compila** fica fora da compilação pelo nome; **sem arquivo** quer dizer que a lista dá o problema e esta
  pasta não tem arquivo para ele.
- Os links foram escritos a partir do número de cada problema; os do UVa abrem o PDF do problema, e os do
  beecrowd não foram abertos um a um.

## Os problemas

O que cada problema pede, em palavras deste repositório; o texto completo está no juiz.

### URI 1356: Júpiter Ataca!

Uma memória de até 100 000 bytes começa com zeros, e um byte tem B valores possíveis. Os comandos mudam um
byte ou pedem o hash de uma porção, que é o número que os bytes dela escrevem na base B, módulo um primo P
maior que B. B e P vão até 10^9, e são até 100 000 comandos.

**Técnica:** árvore de Fenwick módulo P com cada byte vezes a potência de B da sua posição, em que uma
potência do inverso de B corrige a soma de uma porção; O((L + N) log L) para L bytes e N comandos.

### URI 1904: Par ou Ímpar 2.0

Alice e Bob mostram cada um um número de 0 a 10 milhões, A e B. Eles se alternam, Alice primeiro, escrevendo
um número novo que seja produto de |A - B| primos do intervalo entre A e B, em que um primo pode se repetir.
Quem não consegue escrever perde, e números iguais são empate. A resposta é quem ganha.

**Técnica:** crivo de Eratóstenes e a paridade de um coeficiente binomial: com p primos e d fatores há C(d + p
- 1, d) números, uma quantidade ímpar exatamente quando d e p - 1 não têm um dígito binário 1 em comum; O(m
log log m) para números até m.

O [README do trabalho](../README.pt-BR.md) descreve as doze listas e as aulas, e o [índice de
técnicas](../../../competitive-programming/techniques/README.pt-BR.md) lista estes arquivos por técnica. Na
raiz do repositório, os testes do trabalho rodam com:

```sh
./run algorithms-and-data-structures/advanced-programming-techniques test
```
