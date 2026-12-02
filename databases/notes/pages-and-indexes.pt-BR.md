[English](pages-and-indexes.md) · **Português**

# Páginas e índices

Uma tabela pode ser muito maior que a memória, e um disco é lido um bloco por vez, então um sistema de banco de dados guarda as
tabelas em páginas de tamanho fixo e conta quantas delas cada consulta lê. Este texto mostra o que há dentro de uma página, para
onde vai um valor que não cabe, como um índice acha uma linha com poucas leituras, e quando ler a tabela inteira é melhor.

**Antes de ler:** o que são uma tabela, uma linha e uma coluna, e o que uma
[árvore B](../../algorithms-and-data-structures/notes/balanced-trees.pt-BR.md) faz na memória.
**Neste repositório:** o [simulador de SGBD](../dbms-simulator/README.pt-BR.md), e a
[árvore B](../../algorithms-and-data-structures/data-structures/b-tree/README.pt-BR.md) da área de estruturas de dados.

## A página como unidade de custo

Uma **página** é um bloco de bytes de tamanho fixo, muitas vezes 4096 ou 8192. O sistema lê uma página inteira para obter uma
linha dela, e escreve uma página inteira para mudar um byte. Achar uma linha dentro de uma página que está na memória leva muito
menos tempo do que trazer a página de um disco, então o **custo de uma consulta** é tomado como o número de páginas que andam
entre o disco e a memória.

As páginas usadas há pouco tempo ficam na memória, num **cache** que os sistemas de banco de dados chamam de buffer pool. Quando
ele está cheio, abre mão de uma página, por exemplo a que foi usada há mais tempo (LRU, "least recently used"). A mesma consulta
lê menos páginas quando o cache está quente, então uma contagem precisa dizer o que havia no cache antes dela. No simulador, a
resposta é "nada": todo comando começa com o cache vazio.

### Exemplo resolvido

Uma tabela tem 20.000 linhas de cerca de 85 bytes, em páginas de 4096. Cabem 47 linhas em cada página, com os seus slots, então
a tabela tem

$$
B = \left\lceil \frac{20000}{47} \right\rceil = 426 \text{ páginas.}
$$

Uma **leitura da tabela inteira** lê as 426 páginas, para achar uma linha ou todas.

### No código

O `src/paged_file.c` tem o cache e três contadores para cada arquivo: `requests`, `reads` e `writes`. A função `file_read()`
conta um pedido toda vez, e uma leitura só quando a página não está no cache.

## A página com slots

As linhas de uma tabela têm tamanhos diferentes, por causa dos textos. Se o endereço de uma linha fosse a sua posição no arquivo,
toda linha que cresce ou some mudaria o endereço de outras, e todo índice que aponta para elas ficaria errado.

Uma **página com slots** tem um passo a mais no meio. Depois do cabeçalho vem um diretório de **slots**, cada um com a posição e o
tamanho de um registro. Os registros ficam na outra ponta da página, e os bytes livres no meio. O endereço de uma linha, o seu
**identificador**, é o par (página, slot).

### Como funciona

```text
inserir(página, registro):
    slot ← o primeiro slot vazio, ou um novo no fim do diretório
    se não há bytes livres suficientes na página toda: recusar
    se há, mas não juntos: levar todos os registros para o fim da página, e corrigir os slots
    copiar o registro para o fim dos bytes livres
    slot ← (posição, tamanho)

apagar(página, slot):
    slot ← (0, 0), que quer dizer vazio
```

Mover os registros dentro da página não muda o endereço de nenhuma linha: só os slots conhecem as posições.

### Exemplo resolvido

Uma página de 256 bytes com três linhas, como `.page pets 1` a desenha. `H` é o cabeçalho, `S` os slots e cada letra um registro:

```text
[HHHHSSSS......................................ccccccbbbbbbaaaaaa]  4 bytes each
slot  offset  bytes  row
   0     230     26  1, Capivara, calm
   1     206     24  2, Duck, <600 bytes from page 1 of pets.values>
   2     185     21  3, Yeti, shy
```

O slot 1 é apagado. O Yeti continua no slot 2, e os 24 bytes do meio estão livres:

```text
[HHHHSSSS......................................cccccc.....aaaaaaa]  4 bytes each
   1       -      -  empty
```

Uma linha nova, de 58 bytes, ocupa o slot 1, e o seu registro vai para o fim dos bytes livres do meio da página:

```text
[HHHHSSSS.......................bbbbbbbbbbbbbbbcccccc.....aaaaaaa]  4 bytes each
   1     127     58  4, Boto, hahahahahahahahahahahaha... (40 bytes)
```

Os 24 bytes entre os registros são usados quando um registro precisa deles: aí todos andam juntos.

### Custo

Inserir e apagar mudam uma página. O diretório ocupa 4 bytes por linha neste formato.

### No código

As funções `rows_insert()`, `rows_get()` e `rows_delete()`, em `src/page.c`, trabalham numa página na memória. O `src/table.c`
escolhe a página: a que recebeu a última linha, depois uma da lista de páginas que ficaram meio vazias, e depois uma nova no fim
do arquivo.

## Valores que não cabem

Uma página precisa guardar registros inteiros, e um texto pode ser maior que uma página. Mesmo um texto que cabe é um problema
quando é longo: uma linha em cada página transforma a leitura da tabela em uma leitura por linha.

Por isso um valor longo vai **para fora da linha**, para um arquivo próprio, como uma cadeia de páginas. A linha guarda o tamanho
dele e o número da primeira página. O PostgreSQL faz o mesmo com uma tabela de pedaços que ele chama de TOAST.

### Exemplo resolvido

Com páginas de 256 bytes, a linha do Duck tem uma biografia de 600 bytes. A linha pode ocupar um quarto da página, 64 bytes, e não
cabe, então a biografia vai para o arquivo de valores. Cada página de lá tem 16 bytes de cabeçalho e 240 do valor:

```mermaid
flowchart LR
    R["linha 2: id 2, Duck,<br/>600 bytes da página 1"] --> A["página 1<br/>240 bytes"] --> B["página 2<br/>240 bytes"] --> C["página 3<br/>120 bytes"]
```

`SELECT id, name` lê 1 página, a da linha. `SELECT id, biography` lê 4.

### Custo

Um valor de $L$ bytes ocupa $\lceil L / (P - 16) \rceil$ páginas de $P$ bytes. Elas são lidas só quando o valor é preciso: quando a
coluna é selecionada, ou quando uma condição tem de comparar os bytes. Dois textos de tamanhos diferentes não são iguais, e o
tamanho está na linha.

### No código

A função `plan_record()`, em `src/record.c`, escolhe quais textos saem, e o `src/values.c` tem as cadeias.

## A árvore B+

Um índice é uma segunda estrutura que acha as linhas pelo valor de uma coluna. Um arquivo ordenado permitiria uma busca binária,
mas ela lê $\log_2 B$ páginas, e inserir no meio move metade do arquivo. Uma **árvore B+** tem a ordem de um arquivo ordenado em
páginas que podem se dividir e se juntar.

- As **folhas** têm todas as chaves em ordem, cada uma com o endereço da sua linha, e cada folha tem uma ligação para a próxima.
- As **páginas internas** têm **separadores**: cópias de chaves que só dizem por onde ir. O filho depois de um separador tem as
  chaves que são iguais a ele ou vêm depois dele.
- Toda página, menos a raiz, está pelo menos meio cheia, e todas as folhas estão no mesmo nível.

É isso que a diferencia de uma árvore B, que tem cada chave uma vez, com a sua linha, num nó de qualquer nível. As páginas internas
de uma árvore B+ não têm endereços de linhas, então podem ter mais separadores, o que deixa a árvore mais baixa; e um intervalo,
depois de uma descida, só segue ligações. Um separador também pode continuar depois que a chave dele é apagada: ele ainda é uma
fronteira certa.

### Como funciona

```text
buscar(primeira, última):
    página ← raiz
    enquanto a página não é uma folha:
        página ← o filho depois do último separador que não é maior que a primeira, ou o primeiro filho
    percorrer a folha, e as ligações, até uma chave maior que a última

inserir(chave):
    descer até a folha, e pôr a chave no lugar dela
    enquanto a página tem uma chave a mais:
        cortá-la em duas, e dar ao pai a fronteira entre as metades:
            uma cópia da primeira chave da direita, se é uma folha; a própria chave do meio, se não é
    se a raiz foi cortada, uma raiz nova tem as duas metades como filhos

apagar(chave):
    descer até a folha, e tirar a chave
    enquanto a página tem menos chaves que a metade e não é a raiz:
        pegar uma de um irmão que tem mais que a metade, e corrigir o separador,
        ou juntar os dois, e tirar o separador do pai
    se a raiz tem só um filho, esse filho é a raiz
```

