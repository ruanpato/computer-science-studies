[English](saving-objects-to-files.md) · **Português**

# Salvar objetos em arquivos

Os objetos de um programa vivem na memória e somem quando ele termina. Para encontrá-los de novo, o
programa precisa transformá-los em bytes de um arquivo e, outro dia, transformar esses bytes de volta em
objetos iguais. Este texto acompanha a loja desta área nessa viagem: onde fica o código que faz isso, como
é o arquivo, o que pode dar errado na leitura, e como substituí-lo sem nunca perder o antigo.

**Antes de ler:** classes e interfaces, como em
[Classes, herança e polimorfismo](classes-inheritance-and-polymorphism.pt-BR.md), e exceções e
try-with-resources, como em [Exceções e validação de entrada](exceptions-and-input-validation.pt-BR.md).
**Neste repositório:** o [sistema de loja](../store-system/README.pt-BR.md).

## Três camadas

Uma classe que vende um produto, pergunta o nome dele no console e o escreve num arquivo tem três motivos
para mudar. A loja os mantém separados em três camadas, e cada camada só pode usar as de baixo:

```mermaid
flowchart TD
    M["menus: ProductsMenu, SalesMenu, FilesMenu...<br>perguntam, imprimem, capturam as exceções"]
    F["arquivos: StoreFile, SalesCsv, TextFile...<br>de objetos para linhas e de linhas para objetos"]
    D["domínio: Product, Catalog, Sale, Store...<br>o que a loja é e as suas regras"]
    M --> F
    M --> D
    F --> D
```

`Product` não sabe que existe um arquivo, e `StoreFile` não sabe que existe um menu. Assim, as regras de uma
venda são testadas sem digitar nada, e o mesmo `Store` poderia ser mostrado por uma janela em vez de um
menu. A regra é fácil de quebrar sem perceber, com um `System.out.println` na classe errada, então a loja a
confere: `check-layers.sh` compila o domínio sozinho, depois os arquivos só com o domínio, depois os menus.
Uma classe do domínio que citasse um menu não compilaria.

### Exemplo resolvido: uma venda

1. `ProductsMenu` pergunta um nome e uma quantidade e chama `store.sell("Corote", 10)`.
2. `Store.sell` acha o produto, que confere o estoque e tira 10 unidades, e guarda uma `Sale` com a data, a
   regra e o total. Ele não imprime nada.
3. O menu imprime o total da `Sale` que recebeu de volta, ou a mensagem da exceção.
4. Mais tarde, `FilesMenu` passa o `Store` inteiro a `StoreFile.save`, que o lê pelos métodos públicos dele.

## Um formato de texto

A loja escreve uma linha por objeto, e a primeira palavra diz que tipo de registro é:

```text
store-system 1
company;Bodega do Joãozin;none;none
product;Snack;Pé de Moleque Adulto;91;1.25;peanuts\; or so they say
sale;2026-06-23T19:40:10;Snack;Pé de Moleque Adulto;9;3 for the price of 2;7.5
end;3
```

Vale copiar três decisões destas linhas:

- **Um nome e uma versão primeiro.** Um programa que encontra `store-system 2` sabe que não consegue ler o
  resto, e diz isso, em vez de ler errado.
- **O fim é marcado e contado.** Um arquivo de texto cortado no meio ainda é um arquivo de texto. Sem a
  última linha, uma cópia que parou depois do produto carregaria como uma loja que nunca vendeu nada.
- **Números e datas têm uma forma só.** `1.25` e `2026-06-23T19:40:10` são escritos do mesmo jeito no Brasil
  e nos Estados Unidos, seja qual for a língua do sistema.

### Um separador dentro de um campo

O recheio daquele salgado tem um ponto e vírgula, que é também o que separa os campos. Quem escreve põe uma
barra invertida antes dele e, como a barra invertida passa a significar algo, ela própria é escrita duas
vezes:

