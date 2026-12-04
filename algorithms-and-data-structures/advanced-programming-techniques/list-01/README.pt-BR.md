[English](README.md) · **Português**

# Lista 1: problemas ad hoc

A 1ª lista de problemas de [técnicas avançadas de programação](../README.pt-BR.md), sobre problemas ad hoc.
Cada número leva à página do problema no seu juiz, onde está o texto dele; um arquivo tem no nome o seu juiz e
o número do seu problema.

| Juiz | Problema | Título na lista | Arquivo | Estado | Casos de teste |
|---|---|---|---|---|---|
| URI | [1107](https://judge.beecrowd.com/en/problems/view/1107) | Escultura à Laser | [`uri_1107.cpp`](uri_1107.cpp) | solução | 1 |
| URI | [1266](https://judge.beecrowd.com/en/problems/view/1266) | Tornado! | [`uri_1266.cpp`](uri_1266.cpp) | solução | 1 |
| URI | [1467](https://judge.beecrowd.com/en/problems/view/1467) | Zerinho ou Um | [`uri_1467.cpp`](uri_1467.cpp) | solução | 1 |
| URI | [1578](https://judge.beecrowd.com/en/problems/view/1578) | Matriz de Quadrados | [`uri_1578.cpp`](uri_1578.cpp) | solução | 1 |
| URI | [2066](https://judge.beecrowd.com/en/problems/view/2066) | amelborP mU | [`uri_2066.cpp`](uri_2066.cpp) | solução | 2 |
| UVa | [161](https://onlinejudge.org/external/1/161.pdf) | Traffic Lights | [`uva_161.cpp`](uva_161.cpp) | solução | 1 |
| UVa | [573](https://onlinejudge.org/external/5/573.pdf) | The Snail | [`uva_573.cpp`](uva_573.cpp) | solução | 1 |
| UVa | [10284](https://onlinejudge.org/external/102/10284.pdf) | Chessboard in FEN | [`uva_10284.cpp`](uva_10284.cpp) | solução | 1 |
| UVa | [11221](https://onlinejudge.org/external/112/11221.pdf) | Magic square palindromes | [`uva_11221.cpp`](uva_11221.cpp) | solução | 1 |
| UVa | [11498](https://onlinejudge.org/external/114/11498.pdf) | Division of Nlogonia | [`uva_11498.cpp`](uva_11498.cpp) | solução | 1 |

- Uma **solução** resolve o seu problema; um **esboço** é um `main` que devolve na hora; um arquivo que **não
  compila** fica fora da compilação pelo nome; **sem arquivo** quer dizer que a lista dá o problema e esta
  pasta não tem arquivo para ele.
- Os links foram escritos a partir do número de cada problema; os do UVa abrem o PDF do problema, e os do
  beecrowd não foram abertos um a um.

## Os problemas

O que cada problema pede, em palavras deste repositório; o texto completo está no juiz.

### URI 1107: Escultura à Laser

Um laser esculpe um bloco, um milímetro de altura por vez. Em cada passada ele percorre o bloco e só fica
ligado onde aquela camada precisa sair. Dados a altura e o comprimento do bloco, de até 10 000 cada, e a
altura final em cada milímetro do comprimento, a resposta é quantas vezes o laser é ligado.

**Técnica:** ad hoc: em cada posição o laser começa um pedaço novo nas camadas que a posição anterior manteve,
então a resposta soma as descidas do formato final; O(c) para um bloco de comprimento c.

### URI 1266: Tornado!

Os postes de uma cerca circular ficam a cada dois metros, e alguns caíram. Um poste de madeira toma o lugar de
um caído só onde o arame ficaria mais de quatro metros sem poste. A resposta é o menor número de postes de
madeira, para cercas de 5 a 5000 postes.

**Técnica:** ad hoc: uma falha de g postes caídos leva piso(g / 2) de madeira, e uma cerca sem nenhum de pé
leva teto(n / 2); O(n) para n postes.

### URI 1467: Zerinho ou Um

Três jogadores mostram zero ou um ao mesmo tempo, e ganha aquele cujo valor ninguém mais mostra. A resposta é
a inicial do ganhador, ou um asterisco quando os três valores são iguais.

**Técnica:** ad hoc: cada jogador é comparado com os outros dois; O(1) para uma rodada.

### URI 1578: Matriz de Quadrados

Cada valor de uma matriz de até 20 x 20 é elevado ao quadrado sozinho, e o resultado é impresso em colunas
alinhadas à direita, cada uma com a largura do seu maior valor. Os valores cabem em 32 bits sem sinal, os
títulos das matrizes começam no número 4, e uma linha vazia as separa.

**Técnica:** entrada e saída: os quadrados vão até (2^32 - 1)^2, em inteiros de 64 bits sem sinal, e a largura
de uma coluna só é conhecida depois da última linha; O(m^2) para uma matriz de m linhas.

### URI 2066: amelborP mU

O reverso de um número tem os algarismos dele da direita para a esquerda, sem os zeros que ficam na frente. A
resposta é quantos números com exatamente K algarismos são menores que o seu reverso, para K até 18.

**Técnica:** combinatória: inverter forma pares entre os números cujas duas pontas não são zero, então metade
dos que não são palíndromos é menor; O(K).

### UVa 161: Traffic Lights

Vários semáforos ficam verdes no mesmo instante. Um semáforo de ciclo c passa c - 5 segundos verde, 5 laranja
e c vermelho, e recomeça. A resposta é o primeiro instante, depois que algum deles saiu do verde, em que todos
estão verdes de novo, em horas, minutos e segundos, ou uma mensagem fixa quando isso leva mais de cinco horas.
São de 2 a 100 semáforos, com ciclos de 10 a 90 segundos.

**Técnica:** simulação de cada segundo, com o resto da divisão por 2c dizendo a cor; O(18 000 n) para n
semáforos.

### UVa 573: The Snail

Um caracol sobe um poço de H pés: U pés no primeiro dia, e a cada dia F% dessa primeira subida a menos, nunca
abaixo de zero. Toda noite ele escorrega D pés. A resposta é o dia em que ele passa do topo, ou o dia em que
termina abaixo do fundo. Todos os números vão de 1 a 100.

**Técnica:** simulação de cada dia em centésimos de pé, para que toda altura seja um número inteiro; O(d) para
d dias, no máximo algumas centenas.

### UVa 10284: Chessboard in FEN

Cada linha descreve um tabuleiro de xadrez na notação de Forsyth-Edwards: as linhas a partir do topo, uma
letra para cada peça e um algarismo para uma sequência de casas vazias. A resposta é o número de casas vazias
que nenhuma peça, de nenhuma das cores, ataca. A posição não precisa ser possível num jogo.

**Técnica:** simulação: cada peça marca as casas que ataca, e as linhas do bispo, da torre e da dama param na
primeira peça; O(1) para um tabuleiro.

### UVa 11221: Magic square palindromes

As letras de uma frase, sem espaços nem pontuação, são escritas linha por linha numa tabela K x K. A frase é
um palíndromo de quadrado mágico quando a leitura da tabela por linhas, por colunas e das duas formas de trás
para a frente, a partir da última célula, sempre a devolve. A resposta é K, ou uma mensagem quando a frase não
é um. Uma frase tem menos de 10 000 caracteres.

**Técnica:** cada célula é comparada com a que está à mesma distância do fim e com a do outro lado da
diagonal; O(n) para n caracteres.

### UVa 11498: Division of Nlogonia

Um ponto de divisão separa um plano em quatro países por uma linha norte-sul e uma leste-oeste. Para cada
residência, a resposta diz em que país ela está, pelas iniciais, ou que ela está numa divisa.

**Técnica:** os sinais das duas diferenças até o ponto de divisão; O(1) para uma residência.

O [README do trabalho](../README.pt-BR.md) descreve as doze listas e as aulas, e o [índice de
técnicas](../../../competitive-programming/techniques/README.pt-BR.md) lista estes arquivos por técnica. Na
raiz do repositório, os testes do trabalho rodam com:

```sh
./run algorithms-and-data-structures/advanced-programming-techniques test
```