### Exemplo resolvido

Com páginas de 128 bytes, uma folha tem no máximo 8 chaves e uma página interna no máximo 6. As chaves são os números de ônibus.
As cinco primeiras, 50, 10, 90, 30 e 70, são uma folha, que é a raiz. Depois vêm 20, 40 e 60, e a folha está cheia:

```text
10 20 30 40 50 60 70 90
```

O 80 não cabe. Com ele são 9 chaves: as 5 primeiras ficam, as outras 4 vão para uma folha nova, e uma cópia do 60, a primeira chave
da direita, vai para uma raiz nova. Outro ônibus 30 acha o seu lugar na esquerda:

```mermaid
flowchart TB
    R["60"] --> A["10 20 30 30 40 50"] & B["60 70 80 90"]
    A -->|"próxima"| B
```

Com mais 32 ônibus, a árvore tem três níveis:

```mermaid
flowchart TB
    R["34"] --> M1["15 | 21 | 30"] & M2["40 | 45 | 60"]
    M1 --> L1["10 11 12 13 14"] & L2["15 16 17 18 20"] & L3["21 22 23 24 25 26 27 28"] & L4["30 30 31 32 33"]
    M2 --> L5["34 35 36 37 38"] & L6["40 41 42 43 44"] & L7["45 46 47 48 50"] & L8["60 70 80 90"]
    L1 --> L2 --> L3 --> L4 --> L5 --> L6 --> L7 --> L8
```

As duas linhas com 30 têm chaves diferentes, porque uma chave é o valor junto com a página e o slot da linha. Uma busca por
"qualquer 30" começa logo antes da primeira delas. Da raiz, ela vai para a esquerda do 34; depois, para a esquerda do separador
30, que é o primeiro ônibus 30 com o seu endereço; e a folha que ela acha, a de 21 a 28, só tem para ela a ligação com a próxima,
onde estão os dois. São 4 páginas do índice. Uma busca pelo 32 lê 3.

### Custo

Seja uma folha com de $m$ a $M$ chaves e uma página interna com de $c$ a $C$ filhos. Uma árvore com $h$ níveis tem pelo menos
$2 c^{h-2} m$ chaves, quando $h \geq 2$, e no máximo $C^{h-1} M$. Com páginas de 4096 bytes e chaves de 14 bytes, $m = 145$,
$M = 291$, $c = 114$ e $C = 227$, então uma árvore com três níveis tem

```math
\text{de } 2 \times 114 \times 145 = 33\,060 \text{ a } 227^2 \times 291 = 14\,994\,939 \text{ chaves.}
```

| Operação | Páginas lidas |
|---|---|
| Busca de uma chave | $h$, e mais uma folha quando a chave está na beira de uma folha |
| Intervalo com $k$ chaves | $h$ e cerca de $k / m$ folhas, no máximo |
| Inserção, remoção | $h$, e um irmão para cada nível que precisa dele |
| Divisão | escreve 2 páginas e o pai |

### No código

As funções `insert_below()` e `delete_below()`, em `src/bplus_tree.c`, chamam a si mesmas para o filho, e olham o que aconteceu com
ele na volta. A `tree_check()` tem as regras acima, um `if` para cada uma. O teste compara a árvore com o `b_tree.c` depois de
milhares de operações aleatórias.

## Tabela inteira ou índice

Depois que o índice dá os endereços, as linhas precisam ser lidas. Achar uma linha custa $h + 1$ páginas. Achar $k$ linhas custa
$h$, algumas folhas e as páginas das linhas, e aqui a ordem do arquivo importa:

- se as linhas estão na ordem do índice, como quando foram inseridas nessa ordem, as $k$ linhas estão em cerca de $k B / n$
  páginas, uma depois da outra. Um índice cuja tabela está na ordem dele é **agrupado** (clustered);
- se não, cada linha pode estar numa página diferente, e quando o cache é menor que a tabela uma página pode ser lida mais de uma
  vez. São até $k$ leituras.

Ler a tabela inteira sempre custa $B$. Então um índice que não é agrupado só compensa quando $k$ é menor que cerca de $B$, o
número de **páginas**, e não de linhas.

### Exemplo resolvido

A tabela de 20.000 linhas em 426 páginas outra vez, com um cache de 16 páginas, medida por `make costs`:

| Linhas achadas | Parte da tabela | Tabela inteira | Índice, linhas em ordem misturada | Índice, linhas em ordem |
|---:|---:|---:|---:|---:|
| 2 | 0,01% | 426 | 4 | 3 |
| 200 | 1% | 426 | 203 | 9 |
| 400 | 2% | 426 | 405 | 14 |
| 1.000 | 5% | 426 | 1.009 | 30 |
| 20.000 | 100% | 426 | 20.129 | 563 |

Com 2% das linhas, a tabela misturada já custa o mesmo pelos dois caminhos. Com 100%, até a tabela em ordem é melhor sem o índice,
que custa também as suas folhas. Um sistema de banco de dados guarda estatísticas sobre os valores de cada coluna para adivinhar o
$k$ antes de escolher; o simulador não, e mostra os dois com `.compare`.

## Arquivos estragados

Uma página que vem de um disco pode estar errada: uma escrita que parou, um setor ruim, outro programa. Cada página tem um
**checksum** dos seus outros bytes, aqui um CRC-32, escrito com ela e calculado de novo quando ela é lida. Um CRC-32 percebe toda
mudança de até 32 bits seguidos, e deixa passar uma mudança aleatória uma vez em cerca de $2^{32}$. A página também tem o seu
próprio número, porque uma página certa no lugar errado tem um checksum certo.

Um checksum diz que os bytes são os que foram escritos, e não que eles fazem sentido. Um programa que usa os números de uma página
como posições ainda precisa conferir se elas estão dentro dela.

## Erros comuns

- **Comparar contagens com o cache quente.** A segunda execução de uma consulta lê menos páginas por causa da primeira. Esvazie o
  cache, ou diga o que havia nele.
- **Esperar que um índice deixe toda consulta mais rápida.** Olhe quantas linhas a consulta acha, e quantas páginas a tabela tem.
- **Tirar a chave do meio de uma folha que se divide**, como numa árvore B. A chave some das folhas, e um intervalo não a acha. Numa
  folha a fronteira é copiada; numa página interna ela se muda.
- **Guardar a posição de um registro como o endereço da linha.** Ela muda quando a página é compactada.
- **Escrever uma estrutura de C no arquivo como ela é.** O compilador pode pôr bytes de sobra entre os campos, e a ordem dos bytes
  de um número depende da máquina. Escreva cada campo no seu lugar.

## Confira

1. Uma página tem 100 bytes livres em quatro pedaços de 25, e um slot vazio. Ela pode receber um registro de 90 bytes? O endereço
   de alguma linha muda?
2. Na árvore com três níveis, quais páginas uma busca pelos ônibus de 36 a 41 lê? Experimente o `.compare` com ela, depois dos
   comandos de `tests/sessions/index.sql`.
3. Por que a árvore do exemplo resolvido continua com o separador 60 se o ônibus 60 é apagado?
4. Uma tabela tem 1.000.000 de linhas em 10.000 páginas, e um índice com 3 níveis que não é agrupado. Uma consulta acha 0,5%
   das linhas. Qual caminho custa menos?
5. Insira os números de 1 a 1000 em ordem numa tabela com índice, e olhe o `.tree`. Por que quase todas as folhas estão meio
   cheias?

## Referências

Os ISBNs e os DOIs, e onde cada entrada foi conferida, estão nas
[referências de bancos de dados](../../docs/references/databases.md).

- ELMASRI, R.; NAVATHE, S. B. Sistemas de banco de dados. 4. ed. Pearson Addison Wesley, 2005. Para como os registros são guardados
  em arquivos, e para árvores B e B+ como índices.
- GARCIA-MOLINA, H.; ULLMAN, J. D.; WIDOM, J. Database systems: the complete book. 2nd ed. Pearson Prentice Hall, 2009. Para o custo
  de uma consulta em páginas lidas.
- RAMAKRISHNAN, R.; GEHRKE, J. Sistemas de gerenciamento de banco de dados. 3. ed. McGraw-Hill, 2008. Para páginas de registros com
  slots, o buffer pool, e a comparação de maneiras de organizar um arquivo.
- COMER, D. The ubiquitous B-tree. ACM Computing Surveys, 11(2), 1979. Para as variantes da árvore B, entre elas a árvore B+.
- BAYER, R.; MCCREIGHT, E. M. Organization and maintenance of large ordered indexes. Acta Informatica, 1(3), 1972. Para as primeiras
  árvores B.
- THE POSTGRESQL GLOBAL DEVELOPMENT GROUP. PostgreSQL 17 Documentation. A página sobre o TOAST, para os valores que o PostgreSQL
  guarda fora da linha.
