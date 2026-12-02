[English](balanced-trees.md) · **Português**

# Árvores balanceadas: rubro-negras e árvores B

Uma árvore de busca só é rápida enquanto é baixa. A árvore AVL se mantém baixa cuidando das alturas das suas subárvores;
este texto traz outros dois jeitos. Uma árvore rubro-negra dá a cada nó uma cor e uma regra mais frouxa, e muda menos
para mantê-la. Uma árvore B põe muitas chaves em cada nó, de modo que uma árvore com milhões de chaves tem três ou
quatro níveis, e é isso que importa quando cada nível é uma página para ler de um disco.

**Antes de ler:** árvores binárias de busca, rotações e árvores AVL, em [Árvores de busca](search-trees.pt-BR.md); a
fila, em [Filas e heaps](queues-and-heaps.pt-BR.md), para a visita nível por nível.
**Neste repositório:** [árvore rubro-negra](../data-structures/red-black-tree/README.pt-BR.md),
[árvore B](../data-structures/b-tree/README.pt-BR.md) e [árvore AVL](../data-structures/avl-tree/README.pt-BR.md).

$n$ é o número de chaves, e a altura $h$ é o número de arestas do caminho mais longo da raiz para baixo.

## Árvores rubro-negras

Uma árvore rubro-negra é uma árvore binária de busca em que cada nó é vermelho ou preto. Uma subárvore vazia conta como
preta. Estes **invariantes** valem entre uma operação e outra:

1. a raiz é preta;
2. um nó vermelho não tem filho vermelho;
3. todo caminho de um nó até uma subárvore vazia passa pelo mesmo número de nós pretos.

O número da terceira regra, sem contar o próprio nó, é a **altura preta** do nó.

### Por que ela é baixa

Seja $b$ o número de nós pretos em cada caminho da raiz até uma subárvore vazia. Uma árvore cujos caminhos têm todos $b$
nós pretos tem pelo menos $2^b - 1$ chaves: só com nós pretos ela é uma árvore cheia de $b$ níveis, e os vermelhos só
acrescentam chaves. Por outro lado, pelo menos metade dos nós do caminho mais longo é preta, porque a raiz é preta e
nunca há dois vermelhos seguidos. Esse caminho tem $h + 1$ nós, então $b \geq (h + 1) / 2$, e

$$
n \geq 2^{(h + 1) / 2} - 1 \quad \Longrightarrow \quad h \leq 2 \log_2 (n + 1) - 1.
$$

### Inserção

Uma chave nova entra como em qualquer árvore binária de busca, num nó **vermelho**. A regra 3 continua valendo, porque os
caminhos têm o mesmo número de nós pretos. Se o pai dele é preto, acabou. Se o pai é vermelho, a regra 2 foi quebrada, e o
conserto olha o **tio** do nó, o irmão do pai. O avô é preto, porque o filho dele é vermelho.

| Caso | Tio | Nó | O que fazer |
|---|---|---|---|
| 1 | vermelho | qualquer | o pai e o tio ficam pretos e o avô vermelho; continue a partir do avô |
| 2 | preto | interno: do lado do tio | uma rotação do pai para fora, que dá o caso 3 |
| 3 | preto | externo | o pai preto, o avô vermelho, e uma rotação do avô para o lado do tio: acabou |

O caso 1 leva o problema dois níveis acima e não roda nada; os casos 2 e 3 o terminam. Então uma inserção faz no máximo
duas rotações, qualquer que seja a altura da árvore. Se o problema chega à raiz, ela volta a ser preta, o que soma um
preto a todos os caminhos.

### Exemplo resolvido: de 1 a 8 em ordem

O teste `insertions` os insere. Aqui, os nós vermelhos estão entre parênteses:

| Chave | O que acontece | A raiz, depois cada nível |
|---|---|---|
| 1 | a raiz fica preta | 1 |
| 2 | pai preto | 1 / (2) |
| 3 | pai 2 vermelho, tio vazio, externo: caso 3, rotação no 1 | 2 / (1) (3) |
| 4 | pai 3 vermelho, tio 1 vermelho: caso 1, e a raiz volta a ser preta | 2 / 1 3 / (4) |
| 5 | pai 4 vermelho, tio vazio, externo: caso 3, rotação no 3 | 2 / 1 4 / (3) (5) |
| 6 | pai 5 vermelho, tio 3 vermelho: caso 1; o pai do 4 é preto | 2 / 1 (4) / 3 5 / (6) |
| 7 | pai 6 vermelho, tio vazio, externo: caso 3, rotação no 5 | 2 / 1 (4) / 3 6 / (5) (7) |
| 8 | pai 7 vermelho, tio 5 vermelho: caso 1; agora o 6 é vermelho abaixo do 4 vermelho, com o tio 1 preto: caso 3, rotação no 2 | 4 / (2) (6) / 1 3 5 7 / (8) |

