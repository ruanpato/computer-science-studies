[English](README.md) · **Português**

# Sistema de loja

Uma pequena loja em Java que vende bebidas, bebidas retornáveis e salgados, guarda os seus clientes e
funcionários, soma as suas vendas e salva tudo num arquivo de texto, com um menu para cada coisa. Todo produto
estende a classe abstrata `Product` e implementa as interfaces `Priced` e `Printable`, então os menus tratam
todos eles pelas mesmas chamadas, e cada classe responde a essas chamadas do seu jeito. As classes se dividem
em três camadas, o que a loja é, os seus arquivos e os seus menus, e as regras de cada uma têm os seus testes.

| | |
|---|---|
| Área | [Programação orientada a objetos](../README.pt-BR.md) |
| Linguagem e ferramentas | Java 25, com código que também compila com `javac --release 8`; JUnit 6 e google-java-format |
| Roda em | `java` |

O código se limita ao Java 8, a versão que o trabalho pede, e os testes usam o JUnit 6 (Jupiter), o JUnit
da imagem `java` e dos outros trabalhos da área.

## O que pede

A loja:

- Modelar bebidas, clientes, funcionários e a empresa de uma loja, cada um numa classe com os seus
  atributos e um `toString`.
- Guardar as bebidas, os clientes e os funcionários em listas, começando com dados de exemplo.
- Oferecer um menu principal e um menu para cada lista: cadastrar, listar e buscar bebidas, vendê-las e
  repô-las; cadastrar e listar clientes e mudar o fiado deles; contratar e listar funcionários.

A sua hierarquia de tipos:

- Uma classe base abstrata para os produtos que a loja vende, com o estado que eles compartilham e
  operações abstratas que cada tipo de produto preenche.
- Interfaces para comportamentos como dar preço e imprimir, implementadas pelas classes concretas.
- Chamadas pela interface ou pela classe base onde o código dependeria da classe de um objeto.
- Testes JUnit que chamam cada operação pelo tipo da interface e conferem o resultado de cada classe
  concreta.
- Um diagrama de classes da hierarquia, em Mermaid.

Os seus erros:

- Classes de exceção próprias para as falhas da loja, entre elas um produto que não existe, um estoque
  pequeno demais para uma venda, e um preço ou uma quantidade que não são válidos.
- Construtores e métodos que conferem os seus argumentos e lançam a exceção correspondente.
- Menus que capturam as exceções, imprimem uma mensagem que diz o que aconteceu e mantêm o programa
  rodando.
- Try-with-resources ou `finally` em volta de todo recurso aberto.
- Testes JUnit que esperam cada exceção e conferem que o estado não mudou depois da operação que falhou.
- Uma descrição da hierarquia de exceções e de quando cada exceção é lançada.

O sistema completo:

- Produtos, estoque e vendas salvos num arquivo de texto, num formato documentado, e carregados de volta.
- Um menu para cada operação: cadastrar, listar, repor, vender e tirar relatórios.
- As classes da loja separadas dos menus e do acesso a arquivos.
- Testes JUnit para as regras da loja, e para uma loja que é salva e lida de volta idêntica.
- Um comando que compila, testa e inicia o sistema num container.
- A arquitetura num diagrama de classes, e um guia curto para quem usa.

## Conteúdo

O domínio, que não conhece console nem arquivo:

| Arquivo | O que tem |
|---|---|
| [Priced.java](Priced.java) | interface: o preço unitário, e o preço de uma quantidade e a sua regra como métodos default |
| [Printable.java](Printable.java) | interface: tipo, nome e resumo, e uma tabela de itens de qualquer classe |
| [Product.java](Product.java) | classe abstrata: nome, preço unitário e estoque, venda, reposição e a ficha; `kind`, `details` e `ownValues` são abstratos |
| [Drink.java](Drink.java) | uma bebida: teor alcoólico e volume, pelo preço unitário |
| [ReturnableDrink.java](ReturnableDrink.java) | uma bebida em garrafa retornável, com um depósito em cada garrafa |
| [Snack.java](Snack.java) | um salgado com recheio, três pelo preço de dois |
| [Catalog.java](Catalog.java) | os produtos da loja, cada um com um nome só seu: acrescentar, achar e listar |
| [Customer.java](Customer.java), [Employee.java](Employee.java) e [Company.java](Company.java) | quem compra, quem trabalha, com um id de um contador estático, e quem toca a loja |
| [Sale.java](Sale.java) | uma venda feita: data, produto, unidades, regra e total; ela nunca muda |
| [SalesReport.java](SalesReport.java) e [ProductTotal.java](ProductTotal.java) | a lista de vendas e os totais por produto, somados em laços |
| [Store.java](Store.java) | tudo isso num objeto só; `sell` tira do estoque e registra a venda |
| [Money.java](Money.java) | uma quantia de dinheiro em decimal, com somas exatas |
| [Table.java](Table.java) | linhas dispostas em colunas da largura da sua célula mais larga, dentro da moldura dos menus |
| [Require.java](Require.java) | as regras dos valores: um nome que não está em branco, uma quantia de dinheiro de 0 ou mais, uma quantidade de pelo menos um mínimo, uma medida acima de 0 |
| [StoreException.java](StoreException.java) e as suas subclasses | exceções verificadas: [UnknownProductException](UnknownProductException.java), [DuplicateProductException](DuplicateProductException.java) e [InsufficientStockException](InsufficientStockException.java), e [StoreFileException](StoreFileException.java), da camada dos arquivos |
| [InvalidValueException.java](InvalidValueException.java) e as suas subclasses | exceções não verificadas: [InvalidPriceException](InvalidPriceException.java), [InvalidQuantityException](InvalidQuantityException.java) e [InvalidNameException](InvalidNameException.java) |

Os arquivos, que conhecem o domínio e não conhecem o console:

| Arquivo | O que tem |
|---|---|
| [StoreFile.java](StoreFile.java) | salva uma loja e a carrega de volta, no [formato abaixo](#o-arquivo-da-loja) |
| [Fields.java](Fields.java) | os campos de uma linha, com escape nos caracteres que a quebrariam |
| [TextFile.java](TextFile.java) | lê as linhas de um arquivo em UTF-8, e substitui um arquivo num passo só |
| [PriceList.java](PriceList.java) | a tabela de preços, e a sua cópia num arquivo de texto |
| [SalesCsv.java](SalesCsv.java) | as vendas como valores separados por vírgula |

Os menus, que conhecem o resto:

| Arquivo | O que tem |
|---|---|
| [Program.java](Program.java) e [SampleStore.java](SampleStore.java) | o início do programa, e a loja com que ele começa |
| [MainMenu.java](MainMenu.java) | o menu principal e a lista de tudo o que há na loja |
| [ProductsMenu.java](ProductsMenu.java), [CustomersMenu.java](CustomersMenu.java), [EmployeesMenu.java](EmployeesMenu.java), [SalesMenu.java](SalesMenu.java) e [FilesMenu.java](FilesMenu.java) | um menu cada um |
| [Input.java](Input.java) | lê números e quantias do console e pede de novo quando uma linha não é isso |
| [FileQuestion.java](FileQuestion.java) | pergunta o nome de um arquivo, o escreve e avisa o que deu errado |
| [Line.java](Line.java) | um título, algo feito ou um problema, com uma cor num terminal |

E os scripts:

| Arquivo | O que tem |
|---|---|
| [demo.sh](demo.sh) | uma sessão roteirizada em doze passos |
| [check-layers.sh](check-layers.sh) | compila cada camada só com as camadas abaixo dela |
| [check-colours.sh](check-colours.sh) | toca uma sessão num pseudoterminal e procura as cores |

## Como rodar

### Em container

Na raiz do repositório (veja o [guia de execução](../../docs/running.pt-BR.md) para a primeira
configuração):

```sh
./run object-oriented-programming/store-system test     # compila, roda todos os testes e inicia a loja na demo
./run object-oriented-programming/store-system run      # compila e abre a loja
./run object-oriented-programming/store-system demo     # toca uma sessão roteirizada, sem entrada
./run object-oriented-programming/store-system shell    # abre um shell na mesma imagem
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos. Num terminal os títulos e as mensagens têm
cores; `./run --no-color`, ou a variável `NO_COLOR`, as desliga.

### Nativo

Na pasta da área, `object-oriented-programming`, com as ferramentas listadas no
[README dela](../README.pt-BR.md#scripts-compartilhados):

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | um JDK 25, como o Temurin; os jars do JUnit e do google-java-format | `sh build.sh store-system && sh run-main.sh store-system Program` |
| macOS | o mesmo, e o GNU coreutils para o `timeout` | o mesmo |
| Windows | WSL, com os requisitos do Linux | o mesmo |

`sh store-system/demo.sh` toca a demonstração depois de `sh build.sh store-system`, e
`JUNIT_JAR=<caminho do jar> sh test-work.sh store-system` roda os casos gravados, os testes unitários e a
conferência de formatação. `check-colours.sh` precisa também do comando `script` do util-linux. Os comandos
nativos foram conferidos no Linux, dentro do container, e não no macOS nem no Windows.

### Usar a loja

O programa abre com uma loja de exemplo. Cada menu lista as suas opções com um número: digite o número e
Enter. A opção `0` volta, e `1938` encerra o programa de qualquer menu menos o principal, onde quem encerra é
o `0`.

| Para | Vá em |
|---|---|
| cadastrar, vender ou repor um produto, ou ver os seus dados | 1) Products menu, opções 1, 2, 3 e 5 |
| listar todos os produtos | 1) Products menu, opção 4 |
| ver o preço de uma quantidade de cada produto, na tela ou num arquivo | 1) Products menu, opções 6 e 7 |
| cadastrar e listar clientes, ou mudar quem compra fiado | 2) Customers menu |
| contratar e listar funcionários | 3) Employees menu |
| ver tudo numa tabela só | 4) See everything in the store |
| ver cada venda, ou os totais por produto | 5) Sales menu, opções 1 e 2 |
| salvar a loja, ou abrir uma que foi salva | 6) Files menu, opções 1 e 2 |
| levar as vendas para uma planilha | 6) Files menu, opção 3 |

- Um produto é achado pelo nome inteiro, com as mesmas maiúsculas e os mesmos acentos. Preços e volumes têm
  ponto decimal, como em `8.9`.
- **Nada é salvo sozinho.** Salve a loja antes de encerrar o programa, com a opção 1 do menu de arquivos, e
  carregue o arquivo com a opção 2 da próxima vez. Carregar substitui a loja aberta, então salve essa antes se
  quiser ficar com ela.
- Os nomes de arquivo são relativos à pasta em que o programa roda, que para o `./run` é
  `object-oriented-programming`. `build/store.txt` é um bom nome: o Git ignora essa pasta. Mas o comando
  `clean` e outras compilações podem mexer nela, então guarde em outro lugar o que quiser manter.

### Exemplos

O preço de três unidades de cada produto, com as opções numeradas dos menus filtradas pelo `grep` e as
linhas vazias reduzidas pelo `cat -s`:

```text
$ printf '1\n6\n3\n0\n0\n' | ./run object-oriented-programming/store-system run | grep -v '^|   [0-9]*) ' | cat -s
|   Main menu|

|   Products menu|

|   Enter the quantity: |

|   Price of 3 of each product|
|   Kind              Name                                         Rule                       Total|
|   Drink             Whisky                                       unit price                 901.5|
|   Drink             Mixtus Artis Cabernet Sauvignon Merlot 2017  unit price                 65.97|
|   Drink             Corote                                       unit price                   4.5|
|   Returnable drink  Litrão Estupidamente Gelado                  plus 1.5 deposit a bottle   31.2|
|   Snack             Pastel de Vento                              3 for the price of 2           4|
|   Snack             Coxinha de Ontem                             3 for the price of 2           7|
|   Snack             Ovo Colorido                                 3 for the price of 2         2.5|

|   Products menu|

|   Main menu|

|   Exiting...|
```

As vendas de uma loja carregada de [tests/files/festa.txt](tests/files/festa.txt):

```text
$ printf '6\n2\nstore-system/tests/files/festa.txt\n0\n5\n2\n0\n0\n' | ./run object-oriented-programming/store-system run | grep -v '^|   [0-9]*) ' | cat -s
|   Main menu|

|   Files menu|

|   Enter the name of the file: |

|   Store with 3 products, 2 customers, 1 employee and 3 sales loaded from store-system/tests/files/festa.txt.|

|   Files menu|

|   Main menu|

|   Sales menu|

|   Totals per product|
|   Kind        Product               Sales  Units  Total|
|   Drink       Quentão do Pajé           2     14     91|
|   Snack       Pé de Moleque Adulto      1      9    7.5|
|   Everything                            3     23   98.5|

|   Sales menu|

|   Main menu|

|   Exiting...|
```

## Conceitos

### Arquitetura

Cada camada usa só as de baixo: os menus usam os arquivos e o domínio, os arquivos usam o domínio, e o domínio
não usa nada além da biblioteca do Java. `check-layers.sh` as compila nessa ordem.

```mermaid
classDiagram
    direction TB
    class MainMenu {
        -Store store
        +show()
    }
    class ProductsMenu
    class CustomersMenu
    class EmployeesMenu
    class SalesMenu
    class FilesMenu {
        +show() Store
    }
    class StoreFile {
        +save(Path file, Store store)$
        +load(Path file)$ Store
    }
    class SalesCsv {
        +save(Path file, List~Sale~ sales)$
    }
    class PriceList {
        +table(List~Product~ items, int quantity)$ Table
        +save(Path file, List~Product~ products, int quantity)$
    }
    class TextFile {
        +read(Path file)$ List~String~
        +replace(Path file, List~String~ lines)$
    }
    class Store {
        +sell(String name, int quantity) Sale
        +sales() List~Sale~
        +everything() List~Printable~
    }
    class Catalog {
        +add(Product product)
        +find(String name) Product
        +products() List~Product~
    }
    class Sale {
        -LocalDateTime when
        -String product
        -int quantity
        -Money total
    }
    class SalesReport {
        +byProduct(List~Sale~ sales)$ List~ProductTotal~
        +table(List~Sale~ sales)$ Table
    }
    MainMenu ..> ProductsMenu
    MainMenu ..> CustomersMenu
    MainMenu ..> EmployeesMenu
    MainMenu ..> SalesMenu
    MainMenu ..> FilesMenu
    MainMenu --> Store
    ProductsMenu ..> PriceList
    SalesMenu ..> SalesReport
    FilesMenu ..> StoreFile
    FilesMenu ..> SalesCsv
    StoreFile ..> TextFile
    SalesCsv ..> TextFile
    StoreFile ..> Store
    SalesReport ..> Sale
    Store *-- "1" Catalog
    Store *-- "1" Company
    Store *-- "*" Customer
    Store *-- "*" Employee
    Store *-- "*" Sale
    Catalog *-- "*" Product
```

Os produtos e as suas interfaces:

```mermaid
classDiagram
    class Priced {
        <<interface>>
        +unitPrice() Money
        +priceFor(int quantity) Money
        +pricingRule() String
    }
    class Printable {
        <<interface>>
        +kind() String
        +name() String
        +summary() String
        +table(List~Printable~ items)$ Table
    }
    class Product {
        <<abstract>>
        -String name
        -Money price
        -int stock
        +checkStock(int amount) boolean
        +sell(int amount) Money
        +restock(int amount)
        +kind()* String
        +ownValues()* List~String~
        #details()* String
        +toString() String
    }
    class Drink {
        -String alcoholContent
        -double volume
    }
    class ReturnableDrink {
        -Money deposit
        +priceFor(int quantity) Money
        +pricingRule() String
    }
    class Snack {
        -String filling
        +priceFor(int quantity) Money
        +pricingRule() String
    }
    Priced <|.. Product
    Printable <|.. Product
    Product <|-- Drink
    Drink <|-- ReturnableDrink
    Product <|-- Snack
    Printable <|.. Customer
    Printable <|.. Employee
    Printable <|.. Company
```

- **Uma classe abstrata.** `Product` guarda o que todo produto tem: um nome, um preço unitário e um estoque,
  a conferência de estoque, a venda e a reposição. Ela não pode ser instanciada: `kind`, `details` e
  `ownValues` não têm corpo, e cada classe concreta dá um. O seu `toString` é `final` e monta a ficha em
  volta de `details`, então toda ficha tem as mesmas linhas compartilhadas e, no meio, as linhas do seu tipo.
- **Interfaces com métodos default.** `Priced` declara `unitPrice` e dá corpo a `priceFor` e a
  `pricingRule`: o preço unitário vezes a quantidade. `Drink` fica com os defaults; `ReturnableDrink` e
  `Snack` os sobrescrevem.
- **Polimorfismo.** `Store` só conhece um `Catalog` de `Product`. Uma venda chama
  `product.sell(quantity)`, que chama `priceFor`, e a classe do objeto escolhe o corpo em tempo de execução.
  Para três unidades, com um preço unitário $p$ e um depósito $d$:

  | Classe | `priceFor(q)` | Produto | `priceFor(3)` |
  |---|---|---|---|
  | `Drink` | $p \cdot q$ | Corote, $p = 1.5$ | 4.5 |
  | `ReturnableDrink` | $(p + d) \cdot q$ | Litrão Estupidamente Gelado, $p = 8.9$, $d = 1.5$ | 31.2 |
  | `Snack` | $p \cdot (q - \lfloor q / 3 \rfloor)$ | Pastel de Vento, $p = 2$ | 4 |

- **Uma chamada para toda classe.** `Printable.table` recebe uma lista de `Printable` e pede a cada item o
  seu tipo, nome e resumo. A opção 4 do menu principal põe produtos, clientes, funcionários e a empresa
  numa só `List<Printable>` e a imprime. A loja distingue os tipos em só dois lugares, onde um produto é
  criado: o tipo digitado no menu de cadastro, ou lido de um arquivo, escolhe o construtor.
- **Membros estáticos.** `Employee` numera os seus objetos com um contador estático, lido pelo nome da
  classe.
- **Exceções da loja.** Um valor que quebra uma regra de uma classe lança uma exceção não verificada, uma
  subclasse de `InvalidValueException`, que estende `IllegalArgumentException`. Uma operação que não pode
  ser feita com valores válidos lança uma verificada, uma subclasse de `StoreException`, que cada chamada
  precisa capturar ou declarar; um arquivo da loja com uma linha que quebra o formato também é uma dessas.
  Toda conferência vem antes de qualquer mudança, então uma operação que falha deixa os objetos como estavam.

  ```mermaid
  classDiagram
      Exception <|-- RuntimeException
      RuntimeException <|-- IllegalArgumentException
      IllegalArgumentException <|-- InvalidValueException
      InvalidValueException <|-- InvalidPriceException
      InvalidValueException <|-- InvalidQuantityException
      InvalidValueException <|-- InvalidNameException
      Exception <|-- StoreException
      StoreException <|-- UnknownProductException
      StoreException <|-- DuplicateProductException
      StoreException <|-- InsufficientStockException
      StoreException <|-- StoreFileException
      class StoreException {
          <<abstract>>
      }
  ```

  | Exceção | Tipo | Lançada por | Quando |
  |---|---|---|---|
  | `InvalidPriceException` | não verificada | os construtores dos produtos, de `Employee` e de `Sale`, e `Money.of` | um preço, um depósito, um salário ou um total é negativo, um preço é de um trilhão ou mais, ou uma quantia não é um número com até duas casas decimais |
  | `InvalidQuantityException` | não verificada | os construtores dos produtos, de `Employee` e de `Sale`, `sell`, `restock`, `priceFor` | um estoque ou id negativo, um volume que não é maior que 0, uma venda ou reposição de menos de uma unidade, o preço de uma quantidade negativa |
  | `InvalidNameException` | não verificada | os construtores de todas as classes, `FileQuestion` | um nome, nome fantasia, recheio ou nome de arquivo em branco |
  | `UnknownProductException` | verificada | `Catalog.find` | nenhum produto tem o nome digitado |
  | `DuplicateProductException` | verificada | `Catalog.add` | outro produto já tem o nome |
  | `InsufficientStockException` | verificada | `Product.sell`, `Store.sell` | o estoque tem menos unidades do que a venda pede |
  | `StoreFileException` | verificada | `StoreFile.load` | uma linha do arquivo não é o que o formato pede; a mensagem começa com o número dela |

  A `IOException` de um arquivo e a `InputMismatchException` de uma palavra onde vai um número vêm da
  biblioteca do Java; `FileQuestion` e `FilesMenu` capturam a primeira, e `Input` a segunda.
- **Dinheiro em decimal.** `Money` guarda uma quantia como um `BigDecimal` com duas casas decimais, então um
  total é exatamente a soma das suas vendas, na tela e num arquivo. Só o volume de uma bebida é um `double`.

### O arquivo da loja

`StoreFile` escreve uma loja como texto em UTF-8, um registro por linha. Este é o
[tests/files/festa.txt](tests/files/festa.txt), que os testes carregam:

```text
store-system 1
company;Bodega do Joãozin;none;none
product;Drink;Quentão do Pajé;38;6.5;13;200.0
product;Returnable drink;Guaraná Jurássico;20;4.0;0;600.0;0.5
product;Snack;Pé de Moleque Adulto;91;1.25;peanuts\; or so they say
customer;Noiva da Quadrilha;none;yes;none
customer;Noivo em Fuga;none;no;none
employee;12;Sinhá Sanfona;Forrozeira;none;none;1212.5;24/06/1980
sale;2026-06-23T19:05:00;Drink;Quentão do Pajé;12;unit price;78.0
sale;2026-06-23T19:40:10;Snack;Pé de Moleque Adulto;9;3 for the price of 2;7.5
sale;2026-06-24T00:15:59;Drink;Quentão do Pajé;2;unit price;13.0
end;10
```

A primeira linha é o nome do formato, um espaço e a sua versão, que é 1. Depois cada linha é um registro, com
os campos separados por ponto e vírgula:

| Registro | Campos, em ordem | Quantos |
|---|---|---|
| `company` | nome fantasia, CNPJ, telefone | um, na segunda linha |
| `product` | tipo, nome, estoque, preço unitário, e os valores do tipo: para `Drink`, teor alcoólico e volume em ml; para `Returnable drink`, os mesmos dois e o depósito; para `Snack`, o recheio | qualquer número |
| `customer` | nome, CPF, se compra fiado (`yes` ou `no`), telefone | qualquer número |
| `employee` | id, nome, cargo, telefone, CPF, salário, data de contratação | qualquer número |
| `sale` | data e hora, tipo, nome do produto, unidades, regra, total | qualquer número |
| `end` | quantos registros vêm antes dele | um, na última linha |

- Os números têm ponto decimal, as quantias de dinheiro no máximo duas casas decimais, e a data de uma venda é
  `ano-mês-diaThora:minuto:segundo`, no horário do computador que vendeu.
- Dentro de um campo, `\;` é um ponto e vírgula, `\\` uma barra invertida, `\n` e `\r` os fins de uma linha. Uma
  barra invertida antes de qualquer outra coisa é um erro.
- O programa escreve os registros na ordem da tabela. Ele os lê em qualquer ordem, desde que a empresa venha
  primeiro e o fim por último.
- Os fins de linha do Windows e a marca de ordem de bytes que alguns editores escrevem são aceitos.
- Toda linha é conferida como se tivesse sido digitada num menu. A primeira que quebra uma regra para a leitura
  com o seu número, e a loja aberta fica como estava.
- Salvar escreve num arquivo de mesmo nome com `.tmp` no fim, espera que ele esteja no disco e só então o põe no
  lugar do antigo. Se o programa ou o disco falhar no meio do caminho, o arquivo antigo está inteiro.

### Onde entra uma mudança

| Para mudar | Olhe |
|---|---|
| como um produto tem o seu preço calculado | `priceFor` e `pricingRule` da classe dele; nada mais calcula preço |
| o que acontece quando o estoque muda | `Product.sell` e `Product.restock`; nada mais o muda |
| os tipos de produto | uma classe, e os dois lugares que criam produtos: `ProductsMenu.readProduct` e `StoreFile.product` |
| o que se relata sobre as vendas | `SalesReport`, que recebe uma `List<Sale>` e devolve uma lista ou uma `Table` |
| o que um arquivo da loja guarda | `StoreFile`, com uma versão nova na primeira linha |

A explicação completa, com uma comparação entre interfaces e classes abstratas nesta loja, está em
[Classes, herança e polimorfismo](../notes/classes-inheritance-and-polymorphism.pt-BR.md#classes-abstratas-e-interfaces);
as exceções estão em [Exceções e validação de entrada](../notes/exceptions-and-input-validation.pt-BR.md), e as
camadas, o arquivo e o dinheiro em [Salvar objetos em arquivos](../notes/saving-objects-to-files.pt-BR.md).

## Testes

```sh
./run object-oriented-programming/store-system test
```

- Dezesseis casos gravados, em [tests/Program](tests/Program/), cada um uma sessão digitada nos menus; os
  [scripts compartilhados](../README.pt-BR.md#scripts-compartilhados) explicam como eles rodam.
  - `drinks`: listar, mostrar, vender, repor e cadastrar bebidas funciona para bebidas que existem e avisa
    quando uma não existe.
  - `kinds`: a mesma quantidade custa o que a regra de cada tipo diz, e um salgado e uma bebida retornável
    cadastrados pelo menu ganham a ficha do seu tipo.
  - `everything`: uma tabela lista os produtos, os clientes, os funcionários e a empresa.
  - `product-errors`: um nome desconhecido, uma venda de 0 e uma maior que o estoque, uma reposição
    negativa, um nome já usado e seis valores que quebram uma regra recebem cada um uma mensagem, e os
    produtos ficam como estavam.
  - `bad-input`: palavras digitadas onde os menus pedem números são recusadas uma a uma, e um nome de
    cliente em branco e um salário negativo não são cadastrados.
  - `save-prices`: a tabela de preços é salva num arquivo, e uma pasta que não existe, uma quantidade
    negativa e um nome de arquivo em branco são avisados.
  - `sales-report`: quatro vendas, duas delas do mesmo produto, dão os totais calculados à mão, e uma venda
    recusada não está em nenhum deles.
  - `save-and-load`: uma loja salva depois de uma venda e carregada depois de uma segunda tem o estoque e as
    vendas da primeira.
  - `loaded-sales`: um arquivo da loja escrito à mão dá os seus produtos, as suas pessoas e as suas vendas com
    data.
  - `load-errors`: um arquivo que não existe, um com uma palavra no lugar de um estoque, uma pasta e um nome em
    branco são avisados, e a loja aberta fica como estava.
  - `export-sales`: as vendas vão para um arquivo CSV, e uma pasta que não existe é avisada.
  - `end-of-input`: o programa encerra sozinho quando a entrada acaba no meio de uma venda.
  - `customers`: cadastrar um cliente, listá-los e mudar o fiado de um.
  - `employees`: contratar um funcionário e listá-los.
  - `invalid-option`: uma opção que não existe mostra o menu de novo.
  - `exit-from-submenu`: a opção `1938` encerra o programa a partir de um menu.
- Testes unitários, em [tests](tests/):
  - [PricingTest.java](tests/PricingTest.java) dá o preço de cada tipo por `Priced`, compara a regra dos
    salgados com a contagem dos salgados um a um para toda quantidade até 100, e confere para cada tipo
    que zero unidades custam 0 e que mais unidades nunca custam menos.
  - [ProductTest.java](tests/ProductTest.java) confere o tipo, a ficha e a reposição de cada tipo por
    `Product`, e o alinhamento da tabela de preços.
  - [PrintableTest.java](tests/PrintableTest.java) pede a uma bebida, a uma bebida retornável, a um
    salgado, a dois clientes, a um funcionário e à empresa o seu tipo, nome e resumo por `Printable`, e
    confere a tabela de tudo.
  - [StoreTest.java](tests/StoreTest.java): a conferência de estoque de uma bebida, ids de funcionários
    consecutivos, o fiado mostrado para um cliente e um cliente novo que deixa os outros como estavam.
  - [ProductErrorsTest.java](tests/ProductErrorsTest.java) quebra uma vez cada regra dos produtos e do
    catálogo, espera a exceção daquela regra e a sua mensagem, e confere que o estoque e o catálogo não
    mudaram; confere também quais exceções são verificadas e quais não são.
  - [InputAndPeopleTest.java](tests/InputAndPeopleTest.java) digita palavras onde `Input` lê números, e
    quebra as regras de clientes, funcionários e da empresa; um funcionário recusado não pega id.
  - [MoneyTest.java](tests/MoneyTest.java) soma dez vezes 0.1 em binário e em decimal, e escreve quantias de
    dois jeitos e as lê de volta.
  - [SalesTest.java](tests/SalesTest.java), com um relógio parado, confere o que uma venda guarda, que uma
    recusada não é registrada, o relatório e a sua ordem. Depois de 300 vendas e reposições aleatórias, o
    estoque é o que as vendas dizem que deveria ser, e as vendas em outra ordem dão o mesmo relatório.
  - [StoreFileTest.java](tests/StoreFileTest.java) salva lojas e as lê de volta idênticas: a de exemplo, uma
    com a maior venda possível, e 200 cujos nomes são feitos de separadores, barras invertidas, fins de linha,
    acentos e emoji. Um arquivo cortado em cada um dos seus bytes é recusado, e 25 linhas ruins são avisadas
    com o seu número.
  - [TextFileTest.java](tests/TextFileTest.java) faz uma escrita falhar depois de cem mil linhas e encontra o
    arquivo antigo inteiro e nenhum outro; também substitui um arquivo por um link simbólico.
  - [SalesCsvTest.java](tests/SalesCsvTest.java) confere o cabeçalho, os valores e as aspas.
  - [LineTest.java](tests/LineTest.java) confere quando há cores e o que elas acrescentam a uma linha.
  - [PriceListTest.java](tests/PriceListTest.java) salva a tabela de preços numa pasta temporária e a lê de
    volta, e confere que uma pasta que não existe e uma quantidade negativa não criam arquivo.
- `check-layers.sh`, que falha se uma classe do domínio usa um menu, um arquivo ou o console, ou se uma classe
  dos arquivos usa um menu ou o console.
- `check-colours.sh`, que toca uma sessão num pseudoterminal, num com `NO_COLOR` definida e para um arquivo, e
  só acha cores na primeira.
- A demonstração, que para no primeiro passo cuja saída não tem a linha de que ele trata.
- Uma compilação do código com `javac --release 8`, e a conferência de formatação do código.

## Limitações

- O teor alcoólico fica como o texto digitado, como no exemplo `11,5`, e não é conferido; nem o CPF, os
  telefones e a data de contratação.
- Um número grande demais para um `int` recebe a mensagem de uma palavra que não é número inteiro.
- Encerrar o programa não salva a loja, nem pergunta; e o programa não abre sozinho o último arquivo.
- Salvar escreve a loja inteira de novo, e nada trava o arquivo. Com dois programas no mesmo arquivo, vale o
  último que salvou.
- O passo que substitui o arquivo foi conferido no Linux, onde ele substitui de uma vez um arquivo que já
  existe. A pasta em si não é forçada para o disco, então depois de uma queda de energia o arquivo que está lá
  pode ser o antigo.
- O arquivo que está sendo escrito tem o nome do final com `.tmp` no fim; um arquivo seu com esse nome seria
  sobrescrito.
- As vendas de um arquivo ficam por si: a leitura não as compara com o estoque nem com os produtos, então quem
  edita o arquivo pode fazê-los discordar.
- Uma venda tem um produto e nenhum cliente, e não pode ser desfeita. Um produto não pode ser removido, nem o
  seu preço mudado.
- Uma venda cobra o depósito de uma bebida retornável, mas a loja não recebe garrafa de volta.
- Uma quantia de dinheiro tem no máximo duas casas decimais, e um preço fica abaixo de um trilhão.
- Uma planilha pode tomar por fórmula um produto exportado cujo nome começa com `=`.
- As colunas das tabelas contam caracteres, então um nome com emoji, ou com um acento escrito como caractere
  separado, desloca a sua linha.
- Um nome com espaços funciona para produtos e clientes, que leem linhas inteiras, mas a busca compara o
  nome inteiro, inclusive maiúsculas e minúsculas.
- A empresa não tem menu: ela vem com a loja de exemplo ou com um arquivo.
- A opção do menu de clientes que muda o fiado não fecha a linha com `|`.
- O código compila para o Java 8 e só foi rodado no Java 25.

## Além do enunciado

- A lista de tudo o que há na loja, por uma chamada sobre `Printable`: a opção 4 do menu principal.
- Uma tabela de preços de todos os produtos para uma quantidade: a opção 6 do menu de produtos, como no
  exemplo acima.
- A regra de cada tipo ao lado do total de uma venda, por exemplo `Total: 4 (3 for the price of 2)`.
- Uma demonstração roteirizada em doze passos, em que o programa é encerrado e aberto de novo entre salvar e
  carregar:
  `./run object-oriented-programming/store-system demo`.
- A tabela de preços salva num arquivo: a opção 7 do menu de produtos.
- Um texto sobre exceções verificadas e não verificadas, com a escolha feita para cada exceção da loja, em
  [Exceções e validação de entrada](../notes/exceptions-and-input-validation.pt-BR.md#exceções-verificadas-e-não-verificadas).
- Mensagens que dizem o que fazer em seguida, como `No product is named Corrote. Option 4 lists the products.`
- Uma conferência de que o código compila para o Java 8, no comando de teste.
- Os totais por produto, com o número de vendas e de unidades: a opção 2 do menu de vendas.
- As vendas exportadas para CSV: a opção 3 do menu de arquivos.
- Cores para os títulos, para o que foi feito e para os problemas, num terminal.
- Os clientes, os funcionários e a empresa no arquivo da loja, ao lado dos produtos, do estoque e das vendas.
- Um jeito de salvar que nunca deixa um arquivo escrito pela metade, e um arquivo que diz quando foi cortado.
- Uma conferência de que cada classe fica na sua camada.
- Uma comparação entre interfaces e classes abstratas com código da loja, no
  [texto de conceitos](../notes/classes-inheritance-and-polymorphism.pt-BR.md#interfaces-ou-uma-classe-abstrata).

## Referências

Os ISBNs e onde cada entrada foi conferida estão nas
[referências de programação orientada a objetos](../../docs/references/object-oriented-programming.md).

- DEITEL, P. J.; DEITEL, H. M. Java: como programar. 8. ed. Pearson Prentice Hall, 2010.
- HORSTMANN, C. S.; CORNELL, G. Core Java, volume 1: fundamentos. 8. ed. Pearson Education do Brasil, 2010.
- WEISFELD, M. A. The object-oriented thought process. 3. ed. Addison-Wesley, 2009.
- ORACLE. The Java Language Specification, Java SE 25, capítulos 8, 9 e 11, e seção 14.20.
- ORACLE. Java SE 25 & JDK 25 API Specification: `InputMismatchException`, `Files`, `StandardCopyOption`,
  `FileChannel` e `BigDecimal`.
- SHAFRANOVICH, Y. Common Format and MIME Type for Comma-Separated Values (CSV) Files. RFC 4180, 2005.
