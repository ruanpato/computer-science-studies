[English](subword-tokenization.md) · **Português**

# Tokenização em subpalavras

Um modelo de linguagem lê números, e não letras. Alguma coisa precisa cortar um texto em unidades, os **tokens**, e dar um
número a cada uma, o **id** dela. Este texto explica por que as unidades de hoje são partes de palavras, como a
codificação de pares de bytes (BPE) as aprende num corpus, como ela codifica um texto que nunca viu, e por que começar
pelos bytes significa que nada se perde.

**Antes de ler:** o que são um corpus e um vocabulário, como em
[Modelos de linguagem de n-gramas](ngram-language-models.pt-BR.md), e que um computador guarda um texto como bytes.
**Neste repositório:** o [tokenizador por codificação de pares de bytes](../nlp/bpe-tokenizer/README.pt-BR.md), cujos
testes conferem os números dos exemplos abaixo.

## Palavras ou caracteres?

Duas unidades vêm primeiro à cabeça, e cada uma falha de um lado.

**As palavras** dão sequências curtas, mas a lista delas não tem fim. Nas frases de treino do treebank Bosque há 32.791
cadeias diferentes entre espaços, e 17% das que estão nas frases de teste não estão entre elas. Um modelo com um vocabulário
de palavras precisa trocar todas elas por um token como `<unk>`, e o texto de onde elas vieram se perde. *Investigar*,
*investigou* e *investigação* também são três números sem relação entre si.

**Os caracteres** são poucos, e quase nenhum é novo. Só que as sequências são seis vezes mais longas, e um modelo precisa
gastar trabalho descobrindo, uma vez após a outra, que *d*, *e* e um espaço formam *de*.

Um vocabulário de **subpalavras** mistura os dois: tem os caracteres, as palavras frequentes e as partes de palavras que são
frequentes. *De* é um token, *impermeabilização* são vários, e nada é desconhecido.

```mermaid
flowchart LR
    C["caracteres<br/>poucas unidades, sequências longas"] --> S["subpalavras<br/>um número escolhido de unidades"]
    S --> W["palavras<br/>sequências curtas, unidades sem fim"]
```

## Bytes

### Como funciona