A última chave mostra os dois tipos de conserto, um depois do outro:

```mermaid
flowchart LR
    subgraph a ["o 8 entra: 7 e 8 são vermelhos"]
        a2["2"] --> a1["1"] & a4["(4)"]
        a4 --> a3["3"] & a6["6"]
        a6 --> a5["(5)"] & a7["(7)"]
        a7 --> a8["(8)"]
    end
    subgraph b ["caso 1 no 6: 4 e 6 são vermelhos"]
        b2["2"] --> b1["1"] & b4["(4)"]
        b4 --> b3["3"] & b6["(6)"]
        b6 --> b5["5"] & b7["7"]
        b7 --> b8["(8)"]
    end
    subgraph c ["caso 3: rotação no 2"]
        c4["4"] --> c2["(2)"] & c6["(6)"]
        c2 --> c1["1"] & c3["3"]
        c6 --> c5["5"] & c7["7"]
        c7 --> c8["(8)"]
    end
    a --> b --> c
```

### Remoção

Um nó com dois filhos recebe a chave seguinte, e sai no lugar dele o nó dessa chave, que tem no máximo um filho. Se o nó
que sai é vermelho, os caminhos mantêm os seus nós pretos. Se ele é preto e o filho é vermelho, o filho fica preto e
compensa. Senão, os caminhos por aquele lugar têm um nó preto a menos que os outros, e o conserto olha o **irmão** do
lugar, que não pode ser vazio. Os sobrinhos são os filhos do irmão, e o externo é o que está mais longe do lugar.

| Caso | Irmão | Sobrinhos | O que fazer |
|---|---|---|---|
| 1 | vermelho | pretos | o irmão preto, o pai vermelho, e uma rotação do pai para o lado do lugar; o irmão novo é preto: siga para os outros casos |
| 2 | preto | os dois pretos | o irmão vermelho: agora falta um preto nos dois lados; continue a partir do pai, ou pare nele se ele for vermelho, deixando-o preto |
| 3 | preto | só o interno é vermelho | o sobrinho interno preto, o irmão vermelho, e uma rotação do irmão para fora, que dá o caso 4 |
| 4 | preto | o externo é vermelho | o irmão fica com a cor do pai, o pai e o sobrinho externo ficam pretos, e uma rotação do pai para o lado do lugar: acabou |

Só o caso 2 sobe, e ele não roda nada. Depois do caso 1, o pai é vermelho, então um caso 2 termina ali. A pior sequência é
1, 3 e 4: três rotações.

Cada caso, nas menores árvores que o têm, como os testes de unidade as montam. De cada uma sai o 1:

```mermaid
flowchart LR
    subgraph four ["caso 4: irmão 3, sobrinho externo 4"]
        a2["2"] --> a1["1: sai"] & a3["3"]
        a3 --> a4["(4)"]
    end
    subgraph four2 ["uma rotação"]
        b3["3"] --> b2["2"] & b4["4"]
    end
    four --> four2
```

```mermaid
flowchart LR
    subgraph three ["caso 3: irmão 4, sobrinho interno 3"]
        a2["2"] --> a1["1: sai"] & a4["4"]
        a4 --> a3["(3)"]
    end
    subgraph three2 ["rotação no 4: caso 4"]
        b2["2"] --> b1["vazia"] & b3["3"]
        b3 --> b4["(4)"]
    end
    subgraph three3 ["rotação no 2"]
        c3["3"] --> c2["2"] & c4["4"]
    end
    three --> three2 --> three3
```

```mermaid
flowchart LR
    subgraph one ["caso 1: o irmão 4 é vermelho"]
        a2["2"] --> a1["1: sai"] & a4["(4)"]
        a4 --> a3["3"] & a5["5"]
        a5 --> a6["(6)"]
    end
    subgraph one2 ["rotação no 2: o irmão é o 3, caso 2"]
        b4["4"] --> b2["(2)"] & b5["5"]
        b2 --> b1["vazia"] & b3["3"]
        b5 --> b6["(6)"]
    end
    subgraph one3 ["o 3 fica vermelho e o 2 preto"]
        c4["4"] --> c2["2"] & c5["5"]
        c2 --> c3["(3)"]
        c5 --> c6["(6)"]
    end
    one --> one2 --> one3
```

