[English](huffman-coding.md) · **Português**

# Codificação de Huffman

A codificação de Huffman escreve os símbolos frequentes de um arquivo com poucos bits e os raros com muitos, e
nenhum outro código que dê a cada símbolo a sua própria sequência de bits deixa o arquivo menor. Este texto
constrói o código à mão, mostra por que ele não pode ser superado e até onde o próprio texto deixa chegar, e
explica a forma canônica que os arquivos comprimidos guardam.

**Antes de ler:** árvores binárias, o heap como fila de prioridade, e $\log_2$.
**Neste repositório:** [codificação de Huffman e cifra de
substituição](../huffman-and-substitution/README.pt-BR.md).

## Códigos sem separadores

O ASCII dá 8 bits a cada letra, então o decodificador corta o arquivo a cada 8 bits. Quando os códigos têm
comprimentos diferentes, ele precisa de outro jeito de saber onde cada um termina. Com $a = 0$, $b = 1$ e
$c = 01$, os bits 01 são $ab$ ou $c$, e não há como dizer qual.

Um código **livre de prefixos** resolve isso: nenhum código é o começo de outro. O decodificador lê bit a bit,
e na primeira vez em que o que leu é um código, é aquele símbolo e nenhum outro. Um código assim é uma árvore
binária: cada aresta é um bit, cada símbolo é uma folha, e uma folha não tem nada abaixo dela.

Os comprimentos $\ell_1, \dots, \ell_n$ de um código livre de prefixos não são quaisquer. Uma folha na
profundidade $\ell$ ocupa a parte $2^{-\ell}$ da árvore, e as partes não se sobrepõem, então

$$
\sum_{i=1}^{n} 2^{-\ell_i} \le 1 .
$$

Essa é a **desigualdade de Kraft**, e ela também vale no outro sentido: quaisquer comprimentos que a
satisfazem são os de algum código livre de prefixos. Quando a soma é exatamente 1, a árvore não tem lugar
vazio e o código é **completo**.

## O algoritmo de Huffman

### Como funciona

Com o número de vezes $w_s$ que cada símbolo $s$ aparece, construa a árvore das folhas para a raiz:

```text
HUFFMAN(w)
    Q = uma fila de prioridade com uma folha de peso w[s] para cada símbolo s
    enquanto Q tem mais de um nó
        x = tire o nó mais leve de Q
        y = tire o nó mais leve de Q
        ponha em Q um nó de peso x.peso + y.peso, com filhos x (bit 0) e y (bit 1)
    devolva o nó que sobrou em Q
```

O código de um símbolo é o caminho da raiz até a sua folha. A escolha é gulosa: os dois nós mais leves vão ser
as folhas mais fundas, onde um código longo custa menos.

### Exemplo resolvido

A palavra CAPIVARA tem 8 letras: A três vezes, e C, I, P, R e V uma vez cada. Os empates são resolvidos como
no programa: primeiro as folhas, na ordem do alfabeto, e depois os nós mais antigos.

| Passo | Os dois mais leves | Nó novo | Fila depois do passo |
|---|---|---|---|
| 1 | C (1), I (1) | CI (2) | P 1, R 1, V 1, CI 2, A 3 |
| 2 | P (1), R (1) | PR (2) | V 1, CI 2, PR 2, A 3 |
| 3 | V (1), CI (2) | VCI (3) | PR 2, A 3, VCI 3 |
| 4 | PR (2), A (3) | PRA (5) | VCI 3, PRA 5 |
| 5 | VCI (3), PRA (5) | raiz (8) | raiz 8 |

```mermaid
flowchart TD
    root((8)) -->|0| vci((3))
    root -->|1| pra((5))
    vci -->|0| V["V 1"]
    vci -->|1| ci((2))
    ci -->|0| C["C 1"]
    ci -->|1| I["I 1"]
    pra -->|0| pr((2))
    pra -->|1| A["A 3"]
    pr -->|0| P["P 1"]
    pr -->|1| R["R 1"]
```

| Símbolo | Contagem | Código | Bits gastos |
|---|---:|---|---:|
| A | 3 | 11 | 6 |
| V | 1 | 00 | 2 |
| C | 1 | 010 | 3 |
| I | 1 | 011 | 3 |
| P | 1 | 100 | 3 |
| R | 1 | 101 | 3 |
| total | 8 | | 20 |

Em ASCII a palavra ocupa 64 bits, e com 3 bits para cada uma das 6 letras ela ocupa 24. O total também é a
soma dos pesos dos nós novos, $2 + 2 + 3 + 5 + 8 = 20$: uma folha na profundidade $\ell$ está dentro de $\ell$
deles.

