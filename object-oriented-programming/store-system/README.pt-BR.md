[English](README.md) · **Português**

# Sistema de loja

Uma pequena loja em Java, com bebidas, clientes e funcionários guardados em listas e um menu para cada:
cadastrar, vender e repor bebidas, cadastrar clientes e mudar se podem comprar fiado, e contratar
funcionários. Ela junta classes, listas de objetos e menus que chamam métodos sobre eles.

| | |
|---|---|
| Área | [Programação orientada a objetos](../README.pt-BR.md) |
| Linguagem e ferramentas | Java 25; JUnit 6 e google-java-format |
| Roda em | `java` |

## O que pede

- Modelar bebidas, clientes, funcionários e a empresa de uma loja, cada um numa classe com os seus
  atributos e um `toString`.
- Guardar as bebidas, os clientes e os funcionários em listas, começando com dados de exemplo.
- Oferecer um menu principal e um menu para cada lista: cadastrar, listar e buscar bebidas, vendê-las e
  repô-las; cadastrar e listar clientes e mudar o fiado deles; contratar e listar funcionários.

## Conteúdo

| Arquivo | O que tem |
|---|---|
| [Program.java](Program.java) | os dados de exemplo e o menu principal |
| [Drink.java](Drink.java) | uma bebida e o menu de bebidas: cadastrar, vender, repor, listar e mostrar uma |
| [Customer.java](Customer.java) | um cliente e o menu de clientes: cadastrar, listar e mudar o fiado |
| [Employee.java](Employee.java) | um funcionário, com um id de um contador estático, e o menu de funcionários |
| [Company.java](Company.java) | a empresa da loja e métodos para mostrar empresas |

Cada menu tem uma opção `1938` que encerra o programa na hora.

## Como rodar

### Em container

Na raiz do repositório (veja o [guia de execução](../../docs/running.pt-BR.md) para a primeira
configuração):

```sh
./run object-oriented-programming/store-system test     # compila e roda todos os testes
./run object-oriented-programming/store-system run      # roda a loja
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

Os comandos nativos foram conferidos no Linux, dentro do container, e não no macOS nem no Windows.

### Exemplo

Mostrando uma bebida, com as linhas vazias dos menus reduzidas pelo `cat -s`:

```text
$ printf '1\n5\nCorote\n0\n0\n' | ./run object-oriented-programming/store-system run | cat -s
|   Main menu|
|   1) Drinks menu.|
|   2) Customers menu.|
|   3) Employees menu.|
|   0) Exit|

|   Drinks menu|
|   1) Register a new drink.|
|   2) Sell a drink.|
|   3) Restock a drink.|
|   4) See the data of every registered drink.|
|   5) See the data of one drink.|
|   0) Back to the main menu.|
|   1938) Close Program|

|   Enter the name of the drink whose data you want to see: |

|   Data of drink |
|   Name: Corote|
|   Alcohol content: 100%|
|   Quantity: 500.0ml|
|   Price: 1.5|
|   Quantity in stock: 150|
...
|   Exiting...|
```

## Conceitos

- **Classes e listas de objetos.** `Program` guarda um `ArrayList` de cada classe, e os menus buscam neles
  pelo nome com `equals`.
- **`toString`.** Cada classe transforma o seu objeto no texto que os menus imprimem.
- **Membros estáticos.** `Employee` numera os seus objetos com um contador estático, lido pelo nome da
  classe.

A explicação completa está em
[Classes, herança e polimorfismo](../notes/classes-inheritance-and-polymorphism.pt-BR.md).

## Testes

```sh
./run object-oriented-programming/store-system test
```

- Cinco casos gravados, em [tests/Program](tests/Program/): o menu de bebidas (listar, mostrar, vender, repor
  e cadastrar, com bebidas que existem e uma que não existe), o menu de clientes (cadastrar, listar e mudar o
  fiado), o menu de funcionários (contratar e listar), uma opção inválida e a saída de um menu com `1938`. Os
  [scripts compartilhados](../README.pt-BR.md#scripts-compartilhados) explicam como eles rodam.
- Testes unitários em [tests/StoreTest.java](tests/StoreTest.java): a conferência de estoque de uma bebida,
  ids de funcionários consecutivos, o fiado mostrado para um cliente e um cliente novo que deixa os outros
  como estavam.
- A conferência de formatação do código.

## Limitações

- A empresa `bodega` é criada com os dados de exemplo, mas nenhum menu a usa, e os métodos de `Company` que
  mostram empresas nunca são chamados.
- Cada classe tem o seu próprio `Scanner` sobre o console. Num terminal isso funciona; o comando `run` e os
  testes passam por `TerminalInput` para que funcione também com a entrada vinda de um arquivo.
- Os menus leem números com `nextInt` e `nextDouble`; uma resposta que não é número encerra o programa com
  uma `InputMismatchException`.
- Um nome com espaços funciona para bebidas e clientes, que leem linhas inteiras, mas a busca compara o nome
  inteiro, inclusive maiúsculas e minúsculas.
- A opção do menu de clientes que muda o fiado não fecha a linha com `|`.
