[English](README.md) · **Português**

# Sistema de loja

Uma pequena loja em Java que vende bebidas, bebidas retornáveis e salgados e guarda os seus clientes e
funcionários, com um menu para cada. Todo produto estende a classe abstrata `Product` e implementa as
interfaces `Priced` e `Printable`, então os menus tratam todos eles pelas mesmas chamadas, e cada classe
responde a essas chamadas do seu jeito: uma chamada dá o preço de três unidades de cada produto, outra
lista tudo o que a loja tem.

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
| [ProductsMenu.java](ProductsMenu.java) | o menu de produtos: cadastrar um produto de qualquer tipo, vender, repor, listar, mostrar um e dar o preço de todos |
| [Table.java](Table.java) | linhas dispostas em colunas da largura da sua célula mais larga, dentro da moldura dos menus |
| [Customer.java](Customer.java) | um cliente e o menu de clientes: cadastrar, listar e mudar o fiado |
| [Employee.java](Employee.java) | um funcionário, com um id de um contador estático, e o menu de funcionários |
| [Company.java](Company.java) | a empresa da loja e métodos para mostrar empresas |
| [demo.sh](demo.sh) | uma sessão roteirizada em cinco passos |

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

A explicação completa, com uma comparação entre interfaces e classes abstratas nesta loja, está em
[Classes, herança e polimorfismo](../notes/classes-inheritance-and-polymorphism.pt-BR.md#classes-abstratas-e-interfaces).

## Testes

```sh
./run object-oriented-programming/store-system test
```

- Sete casos gravados, em [tests/Program](tests/Program/), cada um uma sessão digitada nos menus; os
  [scripts compartilhados](../README.pt-BR.md#scripts-compartilhados) explicam como eles rodam.
  - `drinks`: listar, mostrar, vender, repor e cadastrar bebidas funciona para bebidas que existem e avisa
    quando uma não existe.
  - `kinds`: a mesma quantidade custa o que a regra de cada tipo diz, e um salgado e uma bebida retornável
    cadastrados pelo menu ganham a ficha do seu tipo.
  - `everything`: uma tabela lista os produtos, os clientes, os funcionários e a empresa.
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
- A demonstração, que para no primeiro passo cuja saída não tem a linha de que ele trata.
- Uma compilação do código com `javac --release 8`, e a conferência de formatação do código.

## Limitações

- Os menus leem números com `nextInt` e `nextDouble`; uma resposta que não é número encerra o programa com
  uma `InputMismatchException`. Nada confere preço, estoque ou quantidade negativos.
- Dois produtos podem ter o mesmo nome; os menus acham o primeiro.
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
- Uma demonstração roteirizada em cinco passos: `./run object-oriented-programming/store-system demo`.
- Uma conferência de que o código compila para o Java 8, no comando de teste.
- Uma comparação entre interfaces e classes abstratas com código da loja, no
  [texto de conceitos](../notes/classes-inheritance-and-polymorphism.pt-BR.md#interfaces-ou-uma-classe-abstrata).

## Referências

Os ISBNs e onde cada entrada foi conferida estão nas
[referências de programação orientada a objetos](../../docs/references/object-oriented-programming.md).

- DEITEL, P. J.; DEITEL, H. M. Java: como programar. 8. ed. Pearson Prentice Hall, 2010.
- HORSTMANN, C. S.; CORNELL, G. Core Java, volume 1: fundamentos. 8. ed. Pearson Education do Brasil, 2010.
- WEISFELD, M. A. The object-oriented thought process. 3. ed. Addison-Wesley, 2009.
- ORACLE. The Java Language Specification, Java SE 25, capítulos 8 e 9.