Outras formas de resolver os empates dão outras árvores, e todas ocupam 20 bits.

### Por que nada é menor

Bastam dois fatos sobre uma árvore ótima:

1. **Os dois símbolos mais leves podem ser irmãos no nível mais fundo.** A folha mais funda tem uma irmã,
   porque um nó com um filho só poderia ser retirado para encurtar os códigos abaixo dele. Se essas duas
   folhas não são os dois símbolos mais leves, troque-as. A troca desce um símbolo leve e sobe um pesado,
   então o total não cresce.
2. **Juntá-los deixa um problema menor do mesmo tipo.** Sejam $x$ e $y$ os dois símbolos mais leves, e
   troque-os por um símbolo $z$ de peso $w_x + w_y$. Qualquer árvore do problema novo vira uma árvore do
   antigo quando $z$ ganha $x$ e $y$ como filhos, e o total dela cresce exatamente $w_x + w_y$, seja qual for
   a árvore. Então a melhor árvore do problema novo dá a melhor árvore do antigo.

Por indução no número de símbolos, o algoritmo dá uma árvore ótima. Os testes do trabalho conferem o mesmo na
força bruta: com até 7 símbolos, eles experimentam todos os conjuntos de comprimentos que satisfazem a
desigualdade de Kraft, e nenhum é mais barato.

### Custo

Com $n$ símbolos diferentes há $n - 1$ passos, cada um com três operações em um heap de no máximo $n$ nós:
$O(n \log n)$. Contar e codificar são lineares no tamanho do arquivo. Para bytes $n \le 256$, então a árvore
custa quase nada perto do resto.

### No código

`build_tree`, em [`huffman.py`](../huffman-and-substitution/coding/huffman.py), é o pseudocódigo, com a ordem
de criação como segunda chave do heap, para que as mesmas contagens deem sempre a mesma árvore:

```python
while len(heap) > 1:
    weight0, _, zero = heapq.heappop(heap)
    weight1, _, one = heapq.heappop(heap)
    weight = weight0 + weight1
    heapq.heappush(heap, (weight, order, Branch(weight, zero, one)))
    order += 1
```

Duas entradas precisam de uma regra própria. Um arquivo vazio não tem árvore. Um arquivo com um símbolo só tem
uma árvore que é uma folha, cujo caminho é vazio; o programa dá a ela o código 0, então cada símbolo ocupa um
bit.

## O limite: a entropia

Se o símbolo $s$ é uma parte $p_s$ do arquivo, a **entropia** dessas partes é

$$
H = \sum_s p_s \log_2 \frac{1}{p_s} \quad \text{bits por símbolo.}
$$

Shannon mostrou que o comprimento médio $L = \sum_s p_s \ell_s$ de um código livre de prefixos nunca fica
abaixo de $H$. Um código de Huffman, com dois símbolos ou mais, satisfaz

$$
H \le L < H + 1 .
$$

Os dois são iguais quando cada parte é uma potência de $\tfrac12$: o comprimento ideal $\log_2 (1/p_s)$ é
então um número inteiro. Em `aaaabbcd` as partes são $\tfrac12, \tfrac14, \tfrac18, \tfrac18$, os códigos têm
1, 2, 3 e 3 bits, e $L = H = 1{,}75$. Em CAPIVARA,
$H = \tfrac38 \log_2 \tfrac83 + 5 \cdot \tfrac18 \log_2 8 \approx 2{,}406$, e $L = 20/8 = 2{,}5$.

O limite vale para códigos que olham um símbolo de cada vez. O `gzip` fica abaixo dele porque antes troca as
sequências repetidas por referências às anteriores, e só depois aplica códigos de Huffman. No relatório de
exemplo do trabalho, o código de Huffman ocupa 4,524 bits por byte, a entropia é 4,487, e o `gzip` ocupa
4,235, contando o cabeçalho.

## Códigos canônicos

O decodificador precisa da tabela de códigos, e a tabela tem de viajar no arquivo. Guardar a árvore ou as
contagens funciona, mas há algo menor. Só os **comprimentos** decidem o tamanho do arquivo, então os códigos
em si podem ser trocados por quaisquer outros com os mesmos comprimentos. O código canônico é a escolha que
não precisa de mais nada para ser escrita de novo.

### Como funciona

1. Ordene os símbolos por comprimento e, entre comprimentos iguais, por valor.
2. O primeiro código é só de zeros.
3. Cada código seguinte é o anterior mais 1, com zeros acrescentados à direita quando o comprimento cresce.

### Exemplo resolvido

