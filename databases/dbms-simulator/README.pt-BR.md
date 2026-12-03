[English](README.md) · **Português**

# Simulador de SGBD

Um pequeno motor de armazenamento em C: tabelas em arquivos de páginas de tamanho fixo, valores longos em páginas próprias e
uma árvore B+ como índice. Ele entende cinco comandos de SQL e diz, depois de cada um, quantas páginas leu e escreveu, para que
a leitura da tabela inteira e a busca pelo índice possam ser comparadas pelo que custam.

| | |
|---|---|
| Área | [Bancos de dados](../README.pt-BR.md) |
| Linguagem e ferramentas | C11, GCC, Make, AddressSanitizer, UBSan e clang-format; Python 3 para um dos testes |
| Roda em | `c-cpp` |

## O que pede

Um programa que guarda tabelas do jeito que um sistema de banco de dados guarda:

- um arquivo feito de páginas do mesmo tamanho, cada uma com um cabeçalho, um diretório de slots e os registros;
- criar uma tabela, inserir linhas, selecioná-las com uma condição e apagá-las;
- um valor maior que uma página, guardado fora da linha;
- um índice em uma coluna, como uma árvore B+ em páginas, com busca, inserção e percurso de um intervalo;
- o número de páginas que cada consulta lê, com o índice e sem ele.

## Como rodar

### Em container

Na raiz do repositório (veja o [guia de execução](../../docs/running.pt-BR.md) para a primeira configuração):

```sh
./run databases/dbms-simulator test     # compila e roda os testes
./run databases/dbms-simulator run      # abre o programa
./run databases/dbms-simulator demo     # toca uma sessão pronta, sem entrada
./run databases/dbms-simulator shell    # abre um shell na mesma imagem
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos. O `run` guarda as tabelas em `build/database`, ou na pasta
que recebe, e aceita `--page-size`, `--cache` e `--no-color`; `run --help` os descreve. No `shell`, `make costs` mede o índice
em tabelas de até 100.000 linhas.

### Nativo

Nesta pasta:

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | `gcc` e `make`; `python3` e `clang-format` para os testes | `make && build/dbms my-database`, `make test`, `sh demo.sh` |
| macOS | as Xcode Command Line Tools (`xcode-select --install`) | o mesmo |
| Windows | WSL, com os requisitos do Linux | o mesmo |

Esses comandos foram conferidos no Linux, dentro do container, e não no macOS nem no WSL.

### Exemplo

```text
$ ./run databases/dbms-simulator run
The tables are in build/database. Type .help for help and .quit to leave.
dbms> CREATE TABLE lost_items (id INTEGER, item TEXT, story TEXT);
Table lost_items created, with pages of 4096 bytes.
dbms> INSERT INTO lost_items VALUES (1, 'tuba', 'it plays by itself at night'),
  ...   (2, 'jar of pequi', REPEAT('the smell arrived in the next town. ', 200));
2 rows inserted.
pages read: 0, found in the cache: 1, written: 5 (0 index, 2 table, 3 values)
dbms> SELECT id, item FROM lost_items WHERE id = 2;
id  item
 2  jar of pequi
1 row found.
pages read: 1 (0 index, 1 table, 0 values), found in the cache: 0
dbms> SELECT * FROM lost_items WHERE id = 2;
id  item          story
 2  jar of pequi  the smell arrived in the next town. the ... (7200 bytes)