| No objeto | No arquivo |
|---|---|
| `;` | `\;` |
| `\` | `\\` |
| o fim de uma linha | `\n` ou `\r` |
| qualquer outro caractere | ele mesmo |

Quem lê passa pela linha uma vez, caractere por caractere. Depois de `peanuts` encontra uma barra invertida,
olha o próximo caractere, `;`, e o acrescenta ao campo em vez de fechar o campo. Dividir a linha com
`line.split(";")` teria cortado o recheio em dois.

O teste de um formato é a ida e volta: para todo objeto $x$,

$$
\mathrm{load}(\mathrm{save}(x)) = x
$$

`StoreFileTest` confere isso para duzentas lojas cujos nomes são feitos de pontos e vírgulas, barras
invertidas, fins de linha, acentos e emoji.

### Caracteres e bytes

Um arquivo guarda bytes, e uma *codificação* diz quais bytes representam cada caractere. Em UTF-8, `ã` são os
dois bytes `C3 A3`; em ISO 8859-1 é o único byte `E3`. Um arquivo escrito numa e lido na outra mostra as
letras erradas ou falha. `new FileReader(name)` usa a codificação padrão do Java, que antes do Java 18
dependia do sistema, então a loja sempre diz qual quer:
`Files.newBufferedReader(file, StandardCharsets.UTF_8)`. Esse leitor também lança uma
`MalformedInputException` quando os bytes não são UTF-8, em vez de pôr outro caractere no lugar deles.

## Ler o que outra pessoa escreveu

Quem consegue abrir um arquivo de texto consegue editá-lo. Por isso a leitura trata cada linha como trata o
que é digitado num menu:

1. A primeira linha precisa ter o nome do formato e uma versão conhecida.
2. Cada linha é dividida em campos, e o tipo do registro diz quantos precisam existir.
3. Cada campo é convertido, para um número inteiro, para uma quantia ou para uma data.
4. O construtor da classe confere as suas próprias regras. `new Snack(...)` recusa aqui um estoque negativo
   pelo mesmo motivo, e com a mesma exceção, que no menu de cadastro.
5. A última linha precisa contar os registros lidos, e ser a última.

Cada falha vira uma `StoreFileException` com o número da linha:

```text
Line 4: The stock must be a whole number, not "a few".
```

A leitura monta um `Store` novo pelo caminho, e o menu só passa a usá-lo se a última linha foi alcançada. Um
arquivo com um erro na última linha deixa a loja aberta como estava, e não substituída pela metade: validar
primeiro, mudar depois.

## Substituir um arquivo num passo só

O jeito óbvio de salvar é abrir o arquivo e escrever. Mas abrir um arquivo para escrita o esvazia na hora.
Se o programa parar antes do fim, porque o disco encheu ou a bateria acabou, a loja antiga se foi e a nova
está incompleta.

`TextFile.replace` nunca abre o arquivo antigo para escrita:

```mermaid
sequenceDiagram
    participant P as TextFile.replace
    participant T as store.txt.tmp
    participant F as store.txt
    Note over F: a loja antiga
    P->>T: escreve todas as linhas
    P->>T: force: espera os bytes estarem no disco
    Note over F: ainda a loja antiga
    P->>F: move store.txt.tmp sobre store.txt, atomicamente
    Note over F: a loja nova