Em CAPIVARA os comprimentos são A 2, V 2, C 3, I 3, P 3 e R 3:

| Símbolo | Comprimento | Conta | Código canônico |
|---|---:|---|---|
| A | 2 | início | 00 |
| V | 2 | $00 + 1$ | 01 |
| C | 3 | $01 + 1 = 10$, um zero à direita | 100 |
| I | 3 | $100 + 1$ | 101 |
| P | 3 | $101 + 1$ | 110 |
| R | 3 | $110 + 1$ | 111 |

A palavra vira `100 00 110 101 01 00 111 00`, 20 bits que enchem 3 bytes com quatro zeros no fim.

### O que o arquivo guarda

O arquivo `.huf` do trabalho escreve quantos códigos têm cada comprimento, 0 de 1 bit, 2 de 2 bits e 4 de 3
bits, e depois os símbolos em ordem canônica, `AVCIPR`. O decodificador também não precisa de árvore. Os
códigos de um mesmo comprimento são números consecutivos, então ele lê bits para dentro de um número e
pergunta, a cada comprimento, se o número está abaixo do primeiro código daquele comprimento mais quantos são.
Se está, a distância até o primeiro código é a posição do símbolo na lista.

Para os bits 110: no comprimento 1 não há código; no comprimento 2 os códigos são 0 e 1, e $11_2 = 3$ passa
deles; no comprimento 3 eles vão de 4 a 7, e $110_2 = 6$ é o da posição 2, depois dos dois símbolos de
comprimento 2: P.

O formato DEFLATE, que o `gzip` e o PNG usam, também guarda os seus códigos de Huffman pelos comprimentos, com
as mesmas duas regras de ordem.

## Erros comuns

- **Esquecer o cabeçalho na comparação.** Uma tabela de códigos custa bytes. CAPIVARA precisa de 3 bytes de
  conteúdo e 19 de cabeçalho, então o arquivo cresce. Compare arquivos inteiros.
- **Não guardar quantos símbolos há.** O conteúdo termina no meio de um byte, e os zeros que o completam
  parecem códigos. O arquivo tem de dizer o tamanho do original.
- **Perder o símbolo único.** Uma árvore com uma folha dá o código vazio, e 4.096 letras Z viram nada.
- **Esperar ganho de dados aleatórios ou já comprimidos.** Quando todos os bytes têm quase a mesma frequência,
  todo código tem cerca de 8 bits, e o cabeçalho deixa o arquivo maior.
- **Resolver empates de um jeito que muda entre execuções.** Se o decodificador refaz a árvore a partir das
  contagens, ele tem de resolver os empates como o codificador. Um código canônico elimina o problema.
- **Tomar isso por cifração.** A tabela está no arquivo: qualquer pessoa pode decodificar.

## Teste-se

1. Construa à mão a árvore de `BANANA`, com os empates resolvidos como acima. Quantos bits a palavra ocupa?
   (Resposta: 9. Confira com `./run security/huffman-and-substitution run tree --text BANANA`.)
2. Por que um símbolo com mais da metade do peso é sempre filho da raiz?
3. Os comprimentos de um código são 1, 2, 3 e 3. Escreva o código canônico dele. Ele é completo?
4. Com as contagens 1, 1, 2, 3, 5 e 8, que comprimento tem o código mais longo? Por que os números de
   Fibonacci são o pior caso?
5. Pegue a tabela canônica de CAPIVARA e decodifique `100 00 110 00` sem os espaços.

## Referências

- HUFFMAN, D. A. A Method for the Construction of Minimum-Redundancy Codes. Proceedings of the IRE, 40(9),
  1098–1101, 1952. O algoritmo e como se chega a ele, em quatro páginas.
- SHANNON, C. E. A Mathematical Theory of Communication. Bell System Technical Journal, 27(3), 379–423, 1948.
  A entropia, e por que ela é o limite.
- SCHWARTZ, E. S.; KALLICK, B. Generating a canonical prefix encoding. Communications of the ACM, 7(3),
  166–169,
  1964. A forma canônica.
- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. Rio de
  Janeiro: Elsevier, 2012. Os códigos de Huffman como exemplo de algoritmo guloso.
- COVER, T. M.; THOMAS, J. A. Elements of Information Theory. 2. ed. Wiley, 2006. A desigualdade de Kraft, o
  limite da entropia e os códigos de Huffman por inteiro.
- DEUTSCH, P. DEFLATE Compressed Data Format Specification version 1.3. RFC 1951, 1996. A seção 3.2.2 refaz os
  códigos a partir dos comprimentos.

Onde e quando cada item foi conferido está nas [referências de segurança](../../docs/references/security.md).
