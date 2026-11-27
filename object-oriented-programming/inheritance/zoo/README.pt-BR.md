[English](README.md) · **Português**

# Zoológico

Um zoológico em Java: animais, mamíferos e peixes guardados em três listas, com menus para acrescentar,
remover e mostrar. `Mammal` e `Fish` estendem `Animal`, definem os atributos que o seu tipo fixa e
sobrescrevem a impressão dos dados.

| | |
|---|---|
| Área | [Programação orientada a objetos](../../README.pt-BR.md) |
| Linguagem e ferramentas | Java 25; JUnit 6 e google-java-format |
| Roda em | `java` |

## O que pede

- Modelar um animal com nome, comprimento, cor, ambiente, velocidade e número de patas, com atributos
  privados, getters e setters.
- Estendê-lo num mamífero, que vive em terra e tem um alimento, e num peixe, que é cinzento, vive no mar,
  não tem patas e tem uma característica.
- Oferecer menus para cadastrar cada tipo, remover um pelo nome e mostrar cada lista ou todas.

## Conteúdo

| Arquivo | O que tem |
|---|---|
| [Animal.java](Animal.java) | o animal, os seus getters e setters e `printData` |
| [Mammal.java](Mammal.java) | o mamífero: ambiente `"Terra"` e um alimento |
| [Fish.java](Fish.java) | o peixe: cor `"Cinzenta"`, ambiente `"Mar"`, sem patas e com uma característica |
| [TestAnimals.java](TestAnimals.java) | as três listas, começando com um camelo, um urso e um tubarão, e os menus |

Os menus de cadastro e de remoção têm uma opção `1945` que encerra o programa na hora.

## Como rodar

### Em container

Na raiz do repositório (veja o [guia de execução](../../../docs/running.pt-BR.md) para a primeira
configuração):

```sh
./run object-oriented-programming/inheritance/zoo test     # compila e roda todos os testes
./run object-oriented-programming/inheritance/zoo run      # roda o zoológico
./run object-oriented-programming/inheritance/zoo shell    # abre um shell na mesma imagem
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos.

### Nativo

Na pasta da área, `object-oriented-programming`, com as ferramentas listadas no
[README dela](../../README.pt-BR.md#scripts-compartilhados):

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | um JDK 25, como o Temurin; os jars do JUnit e do google-java-format | `sh build.sh inheritance/zoo && sh run-main.sh inheritance/zoo TestAnimals` |
| macOS | o mesmo, e o GNU coreutils para o `timeout` | o mesmo |
| Windows | WSL, com os requisitos do Linux | o mesmo |

Os comandos nativos foram conferidos no Linux, dentro do container, e não no macOS nem no Windows.

### Exemplo

Mostrando os peixes, com a sequência que limpa a tela retirada pelo `sed` e as linhas vazias reduzidas pelo
`cat -s`:

```text
$ printf '5\n0\n' | ./run object-oriented-programming/inheritance/zoo run | sed 's/\x1b\[[0-9;]*[A-Za-z]//g' | cat -s
|   OPTIONS MENU|
|   (1) Add an animal to the zoo.|
|   (2) Remove an animal from the Zoo.|
|   (3) Show every registered animal.|
|   (4) Show every registered mammal.|
|   (5) Show every registered fish.|
|   (6) Show every creature registered in the Zoo.|
|   (0) Exit.
->

|   Zoo: 
------------------------------
Animal: Tubarão
Length: 300 cm
Legs: 0
Colour: Cinzenta
Environment: Mar
Speed: 1.5 m/s
Feature: Barbatanas e cauda.
------------------------------
...
|   Exiting...|
```

## Conceitos

- **Herança.** `Mammal` e `Fish` estendem `Animal` e chamam o seu construtor com `super(...)`, passando os
  valores que o seu tipo fixa.
- **Sobrescrita.** Cada subclasse sobrescreve `printData` para acrescentar o seu atributo.
- **Encapsulamento.** Os atributos de `Animal` são privados, e as subclasses os acessam por getters.

A explicação completa está em
[Classes, herança e polimorfismo](../../notes/classes-inheritance-and-polymorphism.pt-BR.md).

## Testes

```sh
./run object-oriented-programming/inheritance/zoo test
```

- Quatro casos gravados, em [tests/TestAnimals](tests/TestAnimals/): mostrar cada lista, cadastrar um animal
  de cada tipo, remover animais que existem e um que não existe, e sair de um menu com `1945`. Os
  [scripts compartilhados](../../README.pt-BR.md#scripts-compartilhados) explicam como eles rodam.
- Testes unitários em [tests/AnimalHierarchyTest.java](tests/AnimalHierarchyTest.java): o que um mamífero e
  um peixe definem ao serem criados.
- A conferência de formatação do código.

## Limitações

- As três listas são separadas: um `Animal` cadastrado pela primeira opção fica na lista de animais mesmo
  que seja um mamífero, e o programa nunca usa uma só lista de `Animal` para todos.
- Os dados de exemplo e os valores que as classes definem, como `"Terra"`, `"Cinzenta"` e `"Mar"`, estão em
  português.
- Os menus leem números com `nextInt` e `nextDouble`; uma resposta que não é número encerra o programa com
  uma `InputMismatchException`.
- A tela é limpa com uma sequência ANSI, que um terminal sem suporte a ANSI imprime como texto.
