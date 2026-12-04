[English](README.md) · **Português**

# Lista 5: programação dinâmica

A 5ª lista de problemas de [técnicas avançadas de programação](../README.pt-BR.md), sobre programação
dinâmica. Cada número leva à página do problema no seu juiz, onde está o texto dele; um arquivo tem no nome o
seu juiz e o número do seu problema.

| Juiz | Problema | Título na lista | Arquivo | Estado | Casos de teste |
|---|---|---|---|---|---|
| URI | [1203](https://judge.beecrowd.com/en/problems/view/1203) | Pontes de São Petersburgo | [`uri_1203.cpp`](uri_1203.cpp) | solução | 2 |
| URI | [1210](https://judge.beecrowd.com/en/problems/view/1210) | Produção Ótima de Ótima Vodka | [`uri_1210.cpp`](uri_1210.cpp) | solução | 1 |
| URI | [1475](https://judge.beecrowd.com/en/problems/view/1475) | Remendo | [`uri_1475.cpp`](uri_1475.cpp) | solução | 1 |
| URI | [1838](https://judge.beecrowd.com/en/problems/view/1838) | A Pedra Filosofal | [`uri_1838.cpp`](uri_1838.cpp) | solução | 2 |
| URI | [2017](https://judge.beecrowd.com/en/problems/view/2017) | Seis Strings | [`uri_2017.cpp`](uri_2017.cpp) | solução | 2 |
| URI | [2017](https://judge.beecrowd.com/en/problems/view/2017) | Seis Strings | [`uri_2017_band.cpp`](uri_2017_band.cpp) | solução | 2 |
| UVa | [10131](https://onlinejudge.org/external/101/10131.pdf) | Is Bigger Smarter? | [`uva_10131.cpp`](uva_10131.cpp) | solução | 2 |

- Todo problema tem uma **solução**. As desta pasta têm casos de teste escritos para este repositório e uma
  comparação com força bruta em entradas sorteadas, e não foram enviadas aos juízes.
- Os links do UVa abrem o PDF do problema, e as páginas do beecrowd pedem login.

## Os problemas

O que cada problema pede, em palavras deste repositório; o texto completo está no juiz.

### URI 1203: Pontes de São Petersburgo

Uma cidade tem até 100 regiões e K pontes, cada uma entre duas delas. A pergunta é se dá para escolher algumas
regiões de modo que os números de pontes que tocam cada uma somem exatamente K, em que uma ponte entre duas
regiões escolhidas conta duas vezes.

**Técnica:** programação dinâmica, como na soma de subconjuntos: um bitset guarda as somas que as regiões já
vistas fazem, e um deslocamento soma a próxima região a todas; O(R K / w) para R regiões e palavras de w bits.

### URI 1210: Produção Ótima de Ótima Vodka

Uma fábrica usa um destilador, cuja manutenção de um ano e cujo preço de revenda dependem da idade. No começo
de um ano ele pode ser trocado por um novo, e na idade limite tem de ser. A resposta é o menor custo de N
anos, até 2000, e os anos das trocas; entre os planos empatados, o que troca o mais cedo possível e sempre que
possível.

**Técnica:** programação dinâmica sobre o ano e a idade do destilador, do último ano para trás; indo para a
frente, ele é trocado sempre que isso não custa mais do que mantê-lo; O(N M) para destiladores que duram M
anos.

### URI 1475: Remendo

Um pneu com C centímetros de circunferência tem até 1000 furos, e há remendos de dois comprimentos, que não
podem ser cortados. Um remendo cobre todo furo embaixo dele, com as duas pontas incluídas. A resposta é o
menor comprimento total dos remendos que cobrem todos os furos.

**Técnica:** programação dinâmica num círculo: cada remendo pode começar num furo, o círculo é aberto em cada
furo por vez, e dois ponteiros acham o primeiro furo além de cada remendo; O(n^2) para n furos.

### URI 1838: A Pedra Filosofal

Até 1000 pedidos querem usar um objeto de um minuto a outro, dentro dos 3600 minutos de uma semana, e dois
pedidos que se sobrepõem não podem ser aceitos juntos. Um pode começar no minuto em que o outro termina. A
resposta é o maior número de minutos em uso.

**Técnica:** programação dinâmica sobre os minutos: o melhor até um minuto é o melhor até o anterior, ou um
pedido que termina agora e o melhor até o começo dele; O(n + t) para n pedidos em t minutos.

### URI 2017: Seis Strings

Uma cadeia x e um limite k de até 100 vêm antes de cinco cadeias de até 100 000 caracteres. A resposta é o
número da cadeia com a menor distância de edição até x, e essa distância, ou -1 quando até ela está mais longe
que k.

**Técnica:** programação dinâmica por diagonais: para cada número de edições, até onde cada diagonal da tabela
usual chega, até que uma alcance a última célula; O(k n) para cadeias de n caracteres, em que a tabela inteira
teria n^2 células. Entre cadeias empatadas a resposta é a primeira, o que o texto não diz.

**Segunda solução:** [uri_2017_band.cpp](uri_2017_band.cpp) usa a tabela usual da distância de edição,
limitada às 2k + 1 células de cada linha que estão a no máximo k da diagonal principal. É mais fácil de seguir
e também é O(k n), mas sempre preenche a faixa inteira, enquanto as diagonais param na primeira resposta. Na
maior entrada ela levou 1,75 s, e uri_2017.cpp levou 0,04 s: a mediana de cinco execuções, no container e num
notebook ocupado, então só a proporção diz alguma coisa.

### UVa 10131: Is Bigger Smarter?

Cada elefante tem um peso e um QI, e há até 1000 deles. A resposta é uma sequência mais longa de elefantes em
que os pesos crescem e os QIs diminuem estritamente, com o tamanho dela e os números dos elefantes. Qualquer
sequência mais longa é aceita.

**Técnica:** programação dinâmica, como na maior subsequência crescente: os elefantes são ordenados por peso,
e cada um estende a sequência mais longa que termina num mais leve com QI maior; O(n^2) para n elefantes.

O [README do trabalho](../README.pt-BR.md) descreve as doze listas e as aulas, e o [índice de
técnicas](../../../competitive-programming/techniques/README.pt-BR.md) lista estes arquivos por técnica. Na
raiz do repositório, os testes do trabalho rodam com:

```sh
./run algorithms-and-data-structures/advanced-programming-techniques test
```