### Custo

Uma busca, uma inserção ou uma remoção desce um caminho e sobe no máximo o mesmo: $O(\log n)$. As rotações são no máximo 2
numa inserção e 3 numa remoção, enquanto uma remoção numa árvore AVL pode rodar em todos os níveis. As cores podem mudar
até o topo, mas mudar um bit é mais barato que mover ponteiros.

### No código

- Os dois filhos de um nó estão no vetor `child[2]`, então `child[side]` e `child[!side]` fazem de cada caso e do espelho
  dele um trecho só em `red_black_tree.c`.
- `rotate(tree, node, side)` desce o nó para um lado. Ela também muda as ligações para os pais, de que o conserto precisa
  para subir sem recursão.
- `repair_insertion()` e `repair_removal()` são as duas tabelas, com o número de cada caso num comentário.
- Uma subárvore vazia é `NULL`, que não tem pai a quem perguntar, então `repair_removal()` recebe o pai à parte.
- `red_black_check()` percorre a árvore em ordem e confere as três regras, a ordem das chaves e as ligações.

## Árvores B

Ler de um disco custa uma página por vez, traga ela uma chave ou duzentas. Numa árvore binária, cada nível é mais um nó, e
muitas vezes mais uma página: com 10 milhões de chaves, pelo menos 23 arestas da raiz até o nó mais fundo. Uma árvore B
faz o nó do tamanho de uma página. Cada nó divide então as chaves não em duas partes, mas em centenas, e a árvore tem
poucos níveis.

Com um **grau mínimo** $t \geq 2$, os **invariantes** são:

1. todo nó tem no máximo $2t - 1$ chaves, em ordem crescente, e todo nó, menos a raiz, tem pelo menos $t - 1$;
2. um nó com $k$ chaves é uma folha ou tem $k + 1$ filhos, e as chaves do filho $i$ estão entre as chaves $i - 1$ e $i$ do
   nó;
3. todas as folhas estão no mesmo nível.

### Por que ela é baixa

A árvore de altura $h$ com menos chaves tem uma chave na raiz, dois filhos, e $t - 1$ chaves em todos os outros nós. Há
$2 t^{i - 1}$ nós na profundidade $i$, então

$$
n \geq 1 + (t - 1) \sum_{i = 1}^{h} 2 t^{i - 1} = 2 t^h - 1
\quad \Longrightarrow \quad h \leq \log_t \frac{n + 1}{2}.
$$

O grau vem da página. Com páginas de 4096 bytes, entradas de 16 bytes (uma chave e um valor) e números de página de 8
bytes, um nó cheio ocupa $16 (2t - 1) + 8 \cdot 2t = 48t - 16$ bytes, o que cabe até $t = 85$. Com 10 milhões de chaves,
$`h \leq \log_{85} 5\,000\,000{,}5 \approx 3{,}47`$: no máximo 4 páginas para qualquer busca, e em geral 3 do disco, porque
a raiz pode ficar na memória.

### Busca

Em cada nó, uma busca binária acha a chave ou o filho que pode tê-la. As comparações somam $O(\log n)$, como numa árvore
binária; a diferença é que elas acontecem em $O(\log_t n)$ nós.

### Inserção

Uma chave sempre entra numa folha. Se a folha está cheia, com $2t - 1$ chaves, ela precisa ser **dividida**: a chave do
meio sobe para o pai, e as $t - 1$ chaves de cada lado dela viram dois nós. O pai precisa de espaço para a chave que sobe.
Em vez de voltar para cima e abrir espaço, a inserção divide todo nó cheio na descida, antes de entrar nele, de modo que o
pai de um nó cheio nunca está cheio. Quando a raiz está cheia, uma raiz nova é feita acima dela. Esse é o único jeito de a
árvore crescer em altura, e é por isso que as folhas estão sempre no mesmo nível.

```text
inserir(x):
    se a raiz está cheia: faça uma raiz nova acima dela e divida a antiga
    nó = raiz
    enquanto nó não é folha:
        i = o filho de nó que pode ter x
        se o filho i está cheio:
            divida-o; a chave do meio agora é a chave i de nó
            se x > chave i: i = i + 1
        nó = filho i
    ponha x no lugar dele em nó
```

### Exemplo resolvido: dez chaves com $t = 2$

