[English](README.md) · **Português**

# Lista 3: árvores de Fenwick e união e busca

A 3ª lista de problemas de [técnicas avançadas de programação](../README.pt-BR.md), sobre árvores de Fenwick e
união e busca. Cada número leva à página do problema no seu juiz, onde está o texto dele; um arquivo tem no
nome o seu juiz e o número do seu problema.

| Juiz | Problema | Título na lista | Arquivo | Estado | Casos de teste |
|---|---|---|---|---|---|
| URI | [1112](https://judge.beecrowd.com/en/problems/view/1112) | Schweisen | [`uri_1112.cpp`](uri_1112.cpp) | solução | 1 |
| URI | [1477](https://judge.beecrowd.com/en/problems/view/1477) | Homem, Elefante e Rato | [`uri_1477.cpp`](uri_1477.cpp) | solução | 1 |
| URI | [1587](https://judge.beecrowd.com/en/problems/view/1587) | BIT Park | [`uri_1587.cpp`](uri_1587.cpp) | solução | 1 |
| URI | [1835](https://judge.beecrowd.com/en/problems/view/1835) | Promessa de Campanha | [`uri_1835.cpp`](uri_1835.cpp) | solução | 1 |
| URI | [1215](https://judge.beecrowd.com/en/problems/view/1215) |  | [`list-02/uri_1215.cpp`](../list-02/uri_1215.cpp) | solução | 3 |
| URI | [2018](https://judge.beecrowd.com/en/problems/view/2018) |  | [`list-02/uri_2018.py`](../list-02/uri_2018.py) | solução | 1 |

- Uma **solução** resolve o seu problema; um **esboço** é um `main` que devolve na hora; um arquivo que **não
  compila** fica fora da compilação pelo nome; **sem arquivo** quer dizer que a lista dá o problema e esta
  pasta não tem arquivo para ele.
- Uma linha sem título é um problema que a lista não dá; a solução dele está na
  [lista 2](../list-02/README.pt-BR.md).
- Os links foram escritos a partir do número de cada problema; os do UVa abrem o PDF do problema, e os do
  beecrowd não foram abertos um a um.

## Os problemas

O que cada problema pede, em palavras deste repositório; o texto completo está no juiz.

### URI 1112: Schweisen

Ervas aparecem num campo de até 1000 x 1000 posições, no máximo dez por vez em uma delas. Entre esses avisos
vêm perguntas: quanto custa tirar todas as ervas vistas até ali num retângulo, dado por dois cantos opostos, a
um preço fixo por erva. São até 10 000 mensagens.

**Técnica:** uma árvore de Fenwick em duas dimensões, em que um retângulo sai de quatro somas a partir do
canto do campo; O(log x log y) para uma mensagem.

### URI 1477: Homem, Elefante e Rato

Até 100 000 jogadores ficam em fila, e todos começam com o primeiro de três símbolos. Uma operação passa os
jogadores de um intervalo para o próximo símbolo, em ciclo, ou pergunta quantos jogadores de um intervalo usam
cada um. São até um milhão de operações.

**Técnica:** uma árvore de segmentos com as três contagens em cada nó, e as mudanças de um intervalo inteiro
passadas para baixo só quando uma operação desce por ele; O(log n) para uma operação em n jogadores.

### URI 1587: BIT Park

Dois times de até 1 275 902 jogadores jogam numa piscina de dois quilômetros, e os eventos do jogo vêm em
ordem: o árbitro entrega a bola a um jogador, um jogador se move, a bola vai para um jogador, entra num gol ou
sai da piscina. Um jogador está impedido quando menos de 2/11 dos adversários estão mais perto do gol atacado.
Quando um deles pega a bola, o próximo gol não conta, a menos que antes a bola saia da piscina. A resposta é o
placar, e as posições são em milímetros.

**Técnica:** uma árvore de Fenwick para cada time, sobre as posições da piscina, conta os adversários mais
perto do gol; O(log p) para um evento, com p posições. Um jogador impedido quando o árbitro lhe entrega a bola
também anula o próximo gol: o texto do problema não abre exceção para isso, e o juiz não conferiu essa
leitura.

### URI 1835: Promessa de Campanha

Um município tem até 100 pontos principais e algumas estradas entre eles. A resposta é quantas estradas
faltam, no mínimo, para ir de qualquer ponto a qualquer outro, ou uma mensagem quando não falta nenhuma.

**Técnica:** união e busca: cada estrada entre dois grupos deixa um grupo a menos, e g grupos precisam de g -
1 estradas; O(m log n) para m estradas entre n pontos.

O [README do trabalho](../README.pt-BR.md) descreve as doze listas e as aulas, e o [índice de
técnicas](../../../competitive-programming/techniques/README.pt-BR.md) lista estes arquivos por técnica. Na
raiz do repositório, os testes do trabalho rodam com:

```sh
./run algorithms-and-data-structures/advanced-programming-techniques test
```
