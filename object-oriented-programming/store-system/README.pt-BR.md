[English](README.md) · **Português**

# Sistema de loja

Uma pequena loja em Java que vende bebidas, bebidas retornáveis e salgados e guarda os seus clientes e
funcionários, com um menu para cada. Todo produto estende a classe abstrata `Product` e implementa as
interfaces `Priced` e `Printable`, então os menus tratam todos eles pelas mesmas chamadas, e cada classe
responde a essas chamadas do seu jeito: uma chamada dá o preço de três unidades de cada produto, outra
lista tudo o que a loja tem. Cada classe confere os valores que recebe e lança uma exceção da loja quando
um quebra uma regra ou uma operação não pode ser feita; os menus transformam cada exceção numa mensagem e
seguem.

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

## Conteúdo

| Arquivo | O que tem |
|---|---|
| [Program.java](Program.java) | os dados de exemplo, o menu principal e a lista de tudo o que há na loja |
| [Priced.java](Priced.java) | interface: o preço unitário, e o preço de uma quantidade e a sua regra como métodos default |
| [Printable.java](Printable.java) | interface: tipo, nome e resumo, e uma tabela de itens de qualquer classe |
| [Product.java](Product.java) | classe abstrata: nome, preço unitário e estoque, venda, reposição e a ficha; `kind` e `details` são abstratos |
| [Drink.java](Drink.java) | uma bebida: teor alcoólico e volume, pelo preço unitário |
| [ReturnableDrink.java](ReturnableDrink.java) | uma bebida em garrafa retornável, com um depósito em cada garrafa |
| [Snack.java](Snack.java) | um salgado com recheio, três pelo preço de dois |
| [Catalog.java](Catalog.java) | os produtos da loja, cada um com um nome só seu: acrescentar, achar e listar |
| [ProductsMenu.java](ProductsMenu.java) | o menu de produtos: cadastrar um produto de qualquer tipo, vender, repor, listar, mostrar um, dar o preço de todos e salvar os preços num arquivo |
| [PriceList.java](PriceList.java) | escreve a tabela de preços num arquivo de texto, num bloco try-with-resources |
| [Table.java](Table.java) | linhas dispostas em colunas da largura da sua célula mais larga, dentro da moldura dos menus |
| [Input.java](Input.java) | lê números do console e pede de novo quando uma linha não é número |
| [Require.java](Require.java) | as regras dos valores: um nome que não está em branco, uma quantia de dinheiro de 0 ou mais, uma quantidade de pelo menos um mínimo, uma medida acima de 0 |
| [StoreException.java](StoreException.java) e as suas três subclasses | exceções verificadas: [UnknownProductException](UnknownProductException.java), [DuplicateProductException](DuplicateProductException.java) e [InsufficientStockException](InsufficientStockException.java) |
| [InvalidValueException.java](InvalidValueException.java) e as suas três subclasses | exceções não verificadas: [InvalidPriceException](InvalidPriceException.java), [InvalidQuantityException](InvalidQuantityException.java) e [InvalidNameException](InvalidNameException.java) |
| [Customer.java](Customer.java) | um cliente e o menu de clientes: cadastrar, listar e mudar o fiado |
| [Employee.java](Employee.java) | um funcionário, com um id de um contador estático, e o menu de funcionários |
| [Company.java](Company.java) | a empresa da loja e métodos para mostrar empresas |
| [demo.sh](demo.sh) | uma sessão roteirizada em sete passos |

O menu principal leva aos menus de produtos, de clientes e de funcionários, e a sua opção 4 lista tudo o
que há na loja. Cada menu tem uma opção `1938` que encerra o programa na hora.

## Como rodar

### Em container

Na raiz do repositório (veja o [guia de execução](../../docs/running.pt-BR.md) para a primeira
configuração):

