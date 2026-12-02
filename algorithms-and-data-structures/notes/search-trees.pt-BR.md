[English](search-trees.md) · **Português**

# Árvores de busca: árvores binárias de busca e árvores AVL

Uma árvore binária de busca guarda as suas chaves em ordem do jeito que a busca binária lê um vetor ordenado,
mas em nós ligados por ponteiros, então uma chave pode ser posta ou tirada sem mover as outras. O custo dela
depende da sua altura, que pode ser qualquer valor de $\log_2 n$ a $n$; uma árvore AVL mantém a altura perto
de $\log_2 n$ com rotações depois de cada mudança. As árvores rubro-negras e as árvores B, dois outros jeitos de fazer
isso, estão em [Árvores balanceadas](balanced-trees.pt-BR.md).

**Antes de ler:** nós ligados, em [Estruturas lineares](linear-structures.pt-BR.md); busca binária, em
[Ordenação e busca](sorting-and-searching.pt-BR.md); e recursão.
**Neste repositório:** [árvore binária de busca](../data-structures/binary-search-tree/README.pt-BR.md) e
[árvore AVL](../data-structures/avl-tree/README.pt-BR.md).

$n$ é o número de chaves. A altura $h$ de uma árvore é o número de arestas do seu caminho mais longo da raiz
para baixo, então uma árvore com um nó tem altura 0.

## Árvores binárias de busca

Cada nó tem uma chave e até dois filhos, e toda chave da sua subárvore esquerda é menor que a dele, e toda
chave da sua subárvore direita é maior. A busca compara com a raiz e vai para a esquerda ou para a direita,
como a busca binária vai para uma metade do vetor, então cada comparação desce um nível.

### Como funciona

```text
inserir(t, x):
    se t é vazia: devolva um nó novo com x
    se x < t.chave: t.esquerda = inserir(t.esquerda, x)
    se x > t.chave: t.direita = inserir(t.direita, x)
    devolva t                                   (uma chave igual não é inserida de novo)
```

A busca segue o mesmo caminho e para na chave ou numa subárvore vazia. Os três percursos visitam todos os nós:
**em ordem** visita a subárvore esquerda, o nó e a subárvore direita, o que dá as chaves ordenadas; **pré-ordem**
visita o nó antes das suas subárvores, e **pós-ordem**, depois delas.

### Exemplo resolvido

O teste `insert-print-remove` insere 50, 30, 70, 20, 40, 60 e 80:

```mermaid
flowchart TB
    n50["50"] --> n30["30"] & n70["70"]
    n30 --> n20["20"] & n40["40"]
    n70 --> n60["60"] & n80["80"]
```

| Percurso | O que o programa imprime |
|---|---|
| Em ordem | `20 30 40 50 60 70 80` |
| Pré-ordem | `50 30 20 40 70 60 80` |
| Pós-ordem | `20 40 30 60 80 70 50` |

### Remoção

Remover um nó depende dos seus filhos:

- **Nenhum filho:** desligue-o.
- **Um filho:** o filho fica no lugar dele.
- **Dois filhos:** troque-o pelo seu **antecessor**, a maior chave da subárvore esquerda, que é o nó mais à
  direita ali e por isso não tem filho direito; se o antecessor tiver um filho esquerdo, esse filho fica no
  lugar do antecessor. A menor chave da subárvore direita, o **sucessor**, serve do mesmo jeito.

O teste `remove-with-predecessor-child` insere 50, 30, 70, 20, 40 e 35, e remove o 50, que tem dois filhos. O
antecessor dele é o 40, e o 40 tem um filho esquerdo, o 35:

```mermaid
flowchart TB
    subgraph before ["antes: remover o 50"]
        a50["50"] --> a30["30"] & a70["70"]
        a30 --> a20["20"] & a40["40, o antecessor"]
        a40 --> a35["35"]
    end
    subgraph after ["depois: 40 na raiz, 35 no antigo lugar dele"]
        b40["40"] --> b30["30"] & b70["70"]
        b30 --> b20["20"] & b35["35"]
    end
    before --> after
```

O programa então imprime `20 30 35 40 70` em ordem e `40 30 20 35 70` em pré-ordem.

### Custo

Busca, inserção e remoção percorrem um caminho a partir da raiz, então cada uma leva $\Theta(h)$, e os
percursos levam $\Theta(n)$. O que muda é a altura:

- chaves inseridas em ordem aleatória dão uma profundidade média de cerca de $2 \ln n \approx 1{,}39 \log_2 n$;
- chaves inseridas em ordem dão um caminho, $h = n - 1$, e cada operação vira uma caminhada por uma lista.