1 row found.
pages read: 3 (0 index, 1 table, 2 values), found in the cache: 0
```

### Os comandos

```sql
CREATE TABLE table (column INTEGER, column TEXT);
CREATE INDEX ON table (column);
INSERT INTO table VALUES (1, 'it''s a text'), (2, REPEAT('ha', 5000));
SELECT * FROM table WHERE column >= 3 AND column <> 5;
SELECT column, column FROM table WHERE column BETWEEN 3 AND 8;
SELECT COUNT(*) FROM table;
DELETE FROM table WHERE column = 'a text';
```

Um `INTEGER` tem 64 bits e sinal; um `TEXT` tem até 16 MiB de quaisquer bytes, comparados um a um. As condições são ligadas por
`AND`. O `REPEAT` faz um texto longo a partir de um curto, para experimentar valores longos sem digitá-los.

Os comandos que começam com ponto olham por dentro: `.tables`, `.page lost_items 1`, `.page lost_items.values 1`,
`.page lost_items.index 1`, `.tree lost_items`, `.check`, `.compare SELECT ...;`, `.index off`, `.cache 16`. O `.help` os
explica.

## O que conta como página lida

- Uma página é **lida** quando os seus bytes vêm do arquivo. Ela é **achada no cache** quando é pedida e já está na memória.
  Ela é **escrita** quando os seus bytes vão para o arquivo.
- O cache guarda até 16 páginas dos três arquivos de uma tabela (`--cache`, `.cache`), e abre mão da que foi usada há mais
  tempo. **Ele começa vazio em cada comando**, então os números dependem do comando e da tabela, e não do que rodou antes.
- O cabeçalho de cada arquivo, a página 0, é lido quando o banco abre e fica na memória. Ele não conta como leitura. Escrevê-lo
  conta como escrita.
- As páginas que um comando muda são escritas quando o cache precisa do espaço, e as outras no fim dele, com os cabeçalhos que
  mudaram.
- O sistema operacional tem um cache próprio, e um disco pode ler mais ou menos que uma página por vez. O programa conta o que
  ele pede, e não o tempo.

Com $B$ páginas de linhas, um índice com $h$ níveis e $k$ linhas achadas:

| Caminho | Páginas lidas |
|---|---|
| Tabela inteira | exatamente $B$ |
| Índice, uma linha | $h + 1$; ou $h + 2$, quando a chave é a primeira ou a última da sua folha, e a folha ao lado também é lida |
| Índice, um intervalo | $h$, as outras folhas do intervalo e até $k$ páginas de linhas |
| Qualquer um, quando os valores longos são pedidos | mais as páginas de cada valor das linhas achadas |

O `make costs` conta. As páginas têm 4096 bytes, o cache 16 páginas, e uma linha tem um id e um texto de 70 bytes:

| Linhas | Páginas de linhas | Páginas do índice | Níveis | Lidas pela tabela inteira | Lidas pelo índice, em média |
|---:|---:|---:|---:|---:|---:|
| 100 | 3 | 1 | 1 | 3 | 2,00 |
| 1.000 | 22 | 5 | 2 | 22 | 3,01 |
| 10.000 | 213 | 65 | 2 | 213 | 3,02 |
| 100.000 | 2.128 | 517 | 3 | 2.128 | 4,01 |

Um intervalo é outra história. O índice dá as linhas na ordem dos ids e, se elas estão em outra ordem no arquivo, cada uma pode
estar numa página que não está mais no cache. Esta é uma tabela de 20.000 linhas em 426 páginas. A linha reta é a leitura da
tabela inteira; a que a cruza é o índice, sobre linhas em ordem misturada; a de baixo é o índice, sobre linhas inseridas na
ordem dos ids:

```mermaid
xychart-beta
    title "Páginas lidas por um intervalo, numa tabela de 426 páginas"
    x-axis "linhas achadas" [2, 20, 100, 200, 400, 1000]
    y-axis "páginas lidas" 0 --> 1050
    line [426, 426, 426, 426, 426, 426]
    line [4, 22, 103, 203, 405, 1009]
    line [3, 3, 5, 9, 14, 30]