O teste `insertions` insere 10, 20, ..., 100 com no máximo 3 chaves num nó. Uma barra separa os filhos de nós diferentes:

| Chave | O que acontece | Árvore |
|---|---|---|
| 10, 20, 30 | uma folha, agora cheia | [10 20 30] |
| 40 | a raiz se divide, e o 20 sobe | [20] → [10] [30 40] |
| 50, 60 | [30 40 50] se divide antes do 60 | [20 40] → [10] [30] [50 60] |
| 70, 80 | [50 60 70] se divide antes do 80 | [20 40 60] → [10] [30] [50] [70 80] |
| 90 | a raiz está cheia e se divide, embora a folha tenha espaço | [40] → [20] [60] → [10] [30] / [50] [70 80 90] |
| 100 | [70 80 90] se divide, e o 80 sobe | [40] → [20] [60 80] → [10] [30] / [50] [70] [90 100] |

```mermaid
flowchart TB
    r["40"] --> a["20"] & b["60 80"]
    a --> c["10"] & d["30"]
    b --> e["50"] & f["70"] & g["90 100"]
```

### Remoção

Tirar uma chave de uma folha com o mínimo de $t - 1$ chaves quebraria a primeira regra. Como na inserção, a remoção desce
uma vez só e prepara cada nó antes de entrar nele, aqui dando a ele pelo menos $t$ chaves:

- **Empréstimo:** se um irmão ao lado dele tem $t$ chaves ou mais, a chave do pai que fica entre os dois desce para o nó,
  e a chave mais próxima do irmão sobe para o lugar dela, com o filho que estava ao lado.
- **Junção:** se os irmãos ao lado também têm o mínimo, o nó, um deles e a chave entre os dois viram um nó só, com
  $2t - 1$ chaves. O pai pode perder essa chave, porque foi preparado antes.

Quando a chave é achada numa folha, ela sai. Quando é achada num nó com filhos, uma chave de uma folha fica no lugar dela:
a maior do filho anterior, se esse filho tem pelo menos $t$ chaves, ou a menor do filho seguinte. Se os dois filhos têm o
mínimo, eles são juntados com a chave no meio, e a remoção continua no nó juntado. Se a raiz fica sem chaves, o único
filho dela vira a raiz, e a árvore perde um nível.

### Exemplo resolvido

O teste `removals` começa da árvore acima:

| Chave | O que acontece | Árvore |
|---|---|---|
| 100 | numa folha com chaves de sobra | [40] → [20] [60 80] → [10] [30] / [50] [70] [90] |
| 70 | [70] e os irmãos têm o mínimo: [70] se junta com o 80 e com [90], e o 70 sai | [40] → [20] [60] → [10] [30] / [50] [80 90] |
| 40 | na raiz, com [20] e [60] no mínimo: eles se juntam em volta do 40, e a árvore perde um nível; o 40 fica entre [30] e [50], que também se juntam, e ele sai da folha | [20 60] → [10] [30 50] [80 90] |
| 10 | [10] tem o mínimo e [30 50] não: o 20 desce e o 30 sobe | [30 60] → [20] [50] [80 90] |

### Custo

As duas descem um caminho, com no máximo uma divisão, ou um empréstimo ou uma junção, por nível, e cada uma move $O(t)$
chaves: $O(t \log_t n)$ passos na memória e $O(\log_t n)$ nós lidos e escritos. Para dados num disco, o segundo número é o
que conta.

### No código

- `b_tree.h` é a interface, e `node_t` só é declarado em `b_tree.c`: um nó é um bloco de memória com as suas entradas e, a
  não ser que seja uma folha, os seus filhos.
- `split_child()`, `borrow_from_left()`, `borrow_from_right()` e `merge_children()` são as quatro mudanças, e
  `prepare_child()` escolhe entre as três últimas.
- `b_tree_insert()` e `remove_key()` são laços, porque nenhuma volta para cima.
- `b_tree_search()` e `b_tree_range()` contam os nós que leem, que representam as páginas de um índice.
- `b_tree_check()` confere o número de chaves de cada nó, a ordem de todas as chaves e o nível das folhas.

## As três lado a lado