O [UTF-8](https://www.rfc-editor.org/rfc/rfc3629) escreve cada caractere em um a quatro bytes. Os 128 caracteres do ASCII
usam um; as letras acentuadas do português, dois; a maioria dos caracteres chineses, três; os emoji, quatro.

| Caractere | Código | Bytes |
|---|---|---|
| a | U+0061 | `61` |
| ã | U+00E3 | `c3 a3` |
| 鴨 | U+9D28 | `e9 b4 a8` |
| 🦆 | U+1F986 | `f0 9f a6 86` |

Se o vocabulário tem os 256 bytes, ele consegue escrever qualquer texto que exista, inclusive letras, sinais e alfabetos que o
corpus nunca teve. O preço é que um token pode ser uma **parte de um caractere**: o byte `c3` sozinho não é uma letra. Isso não
faz mal enquanto os tokens ficam juntos, já que os bytes lado a lado são o texto de novo. Uma lista de ids cortada no meio de
um caractere, como acontece enquanto um modelo escreve um id por vez, tem um fim que ainda não pode ser lido.

### Duas maneiras de escrever a mesma letra

O Unicode pode escrever `ã` como um caractere, U+00E3, ou como dois: `a` e o til combinante U+0303. Na tela eles são iguais, e os
bytes são diferentes, `c3 a3` e `61 cc 83`, e por isso recebem tokens diferentes. Um tokenizador pode *normalizar* o texto antes,
o que os torna iguais e perde qual dos dois era. Um que promete devolver exatamente o que entrou não pode fazer isso.

## Aprender as fusões

### Como funciona

A codificação de pares de bytes era um método de compressão. Sennrich, Haddow e Birch a usaram para cortar palavras: comece com
os caracteres de cada palavra, conte os pares de símbolos vizinhos no corpus inteiro, troque o par mais frequente por um símbolo
novo, e repita. Quantas vezes repetir é a única coisa a escolher. Com bytes no lugar dos caracteres, é a BPE em nível de bytes de
Wang, Cho e Gu.

```text
palavras ← cada pedaço diferente do texto, como os bytes dele, e quantas vezes aparece
fusões ← lista vazia
enquanto houver menos fusões do que o pedido:
    conte os pares de vizinhos de cada pedaço, vezes quantas vezes o pedaço aparece
    par ← o mais frequente; num empate, o de ids mais baixos
    se o par aparece só uma vez: pare
    acrescente o par às fusões; o token dele recebe o próximo id
    troque o par pelo token dele em cada pedaço, da esquerda para a direita
```

Três detalhes decidem o resultado:

- **Os pedaços.** O texto é cortado antes, aqui em palavras com o espaço que vem antes delas, números e pontuação, e nenhum par
  atravessa um corte. Cada pedaço diferente é guardado uma vez, com uma contagem, e o corpus encolhe para uma lista de pedaços.
  Isso também impede que o fim de uma palavra grude no começo da seguinte.
- **Os empates.** Vários pares costumam ter a mesma contagem. Alguma regra precisa escolher, e dois programas com regras
  diferentes aprendem listas diferentes. A regra aqui é o menor id da esquerda e, depois, o menor id da direita.
- **As sequências de uma letra.** Em `aaa` o par `a a` aparece duas vezes, mas só um pode ser juntado. São as duas primeiras letras.

### Exemplo resolvido

O texto `papa pata pato` tem os pedaços `papa`, `␣pata` e `␣pato`, em que `␣` é um espaço.

| Passo | Pedaços | Pares mais frequentes | Fusão |
|---|---|---|---|
| 0 | p a p a · ␣ p a t a · ␣ p a t o | p a: 4 · ␣ p: 2 · a t: 2 | `pa`, id 256 |
| 1 | pa pa · ␣ pa t a · ␣ pa t o | ␣ pa: 2 · pa t: 2 | `␣pa`, id 257 |
| 2 | pa pa · ␣pa t a · ␣pa t o | ␣pa t: 2 | `␣pat`, id 258 |
| 3 | pa pa · ␣pat a · ␣pat o | todos: 1 | nenhuma |

No passo 1 há um empate. O token da esquerda do primeiro par é o espaço, byte 32, e o do segundo é 256, então o primeiro vence.
Repare no que foi achado: um começo comum de palavras, `␣pat`, sem que ninguém dissesse o que é uma palavra ou um radical.

### Uma fusão dentro de um caractere

O texto `pão mão cão` tem a letra `ã` três vezes, como os bytes `c3 a3`, sempre seguida de `o`, o byte `6f`. Os pares `c3 a3` e
`a3 6f` aparecem três vezes cada um. O byte `a3` é menor que `c3`, então o primeiro token aprendido é `a3 6f`: a segunda metade de
um `ã` com um `o` inteiro. A segunda fusão junta `c3` a ele, e o token 257 é `ão`. Num corpus grande, `ã` também vem antes de
outras letras, e `c3 a3` sai primeiro.

### Nenhuma cadeia é aprendida duas vezes

Será que `abc` poderia ser feita uma vez como `ab` + `c` e mais tarde como `a` + `bc`? Não. Tome um lugar do corpus em que `abc`
acaba como um token, de modo que nenhuma fusão anterior atravessou as duas pontas dela. Dentro dessas pontas, as fusões fizeram o
que fariam com `abc` sozinha, e o mesmo em cada lugar desses. Todos eles chegam, portanto, a `ab` e `c` juntos, e a fusão que os
une os une em toda parte. É por isso que um arquivo de fusões pode dar nome aos tokens pelo texto deles.

### Custo

Seja $P$ o comprimento total dos pedaços diferentes e $M$ o número de fusões. Contar de novo a cada passo lê todos os pedaços $M$
vezes:

```math
T_{\text{recontar}} = O(P\,M).
```

Cada fusão, porém, muda só os pedaços que têm o par dela. Guarde a contagem de cada par, o conjunto dos pedaços em que ele está, e
um heap ordenado pela contagem. Para o pedaço $w$, de comprimento $|w|$, o trabalho é $O(|w|)$ cada vez que um par dele é juntado, o
que acontece no máximo $|w| - 1$ vezes, já que toda fusão deixa o pedaço mais curto:

$$
T_{\text{atualizar}} = O\Bigl(\sum_{w} |w|^2\Bigr) \text{ mudanças de contagens},
$$

mais o heap. Os pedaços são curtos, então isso fica perto de um múltiplo pequeno de $P$, qualquer que seja $M$. O heap pode ter
entradas velhas: quando uma sai, a contagem dela é comparada com a atual, e ela volta se a contagem caiu. Isso basta porque uma
contagem nunca sobe depois que o par entra no heap; um par que ganha ocorrências tem o token que acabou de ser feito, e é novo. No
trabalho, atualizar aprende 3.839 fusões em menos tempo do que recontar leva para 50.

Zouhar e outros vão além: com listas encadeadas, um corpus de $N$ símbolos leva $O(N \log M)$ em vez de $`O(N\,M)`$.

### No código

`pieces.py` corta o texto, `train.py` tem `train_naive`, o pseudocódigo acima, e `train`, o que atualiza. Os testes dão os mesmos
corpora aos dois, e também os comparam com a biblioteca tokenizers.

## Codificar e decodificar

### Como funciona

O modelo é a lista das fusões, em ordem. Para codificar um texto novo, corte-o no mesmo tipo de pedaços, comece com os bytes de
cada um, e:

```text
repita
    entre os pares de vizinhos, pegue o que foi aprendido primeiro
    se nenhum foi aprendido: pare
    troque-o pelo token dele, da esquerda para a direita
```

Aprendido primeiro, e não o mais longo: um token mais longo pode existir e não sair. A ordem é a do treino, então um pedaço que o
corpus tinha é cortado exatamente como foi cortado lá. O resultado é o mesmo que percorrer a lista inteira de fusões e aplicar cada
uma, porque um token só pode fazer parte de um par depois de ter sido feito: os pares que uma fusão cria vêm sempre depois na lista.

Para decodificar, ponha os bytes dos tokens lado a lado. Os ids de um pedaço sempre soletram os bytes do pedaço, então

$$
\mathrm{decode}(\mathrm{encode}(x)) = x \quad \text{para todo texto } x.
$$

O contrário não vale: `112 97` e `256` decodificam para *pa*, e só o segundo é o que o codificador dá.

### Exemplo resolvido

Com as três fusões acima, `pata papai` tem os pedaços `pata` e `␣papai`:

- `pata`: p a t a tem o par p a, fusão 1, e dá `pa` t a. O par `pa` t nunca foi aprendido, só `␣pa` t. Ids 256, 116, 97.
- `␣papai`: a fusão 1 se aplica duas vezes e dá ␣ `pa` `pa` i; depois a fusão 2 dá `␣pa` `pa` i. Ids 257, 256, 105.

As mesmas letras, *pat*, são três tokens, dois ou um conforme o que está em volta. No começo de um texto, sem o espaço, uma palavra
pode ser cortada de outro jeito que no meio.

### Tokens especiais

Um modelo também precisa de marcas que não são texto, como o fim de um documento. Elas recebem ids depois de todos os outros, e as
fusões nunca tocam nelas. O nome delas, como `<|endoftext|>`, também pode ser escrito dentro de um documento por qualquer pessoa. Se
o codificador transformasse todo nome desses na marca, quem escreve um documento poderia encerrá-lo e começar outro; por isso o
nome é texto puro, a não ser que o programa peça a marca.

## De que tamanho deve ser o vocabulário?

Como as fusões são aprendidas em ordem, um treino dá todos os vocabulários menores: tome o começo da lista. Nas frases de teste do
Bosque, o tokenizador do trabalho dá:

| Ids | Tokens por palavra | Palavras que são um token |
|---|---|---|
| 257 | 6,298 | 1,5% |
| 512 | 3,079 | 35,4% |
| 1.024 | 2,474 | 44,8% |
| 2.048 | 2,088 | 53,7% |
| 4.096 | 1,807 | 64,1% |
| 8.192 | 1,599 | 73,9% |

As primeiras fusões são as que mais rendem, como as frequências das letras e das palavras sugerem, e cada vez que o vocabulário dobra
rende menos que a anterior. Um vocabulário maior encurta as sequências, e precisa de um vetor para cada id no modelo. Os das últimas
fusões são aprendidos com um punhado de exemplos: com 8.192 ids, o último par juntado aparece 5 vezes no corpus.

## Erros comuns

- Codificar com o token mais longo que couber, em vez da fusão aprendida primeiro: o texto ainda volta, mas os tokens não são os do
  treino.
- Medir os tokens por palavra no texto de onde as fusões vieram: isso favorece o tokenizador, porque as palavras raras dele estavam lá.
- Decodificar os ids um a um e juntar os resultados: as metades de um caractere viram dois sinais de substituição. Junte os bytes
  antes.
- Comparar dois tokenizadores sem olhar para os empates e para como cortam o texto: algoritmos iguais dão então listas diferentes.
- Ler um texto num modo que muda as quebras de linha, e culpar o tokenizador pelo que não voltou.
- Tomar os tokens por morfemas. `ização` saiu porque é frequente, e outros cortes não fazem sentido na gramática.

## Confira você mesmo

1. Depois das três fusões de `papa pata pato`, quais são os ids de ` pato` e de `pato`? (Respostas: 258, 111; e 256, 116, 111.)
2. Rode `./run self-study/nlp/bpe-tokenizer run explain 'pão mão cão chão não lã'`. Por que a primeira fusão agora é `c3 a3`?
   (Resposta: o `ã` de `lã` não tem `o` depois dele, então `c3 a3` aparece 6 vezes e `a3 6f`, só 5.)
3. Por que um tokenizador que começa com bytes pode dispensar o `<unk>`?
4. Rode `./run self-study/nlp/bpe-tokenizer run sizes --sizes 257 512 4096 8192 12000` e diga quanto rendem os últimos milhares de
   ids.

## Referências

- SENNRICH, R.; HADDOW, B.; BIRCH, A. Neural Machine Translation of Rare Words with Subword Units. ACL 2016. Seção 3.2: a
  codificação de pares de bytes para palavras, com o número de fusões como única escolha.
- WANG, C.; CHO, K.; GU, J. Neural Machine Translation with Byte-Level Subwords. AAAI 2020. Seção 3: as fusões sobre bytes e os
  tokens que são partes de caracteres.
- ZOUHAR, V. et al. A Formal Perspective on Byte-Pair Encoding. Findings of the ACL 2023. A definição formal, quão longe a escolha
  gulosa pode ficar da melhor, e o algoritmo mais rápido.
- YERGEAU, F. RFC 3629: UTF-8, a transformation format of ISO 10646. 2003. Seção 3: os bytes de cada caractere.

Onde e quando cada item foi conferido está nas [referências de estudo por conta própria](../../docs/references/self-study.md).