Uma árvore de altura $h$ guarda no máximo $2^{h+1} - 1$ chaves, então $h \geq \lfloor \log_2 n \rfloor$
qualquer que seja a ordem.

### No código

`insert()` em `binary_search_tree.c` é o pseudocódigo. `remove_node()` recebe um ponteiro para o ponteiro que
leva ao nó, `node_t **root`, para poder mudar esse ponteiro no lugar, e `largest_node()` acha o antecessor e
liga o filho esquerdo dele onde ele estava. `insert_random()` insere chaves sorteadas com `rand() % 1000`,
perto da ordem aleatória do caso médio.

## Árvores AVL

Uma árvore AVL é uma árvore binária de busca em que, em todo nó, as alturas das duas subárvores diferem no
máximo em um. O **fator de balanceamento** de um nó é

$$
BF = h_{\text{esquerda}} - h_{\text{direita}},
$$

com $-1$ como altura de uma subárvore vazia, e todo nó o mantém em $`\{-1, 0, 1\}`$. Uma inserção ou uma remoção
muda as alturas só ao longo do seu caminho, então depois dela a árvore sobe de volta por esse caminho e
corrige o primeiro nó cujo fator virou $\pm 2$.

### Como funciona

Uma **rotação** gira um nó e um dos seus filhos sem quebrar a ordem das chaves. Uma rotação à esquerda em $x$,
cujo filho direito é $y$:

```text
rotação_à_esquerda(x):
    y = x.direita
    x.direita = y.esquerda    (as chaves entre x e y continuam entre eles)
    y.esquerda = x
    atualiza a altura de x, depois a de y
    devolva y                 (y fica no lugar de x)
```

Uma rotação à direita é o espelho. Quais rotações corrigem um nó com $BF = \pm 2$ depende de onde a chave nova
entrou:

| A chave nova entrou na | Caso | Correção |
|---|---|---|
| subárvore esquerda do filho esquerdo | esquerda-esquerda | uma rotação à direita no nó |
| subárvore direita do filho direito | direita-direita | uma rotação à esquerda no nó |
| subárvore direita do filho esquerdo | esquerda-direita | uma rotação à esquerda no filho esquerdo, depois uma à direita no nó |
| subárvore esquerda do filho direito | direita-esquerda | uma rotação à direita no filho direito, depois uma à esquerda no nó |

### Exemplo resolvido

O teste `create-ascending` cria a árvore de 1 a 7. Cada valor entra à direita da árvore, então toda correção é
um caso direita-direita e uma rotação à esquerda:

```mermaid
flowchart TB
    subgraph s3 ["inserir 3: BF do 1 é -2, rotação à esquerda no 1"]
        c2["2"] --> c1["1"] & c3["3"]
    end
    subgraph s5 ["inserir 4, depois 5: BF do 3 é -2, rotação à esquerda no 3"]
        e2["2"] --> e1["1"] & e4["4"]
        e4 --> e3["3"] & e5["5"]
    end
    subgraph s6 ["inserir 6: BF do 2 é -2, rotação à esquerda no 2"]
        f4["4"] --> f2["2"] & f5["5"]
        f2 --> f1["1"] & f3["3"]
        f5 --> f6["6"]
    end
    subgraph s7 ["inserir 7: BF do 5 é -2, rotação à esquerda no 5"]
        g4["4"] --> g2["2"] & g6["6"]
        g2 --> g1["1"] & g3["3"]
        g6 --> g5["5"] & g7["7"]
    end
    s3 --> s5 --> s6 --> s7
```

Na rotação no 2, a subárvore esquerda do 4, com o 3, passa para a direita do 2: as chaves entre 2 e 4
continuam entre eles. O programa imprime a pré-ordem `4 2 1 3 6 5 7`, todos com $BF = 0$.

Inserir 10, 5 e 7 dá um caso esquerda-direita: o 7 entra na subárvore direita do 5, o filho esquerdo do 10.
Uma rotação à esquerda no 5 o transforma num caso esquerda-esquerda, e uma rotação à direita no 10 termina:

```mermaid
flowchart LR
    subgraph a ["10, 5, 7: BF do 10 é 2"]
        a10["10"] --> a5["5"]
        a5 --> a7["7 (à direita do 5)"]
    end
    subgraph b ["rotação à esquerda no 5"]
        b10["10"] --> b7["7"]
        b7 --> b5["5 (à esquerda do 7)"]
    end
    subgraph c ["rotação à direita no 10"]
        c7["7"] --> c5["5"] & c10["10"]
    end
    a --> b --> c
```