```sh
./run object-oriented-programming/store-system test     # compila e roda todos os testes
./run object-oriented-programming/store-system run      # roda a loja
./run object-oriented-programming/store-system demo     # toca uma sessão roteirizada, sem entrada
./run object-oriented-programming/store-system shell    # abre um shell na mesma imagem
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos.

### Nativo

Na pasta da área, `object-oriented-programming`, com as ferramentas listadas no
[README dela](../README.pt-BR.md#scripts-compartilhados):

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | um JDK 25, como o Temurin; os jars do JUnit e do google-java-format | `sh build.sh store-system && sh run-main.sh store-system Program` |
| macOS | o mesmo, e o GNU coreutils para o `timeout` | o mesmo |
| Windows | WSL, com os requisitos do Linux | o mesmo |

`sh store-system/demo.sh` toca a demonstração depois de `sh build.sh store-system`. Os comandos nativos
foram conferidos no Linux, dentro do container, e não no macOS nem no Windows.

### Exemplo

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

## Conceitos

```mermaid
classDiagram
    class Priced {
        <<interface>>
        +unitPrice() double
        +priceFor(int quantity) double
        +pricingRule() String
        +money(double amount)$ String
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
        -double price
        -int stock
        +checkStock(int amount) boolean
        +sell(int amount) double
        +restock(int amount)
        +kind()* String
        #details()* String
        +toString() String
    }
    class Drink {
        -String alcoholContent
        -double volume
    }
    class ReturnableDrink {
        -double deposit
        +priceFor(int quantity) double
        +pricingRule() String
    }
    class Snack {
        -String filling
        +priceFor(int quantity) double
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
    ProductsMenu --> "*" Product
```

- **Uma classe abstrata.** `Product` guarda o que todo produto tem: um nome, um preço unitário e um estoque,
  a conferência de estoque, a venda e a reposição. Ela não pode ser instanciada: `kind` e `details` não têm
  corpo, e cada classe concreta dá um. O seu `toString` é `final` e monta a ficha em volta de `details`,
  então toda ficha tem as mesmas linhas compartilhadas e, no meio, as linhas do seu tipo.
- **Interfaces com métodos default.** `Priced` declara `unitPrice` e dá corpo a `priceFor` e a
  `pricingRule`: o preço unitário vezes a quantidade. `Drink` fica com os defaults; `ReturnableDrink` e
  `Snack` os sobrescrevem.
- **Polimorfismo.** `ProductsMenu` só conhece uma `List<Product>`. Uma venda chama
  `product.sell(quantity)`, que chama `priceFor`, e a classe do objeto escolhe o corpo em tempo de execução.
  Para três unidades, com um preço unitário $p$ e um depósito $d$:

  | Classe | `priceFor(q)` | Produto | `priceFor(3)` |
  |---|---|---|---|
  | `Drink` | $p \cdot q$ | Corote, $p = 1.5$ | 4.5 |
  | `ReturnableDrink` | $(p + d) \cdot q$ | Litrão Estupidamente Gelado, $p = 8.9$, $d = 1.5$ | 31.2 |
  | `Snack` | $p \cdot (q - \lfloor q / 3 \rfloor)$ | Pastel de Vento, $p = 2$ | 4 |

- **Uma chamada para toda classe.** `Printable.table` recebe uma lista de `Printable` e pede a cada item o
  seu tipo, nome e resumo. A opção 4 do menu principal põe produtos, clientes, funcionários e a empresa
  numa só `List<Printable>` e a imprime. Os menus distinguem os tipos num lugar só: quando um produto é
  cadastrado, o tipo digitado escolhe o construtor.
- **Membros estáticos.** `Employee` numera os seus objetos com um contador estático, lido pelo nome da
  classe.
- **Exceções da loja.** Um valor que quebra uma regra de uma classe lança uma exceção não verificada, uma
  subclasse de `InvalidValueException`, que estende `IllegalArgumentException`. Uma operação que não pode
  ser feita com valores válidos lança uma verificada, uma subclasse de `StoreException`, que cada chamada
  precisa capturar ou declarar. Toda conferência vem antes de qualquer mudança, então uma operação que
  falha deixa os objetos como estavam.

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
      class StoreException {
          <<abstract>>
      }
  ```

  | Exceção | Tipo | Lançada por | Quando |
  |---|---|---|---|
  | `InvalidPriceException` | não verificada | os construtores dos produtos e de `Employee` | um preço, um depósito ou um salário é negativo ou não é número |
  | `InvalidQuantityException` | não verificada | os construtores dos produtos, `sell`, `restock`, `priceFor` | um estoque negativo, um volume que não é maior que 0, uma venda ou reposição de menos de uma unidade, o preço de uma quantidade negativa |
  | `InvalidNameException` | não verificada | os construtores de todas as classes, o menu de produtos | um nome, nome fantasia, recheio ou nome de arquivo em branco |
  | `UnknownProductException` | verificada | `Catalog.find` | nenhum produto tem o nome digitado |
  | `DuplicateProductException` | verificada | `Catalog.add` | outro produto já tem o nome |
  | `InsufficientStockException` | verificada | `Product.sell` | o estoque tem menos unidades do que a venda pede |

  A `IOException` ao escrever a tabela de preços e a `InputMismatchException` de uma palavra onde vai um
  número vêm da biblioteca do Java; o menu de produtos e `Input` as capturam.

A explicação completa, com uma comparação entre interfaces e classes abstratas nesta loja, está em
[Classes, herança e polimorfismo](../notes/classes-inheritance-and-polymorphism.pt-BR.md#classes-abstratas-e-interfaces);
as exceções estão em [Exceções e validação de entrada](../notes/exceptions-and-input-validation.pt-BR.md).

## Testes

```sh
./run object-oriented-programming/store-system test
```

- Dez casos gravados, em [tests/Program](tests/Program/), cada um uma sessão digitada nos menus; os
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
  - [PriceListTest.java](tests/PriceListTest.java) salva a tabela de preços numa pasta temporária e a lê de
    volta, e confere que uma pasta que não existe e uma quantidade negativa não criam arquivo.
- A demonstração, que para no primeiro passo cuja saída não tem a linha de que ele trata.
- Uma compilação do código com `javac --release 8`, e a conferência de formatação do código.

## Limitações

- O teor alcoólico fica como o texto digitado, como no exemplo `11,5`, e não é conferido; nem o CPF, os
  telefones e a data de contratação.
- Um número grande demais para um `int` recebe a mensagem de uma palavra que não é número inteiro.
- O fim da entrada, como Ctrl-D num terminal, ainda encerra o programa com uma `NoSuchElementException`.
- Um nome de arquivo sem pasta é salvo na pasta em que o programa roda, que para o `./run` é
  `object-oriented-programming`; o caso gravado e a demonstração escrevem em `build`, que o Git ignora.
- Uma venda cobra o depósito de uma bebida retornável, mas a loja não recebe garrafa de volta.
- Os preços são valores `double`, então os totais carregam o arredondamento das frações binárias; os menus
  imprimem no máximo duas casas decimais.
- Os menus de clientes e de funcionários ficam dentro de `Customer` e de `Employee`, e a empresa não tem
  menu; só a lista de tudo o que há na loja a mostra, e os métodos de `Company` que mostram empresas nunca
  são chamados.
- Cada classe com menu tem o seu próprio `Scanner` sobre o console. Num terminal isso funciona; o comando
  `run`, a demonstração e os testes passam por `TerminalInput` para que funcione também com a entrada vinda
  de um arquivo.
- Um nome com espaços funciona para produtos e clientes, que leem linhas inteiras, mas a busca compara o
  nome inteiro, inclusive maiúsculas e minúsculas.
- A opção do menu de clientes que muda o fiado não fecha a linha com `|`.

## Além do enunciado

- A lista de tudo o que há na loja, por uma chamada sobre `Printable`: a opção 4 do menu principal.
- Uma tabela de preços de todos os produtos para uma quantidade: a opção 6 do menu de produtos, como no
  exemplo acima.
- A regra de cada tipo ao lado do total de uma venda, por exemplo `Total: 4 (3 for the price of 2)`.
- Uma demonstração roteirizada em sete passos, dois deles sobre erros e sobre o arquivo salvo:
  `./run object-oriented-programming/store-system demo`.
- A tabela de preços salva num arquivo: a opção 7 do menu de produtos.
- Um texto sobre exceções verificadas e não verificadas, com a escolha feita para cada exceção da loja, em
  [Exceções e validação de entrada](../notes/exceptions-and-input-validation.pt-BR.md#exceções-verificadas-e-não-verificadas).
- Mensagens que dizem o que fazer em seguida, como `No product is named Corrote. Option 4 lists the products.`
- Uma conferência de que o código compila para o Java 8, no comando de teste.
- Uma comparação entre interfaces e classes abstratas com código da loja, no
  [texto de conceitos](../notes/classes-inheritance-and-polymorphism.pt-BR.md#interfaces-ou-uma-classe-abstrata).

## Referências

Os ISBNs e onde cada entrada foi conferida estão nas
[referências de programação orientada a objetos](../../docs/references/object-oriented-programming.md).

- DEITEL, P. J.; DEITEL, H. M. Java: como programar. 8. ed. Pearson Prentice Hall, 2010.
- HORSTMANN, C. S.; CORNELL, G. Core Java, volume 1: fundamentos. 8. ed. Pearson Education do Brasil, 2010.
- WEISFELD, M. A. The object-oriented thought process. 3. ed. Addison-Wesley, 2009.
- ORACLE. The Java Language Specification, Java SE 25, capítulos 8, 9 e 11, e seção 14.20.
- ORACLE. Java SE 25 & JDK 25 API Specification: `InputMismatchException` e `Files`.