```

Com 2% das linhas, o índice já custa o mesmo que a tabela inteira. Um sistema de banco de dados guarda estatísticas para
escolher. Este sempre usa o índice quando uma condição fala de um intervalo da coluna dele, e `.compare` e `.index off` mostram
o outro caminho.

O índice também tem um preço quando entram linhas. Com uma linha em cada `INSERT`, numa tabela de 100.000 linhas, o programa lê
e escreve 3 páginas sem o índice e 8 com ele. O `build/index_costs --csv` imprime esses números para outro programa ler:
o [armazenamento chave-valor sobre uma árvore LSM](../lsm-store/README.pt-BR.md) põe os dele ao lado.

## Os arquivos

Um banco é uma pasta, e uma tabela são até três arquivos: `lost_items.table` com as linhas, `lost_items.values` com os valores
longos e `lost_items.index` com a árvore. Os três são vetores de páginas; a página $n$ começa no byte $n \times$ o tamanho da
página, que é uma potência de dois de 128 a 32.768 e é escolhido quando a tabela é criada.

Todo número é um inteiro little-endian. Os únicos com sinal são os valores das colunas `INTEGER`, em complemento de dois,
chamados aqui de `i64`; os outros são `u8`, `u16`, `u32` e `u64`.

### Toda página

| Posição | Tipo | Campo |
|---:|---|---|
| 0 | `u32` | CRC-32 dos bytes de 4 até o fim da página (o do zlib e do PNG) |
| 4 | `u32` | o número da página |
| 8 | `u8` | tipo: 1 cabeçalho do arquivo, 2 linhas, 3 parte de um valor longo, 4 folha, 5 página interna da árvore, 6 livre |
| 9 | `u8` | na árvore, o nível, 0 para uma folha; numa página de linhas, 1 quando ela está na lista de páginas com espaço |
| 10 | `u16` | contagem: slots, chaves ou bytes |
| 12 | `u32` | ligação: o número de outra página, ou 0 para nenhuma |

### Página 0, o cabeçalho do arquivo

| Posição | Tipo | Campo |
|---:|---|---|
| 16 | 8 bytes | `DBMSPAGE` |
| 24 | `u8` | versão do formato: 1 |
| 25 | `u8` | espécie do arquivo: 1 linhas, 2 valores, 3 índice |
| 26 | `u16` | tamanho da página |
| 28 | `u32` | número de páginas, com a página 0 |
| 32 | `u32` | primeira página da lista de páginas livres; no arquivo de linhas, da lista de páginas com espaço; 0 para nenhuma |
| 36 | `u64` | número de linhas, de valores longos ou de chaves |
| 44 | `u32` | arquivo de linhas: a página que recebe a próxima linha, ou 0; índice: a raiz |
| 48 | `u8` | arquivo de linhas: número de colunas, de 1 a 16 |
| 49 | `u8` | arquivo de linhas: a coluna com o índice, a partir de 0, ou 255 para nenhuma |
| 50 | | arquivo de linhas, para cada coluna: um `u8` com o tipo (1 `INTEGER`, 2 `TEXT`), um `u8` com o tamanho do nome, e o nome |

### Uma página de linhas

```mermaid
flowchart LR
    subgraph page ["uma página de linhas, do primeiro byte ao último"]
        direction LR
        H["cabeçalho<br/>bytes 0 a 15"] --- R["u16: onde<br/>começam os registros"] --- S0["slot 0"] --- S1["slot 1"] --- S2["slot 2"] --- F["bytes livres"] --- R2["registro 2"] --- R1["registro 1"] --- R0["registro 0"]
    end
    S0 -.-> R0
    S1 -.-> R1
    S2 -.-> R2
```

| Posição | Tipo | Campo |
|---:|---|---|
| 16 | `u16` | onde começam os registros: a menor posição de um registro |
| $18 + 4i$ | `u16`, `u16` | slot $i$: a posição do seu registro e o tamanho dele, ou dois zeros para um slot vazio |

Os slots crescem para a direita e os registros para a esquerda, a partir do fim da página. Uma linha é conhecida pela página e
pelo slot, e isso não muda enquanto ela existe: o registro pode andar dentro da página, e só o slot precisa saber.

Um registro tem os valores das colunas, em ordem:

| Valor | Bytes |
|---|---|
| `INTEGER` | um `i64` |
| `TEXT` na linha | um `u8` com 0, um `u16` com o tamanho, e o texto |
| `TEXT` fora da linha | um `u8` com 1, um `u32` com o tamanho, e um `u32` com a primeira página no arquivo de valores |

Enquanto uma linha ocupa mais de um quarto da página, o texto mais longo dela sai.

### Uma página de um valor longo

Os bytes do valor começam em 16, tantos quantos a contagem diz. Toda página de um valor está cheia, menos a última, e a ligação
vai para a próxima.

### Uma página da árvore

Uma chave tem 14 bytes: o valor da coluna, um `i64`; a página da linha, um `u32`; e o slot dela, um `u16`. As chaves estão na
ordem do valor, depois da página, depois do slot, para que linhas com o mesmo valor tenham chaves diferentes.

| Página | Do byte 16 em diante |
|---|---|
| Folha | as chaves, uma depois da outra; a ligação vai para a folha da direita |
| Página interna | um `u32` com o primeiro filho e, para cada chave, a chave e um `u32` com o filho depois dela |

Uma folha de 4096 bytes tem até 291 chaves, e uma página interna até 226 chaves e 227 filhos.

### O que é conferido

Uma página que vem de um arquivo precisa ter o checksum certo, o número certo, um tipo que possa estar onde está, e slots e
contagens que fiquem dentro dela. Um arquivo mais curto do que o cabeçalho diz não abre. O que está errado vira uma frase como
`lost_items.table is damaged: page 1: its checksum is wrong`, e as outras tabelas continuam funcionando. O `.check` lê tudo e
confere também o que está entre as páginas: as regras da árvore, os valores longos, as listas de páginas livres, que nenhuma
página se perdeu nem é usada duas vezes, e que o índice tem uma chave para cada linha.

## Conceitos

- **Página com slots.** As linhas têm tamanhos diferentes, e os slots dão a elas um endereço que não depende de onde estão os
  bytes. Inserir e apagar mudam uma página.
- **Valores longos fora da linha.** A linha guarda o endereço do valor. Uma consulta que não precisa do valor não lê as páginas
  dele, e em cada página continuam cabendo algumas linhas.
- **Árvore B+.** Toda chave está numa folha, e as folhas são ligadas da esquerda para a direita. As páginas internas têm cópias
  de algumas chaves, só para dizer por onde ir. Com mais de 100 filhos por página, três níveis bastam para milhões de linhas.
- **Tabela inteira ou índice.** A leitura da tabela custa todas as páginas, sempre. O índice custa a sua altura e as páginas das
  linhas achadas, o que é pouco para poucas linhas e pode ser mais que a tabela inteira para muitas.

```mermaid
flowchart TB
    R["página interna: 60"] --> A & B
    A["folha: 10 20 30 30 40 50"] -->|"próxima folha"| B["folha: 60 70 80 90"]
    A -.->|"30: página 1, slot 3<br/>30: página 3, slot 1"| T["páginas de linhas"]