### Remoção

Uma remoção desliga um nó como numa árvore binária de busca e corrige os fatores na volta, e pode precisar de
uma rotação em cada nível do caminho. O teste `insert-and-delete` monta o 10 com os filhos 5 e 15, e o 3
abaixo do 5, e depois remove o 10. O programa copia o sucessor, 15, para a raiz e remove o 15 da subárvore
direita; a raiz fica então com $BF = 2$, e uma rotação à direita põe o 5 na raiz, com os filhos 3 e 15.

### Custo

O menor número de nós que uma árvore AVL de altura $h$ pode ter, $N(h)$, vem de uma raiz, uma subárvore de
altura $h - 1$ e uma de altura $h - 2$:

$$
N(h) = N(h-1) + N(h-2) + 1, \qquad N(0) = 1, \quad N(1) = 2.
$$

É a recorrência de Fibonacci mais um, então $N(h)$ cresce como $\varphi^h$, com $\varphi \approx 1{,}618$, e uma
árvore de $n$ nós tem $h < 1{,}45 \log_2 (n + 2)$. Busca, inserção e remoção levam $\Theta(\log n)$, cada
rotação muda um número fixo de ponteiros em $\Theta(1)$, e uma inserção precisa de no máximo uma rotação
simples ou dupla.

### No código

- O campo `bf` de cada nó guarda a altura da sua subárvore, 0 para uma folha, e `balance_factor()` calcula o
  fator a partir das alturas dos dois filhos.
- `insert()` e `remove_value()` conferem `balance_factor(T) == 2` ou `== -2` na volta e chamam
  `ll_rotation()`, `rr_rotation()`, `lr_rotation()` ou `rl_rotation()`.
- `rotate_left()` e `rotate_right()` escrevem as novas alturas dos dois nós que movem.
- Depois de cada operação do menu, o `main` também chama `update_all_bf()`, que visita todos os nós, então
  cada operação custa $\Theta(n)$ neste programa, embora a operação na árvore custe $\Theta(\log n)$.

## Erros comuns

- **Misturar a altura e o fator de balanceamento.** As rotações de `avl_tree.c` escreviam um fator de
  balanceamento no campo que guarda a altura, até uma correção neste repositório. Uma árvore criada de 1 a 29
  ficava então com altura 13 em vez de 4, e uma de 1 a 7509 com altura 3753 em vez de 12: as inserções
  seguintes liam alturas erradas e paravam de rodar.
- **Inserir chaves ordenadas numa árvore binária de busca simples.** A árvore vira um caminho, cada operação
  custa $\Theta(n)$, e uma função recursiva pode estourar a pilha num caminho longo o bastante.
- **Não devolver a nova raiz de uma subárvore.** Uma rotação muda qual nó fica no topo de uma subárvore, então
  a função que roda precisa devolvê-lo e quem a chamou precisa guardá-lo, como em
  `T->left = insert(T->left, x)`.
- **Remover um nó com dois filhos desligando-o.** As duas subárvores dele precisam de um pai: copie o
  antecessor ou o sucessor e remova esse nó no lugar, que tem no máximo um filho.

## Teste-se

1. Insira 1, 2, 3, 4 e 5, nessa ordem, numa árvore binária de busca e numa árvore AVL. Qual é a altura de
   cada uma?
2. Na árvore de `insert-print-remove`, que nó fica no lugar do 30 quando o 30 é removido? O teste o remove;
   confira a linha em ordem que ele imprime em seguida.
3. Por que uma rotação à esquerda mantém as chaves em ordem? Use a subárvore que passa de $y$ para $x$.
4. Qual é o menor número de nós de uma árvore AVL de altura 3, e como é uma árvore assim?
5. Crie uma árvore de 1 a 15 com a opção 1 de `avl_tree.c`: `make build/avl-tree/avl_tree && build/avl-tree/avl_tree < tests/avl-tree/avl_tree/create-fifteen-ascending.in`,
   em `algorithms-and-data-structures/data-structures`. Que chave fica na raiz, e por quê?

## Referências

- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. Elsevier, 2012. Árvores binárias de busca, rotações e árvores de busca balanceadas.
- ZIVIANI, N. Projeto de algoritmos com implementações em Pascal e C. 2. ed. Thomson, 2004. Árvores de pesquisa, com código em C.
- SANTOS, C. S.; AZEREDO, P. A. Tabelas: organização e pesquisa. Bookman, 2008. Tabelas organizadas para a pesquisa.

O ISBN de cada livro está nas [referências da área](../../docs/references/algorithms-and-data-structures.md).