```

*Atômico* quer dizer que ninguém consegue ver a troca pela metade: quem abre `store.txt` encontra o arquivo
antigo ou o novo. Se algum passo antes da troca falhar, o arquivo temporário é removido e o antigo nunca
foi tocado.

```java
Files.move(copy, target, StandardCopyOption.ATOMIC_MOVE);
```

Os dois arquivos precisam estar na mesma pasta, porque mover entre dois discos é copiar e depois apagar, e
isso não pode ser atômico. O Java lança então uma `AtomicMoveNotSupportedException`. Se uma troca atômica
substitui um arquivo que já existe, o Java deixa por conta do sistema; no Linux ela substitui.

### Exemplo resolvido: a codificação falha

`TextFileTest` salva cem mil linhas boas seguidas de uma que tem metade de um emoji, que nenhum byte em UTF-8
consegue representar. A maioria das linhas já está em `menu.txt.tmp` quando a codificação lança a exceção. O
teste então encontra na pasta um arquivo só, `menu.txt`, com o menu antigo.

## Dinheiro em decimal

Um `double` guarda um número como uma soma de potências de 2, e a maioria das quantias de dinheiro não é
uma. O `double` mais próximo de 0.1 é

$$
0.1000000000000000055511151231257827021181583404541015625
$$

e as diferenças se somam: dez vezes `0.1` dá `0.9999999999999999`, e três garrafas a 8.9 com um depósito de
1.5 dão `31.200000000000003`. Numa tela com duas casas decimais ninguém percebe. Num arquivo, o próximo
programa lê exatamente o que foi escrito, e um total deixa de bater com a soma das suas vendas.

`Money` guarda a quantia num `BigDecimal`, um número inteiro e uma quantidade de casas decimais: 8.90 é
$890 \cdot 10^{-2}$. Somas e produtos por um número inteiro são exatos:

$$
3 \cdot 890 + 3 \cdot 150 = 3120 \quad\Rightarrow\quad 3120 \cdot 10^{-2} = 31.20
$$

Dois detalhes importam. `new BigDecimal("8.9")` lê o texto, e `new BigDecimal(8.9)` traria junto o erro do
`double`. E o `equals` de `BigDecimal` diz que 2.0 e 2.00 são diferentes, porque têm quantidades diferentes
de casas decimais; `Money` guarda sempre duas, para que quantias iguais sejam iguais.

## Erros comuns

- **Dividir sem escapar.** `line.split(";")` funciona até o primeiro nome com ponto e vírgula, e então todo
  campo depois dele fica uma posição à direita.
- **Escrever com a codificação do sistema.** O arquivo fica bom na máquina que o escreveu.
- **Formatar números para pessoas num arquivo para programas.** `String.format("%.2f", 1.5)` escreve `1,50`
  num computador em português, e o programa não consegue ler o próprio arquivo.
- **Carregar nos objetos abertos.** Acrescentar cada registro à loja que está na tela durante a leitura deixa
  uma mistura para trás quando a linha 40 está errada.
- **Testar só que salvar funciona.** De um arquivo que ninguém carregou, não se sabe se guarda alguma coisa.

## Teste-se

1. Escreva à mão a linha de um salgado chamado `Pão; queijo`, com o recheio `C:\queijo`, 3 em estoque, a
   2.5. Salve uma loja com ele e compare.
2. `festa.txt` é cortado depois da linha da última venda. Que exceção é lançada, com que número de linha, e o
   que aconteceria se o formato não tivesse o registro `end`?
3. O programa é morto entre o `force` e o `move`. Quais são os dois arquivos da pasta, o que cada um guarda,
   e o que acontece com o segundo na próxima vez que a loja é salva?
4. Por que `check-layers.sh` compila o domínio numa pasta só dele em vez de junto com todo o resto?
5. Quais destes preços um `double` guarda com exatidão: 0.5, 1.25, 8.9? Escreva cada um como uma soma de
   potências de 2.
6. Um novo tipo de produto é vendido por peso. Que método de `StoreFile` muda, e por que nenhum método do
   próprio produto consegue escolher a classe a construir?

## Referências

Onde cada entrada foi conferida está nas
[referências de programação orientada a objetos](../../docs/references/object-oriented-programming.md).

- DEITEL, P. J.; DEITEL, H. M. Java: como programar. 8. ed. Pearson Prentice Hall, 2010. Para as classes, as
  interfaces e as exceções de onde este texto parte.
- WEISFELD, M. A. The object-oriented thought process. 3. ed. Addison-Wesley, 2009. Para decidir que classe
  tem que responsabilidade.
- ORACLE. Java SE 25 & JDK 25 API Specification: `Files`, `StandardCopyOption` e `FileChannel`, sobre ler,
  forçar a gravação no disco e mover; `BigDecimal`, sobre aritmética decimal.
- SHAFRANOVICH, Y. Common Format and MIME Type for Comma-Separated Values (CSV) Files. RFC 4180, 2005. A
  outra resposta comum a um separador dentro de um campo: aspas.