```

### A árvore B e a árvore B+

A [árvore B](../../algorithms-and-data-structures/data-structures/b-tree/README.pt-BR.md) da área de estruturas de dados fica na
memória e conta nós onde esta árvore conta páginas. Estas são as diferenças:

| | Árvore B, `b_tree.c` | Árvore B+, `src/bplus_tree.c` |
|---|---|---|
| Uma chave está | em um nó, de qualquer nível, com a sua linha | em uma folha, com a sua linha; as páginas internas têm cópias |
| Uma busca | termina onde a chave está, talvez na raiz | sempre desce até uma folha |
| Um intervalo | sobe e desce entre os níveis | desce uma vez, e depois segue as ligações entre as folhas |
| Uma divisão | tira a chave do meio do nó | copia para o pai a primeira chave da folha da direita |
| Um filho é | um ponteiro | o número de uma página |
| O tamanho de um nó | um grau mínimo | o que cabe numa página, que são mais chaves numa folha do que numa página interna |
| Chaves iguais | são recusadas | são diferentes pela página e pelo slot |
| Um nó cheio é dividido | na descida, antes de ser preciso | na volta, quando a chave de baixo não coube |

A explicação completa, com uma árvore que cresce página por página, está em
[páginas e índices](../notes/pages-and-indexes.pt-BR.md).

### Os arquivos de código

| Arquivo | O que tem |
|---|---|
| [dbms.c](dbms.c) | o programa: opções e comandos |
| [src/page.c](src/page.c) | o que há dentro de uma página, só na memória: o cabeçalho, o checksum e os slots |
| [src/paged_file.c](src/paged_file.c) | um arquivo de páginas, o cache e as contagens |
| [src/bplus_tree.c](src/bplus_tree.c) | o índice |
| [src/values.c](src/values.c) | os valores longos |
| [src/record.c](src/record.c) | de uma linha para os seus bytes, e de volta |
| [src/table.c](src/table.c), [src/database.c](src/database.c), [src/table_check.c](src/table_check.c) | o que os comandos fazem, os arquivos de uma tabela, e a conferência |
| [src/sql.c](src/sql.c), [src/output.c](src/output.c) | de um texto para um comando, e o que é impresso |
| [index_costs.c](index_costs.c) | a medição |

## Testes

O `make test` compila os programas de teste com AddressSanitizer e UBSan e os roda. Uma conferência que falha imprime o
arquivo, a linha e a condição que era falsa.

- `pages_test`: uma página comparada com os bytes esperados, e 2000 inserções e remoções aleatórias numa página de cada tamanho,
  comparadas com um modelo.
- `sql_test`: onde um comando termina, o que ele quer dizer, o que é recusado, e 100.000 misturas aleatórias de palavras e
  símbolos.
- `tree_test`: 16.000 inserções e remoções aleatórias em árvores com páginas pequenas, com a conferência de todas as regras
  depois de cada uma. Cada intervalo precisa ter as entradas que a árvore B da área de estruturas de dados tem. Chaves com o mesmo
  valor são comparadas com um vetor ordenado, e o teste quebra as regras de propósito para ver a conferência perceber.
- `table_test`: 1650 comandos aleatórios, com páginas de 128 a 4096 bytes, textos com tamanhos perto dos limites de uma linha e
  de uma página, e caches a partir de 1 página. Depois de cada um, a conferência roda, e um `SELECT` aleatório precisa achar as
  linhas de um modelo com o índice e sem ele. Outros testes comparam as contagens de páginas com as fórmulas acima, esvaziam uma
  tabela e a enchem de novo, e ficam sem espaço em disco.
- `damage_test`: os três arquivos cortados em muitos tamanhos e com cada um dos seus bytes trocado, o que sempre é percebido, e
  5000 vezes com conteúdo errado numa página cujo checksum foi escrito de novo, o que não pode derrubar o programa.
- `format_test.py`: um segundo leitor dos arquivos, em Python, escrito a partir da descrição acima. Ele precisa achar as linhas
  que foram inseridas e as mesmas chaves no índice.
- `tests/sessions/`: sessões gravadas, com o programa comum e com o conferido.

```sh
./run databases/dbms-simulator test
```

`sh tests/run-tests.sh --record` escreve de novo as sessões esperadas a partir do que o programa imprime agora.

## Limitações

- Nada protege uma mudança que para no meio, por falta de luz ou de espaço em disco. Os arquivos podem então discordar: a tabela
  deixa de ser usada até o banco abrir de novo, e o `.check` diz o que está errado. Não há transações nem log;
  o trabalho [transactions](../transactions/README.pt-BR.md) mostra como eles consertariam isso.
- Um programa por vez: nada impede que dois abram a mesma pasta, e eles a estragariam.
- O SQL é pequeno: sem `UPDATE`, `DROP`, `NULL`, `OR`, `ORDER BY`, junções ou expressões, e só com os tipos `INTEGER` e `TEXT`.
  As linhas vêm na ordem das páginas, ou do índice.
- Uma tabela tem um índice, numa coluna `INTEGER`. Ele é construído uma chave por vez, então as suas páginas ficam de metade a
  cerca de dois terços cheias, e não compactas.
- O índice é usado sempre que pode, também quando a tabela inteira leria menos páginas.
- O cache é percorrido uma página depois da outra, então um muito grande deixa o programa mais lento mesmo quando lê menos.
- As páginas que uma remoção esvazia são usadas de novo, mas os arquivos nunca diminuem.
- O checksum percebe acidentes, e não alguém que muda uma página e escreve o checksum de novo.

## Além do enunciado

- **Páginas e árvores desenhadas no terminal**, com um mapa dos bytes: `.page lost_items 1` e `.tree lost_items`.
- **Os dois caminhos lado a lado**, com `.compare SELECT * FROM lost_items WHERE id = 2;`, que também confere se as linhas são as
  mesmas.
- **Os custos medidos**, com barras no terminal, ou em CSV: `make costs` e `build/index_costs --csv`.
- **Checksums e a conferência da tabela inteira**, com `.check`. O último passo da demonstração troca um byte de um arquivo.
- **Remoção na árvore**, com páginas que emprestam chaves ou se juntam, e páginas que são usadas de novo.

## Referências

- ELMASRI, R.; NAVATHE, S. B. Sistemas de banco de dados. 4. ed. Pearson Addison Wesley, 2005.
- GARCIA-MOLINA, H.; ULLMAN, J. D.; WIDOM, J. Database systems: the complete book. 2nd ed. Pearson Prentice Hall, 2009.
- RAMAKRISHNAN, R.; GEHRKE, J. Sistemas de gerenciamento de banco de dados. 3. ed. McGraw-Hill, 2008.
- COMER, D. The ubiquitous B-tree. ACM Computing Surveys, 11(2), 1979.
- BAYER, R.; MCCREIGHT, E. M. Organization and maintenance of large ordered indexes. Acta Informatica, 1(3), 1972.

Onde e quando cada entrada foi conferida está nas [referências de bancos de dados](../../docs/references/databases.md).