| | Árvore AVL | Árvore rubro-negra | Árvore B |
|---|---|---|---|
| O que se mantém | as alturas de dois irmãos diferem no máximo em 1 | cores, com o mesmo número de pretos em todo caminho | de $t - 1$ a $2t - 1$ chaves num nó, e todas as folhas num nível |
| Altura | $< 1{,}45 \log_2 (n + 2)$ | $\leq 2 \log_2 (n + 1) - 1$ | $\leq \log_t \frac{n + 1}{2}$ |
| Inserção | no máximo 2 rotações | no máximo 2 rotações, $O(\log n)$ cores | $O(\log_t n)$ divisões |
| Remoção | $O(\log n)$ rotações | no máximo 3 rotações, $O(\log n)$ cores | $O(\log_t n)$ empréstimos e junções |
| A mais em cada nó | a altura | um bit | o espaço para até $2t - 1$ chaves |
| Boa para | muitas buscas na memória | muitas mudanças na memória | dados lidos por páginas |

O programa `tree_comparison` põe as mesmas chaves nas três. Com 64.000 chaves em ordem aleatória, a árvore AVL tem altura
18 com 0,698 rotação por inserção, a rubro-negra, 19 com 0,587, e uma árvore B com $t = 64$ tem altura 2. Em ordem
crescente, a AVL tem altura 15 e a rubro-negra, 28, perto do limite dela, que é 30. A tabela toda está no
[README da árvore rubro-negra](../data-structures/red-black-tree/README.pt-BR.md#a-comparação).

As duas árvores deste texto são parentes: juntar cada nó preto de uma rubro-negra com os seus filhos vermelhos dá uma
árvore B com $t = 2$, em que um nó tem de 1 a 3 chaves e todas as folhas estão no mesmo nível, o da altura preta. Uma
divisão, nessa árvore, é o caso 1 da inserção.

## Erros comuns

- **Inserir em preto.** Isso mantém a regra 2 e quebra a regra 3 em todos os caminhos pelo nó novo, o que é mais difícil
  de consertar. Insira em vermelho.
- **Testar a cor de uma subárvore vazia.** O tio e os sobrinhos podem ser vazios, e contam como pretos. `is_red()` em
  `red_black_tree.c` responde também para `NULL`.
- **Esquecer de olhar de novo depois do caso 1 da remoção.** A rotação muda o irmão, e os casos que vêm em seguida são
  sobre o novo.
- **Dividir um filho de um pai cheio.** A chave do meio não tem para onde ir. Divida na descida, ou volte para cima.
- **Mover as chaves de um nó e deixar os filhos para trás.** Um empréstimo leva um filho junto com a chave, do lado certo,
  ou as chaves acabam abaixo do nó errado. A conferência da ordem acha isso, e uma busca que ainda dá certo por sorte,
  não.
- **Testar só com poucas chaves.** Os casos mais raros de uma remoção precisam de um certo formato para aparecer. Os testes
  deste repositório montam cada formato e depois rodam milhares de operações aleatórias com a conferência depois de cada
  uma.

## Teste-se

1. Que chaves, inseridas numa rubro-negra só com 10 e 20, dão o caso 2 da inserção? Tente com `insert` em
   `build/red-black-tree/red_black_set` e procure as 2 rotações.
2. Uma rubro-negra pode ter só nós pretos? Que tamanhos uma árvore assim pode ter? Insira de 1 a 4 e remova o 4 para ver
   uma.
3. Por que um nó vermelho com um filho só não pode existir entre uma operação e outra?
4. Com $t = 3$, quantas chaves uma árvore B de altura 1 pode ter, no mínimo e no máximo? Veja a menor com `degree 3`,
   `insert 1 2 3 4 5 6` e `remove 6` em `build/b-tree/b_tree_index`.
5. Na árvore do primeiro exemplo de árvore B, que chave você pode remover para o nó `20` pegar emprestado de `60 80`? Tente
   com `remove`.

## Referências

- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. Elsevier, 2012. Árvores rubro-negras e árvores B, com os casos de cada operação e as demonstrações das alturas.
- ZIVIANI, N. Projeto de algoritmos com implementações em Pascal e C. 2. ed. Thomson, 2004. Árvores balanceadas e pesquisa em memória secundária, com código em C.
- GUIBAS, L. J.; SEDGEWICK, R. A dichromatic framework for balanced trees. 19th Annual Symposium on Foundations of Computer Science, 1978. O artigo que descreve árvores balanceadas com duas cores.
- BAYER, R.; MCCREIGHT, E. M. Organization and maintenance of large ordered indexes. Acta Informatica, 1(3), 1972. O artigo que apresentou a árvore B, para índices em disco.

O ISBN ou o DOI de cada um está nas [referências da área](../../docs/references/algorithms-and-data-structures.md).
