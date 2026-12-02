[English](README.md) · **Português**

# Publicações

Publicações mensais e semanais e as suas editoras, em Java, com um menu para cadastrá-las e mostrá-las. Uma
`WeeklyPublication` estende `Publication` e sobrescreve o cálculo da sua anuidade: 52 exemplares e as suas
entregas em vez de 12 exemplares.

| | |
|---|---|
| Área | [Programação orientada a objetos](../../README.pt-BR.md) |
| Linguagem e ferramentas | Java 25; JUnit 6 e google-java-format |
| Roda em | `java` |

## O que pede

- Modelar uma publicação com nome, preço do exemplar, código da editora e uma anuidade de doze exemplares.
- Estendê-la numa publicação semanal com uma taxa de entrega de 5% de cada exemplar e uma anuidade de 52
  exemplares com as suas entregas.
- Modelar uma editora com código, nome e CNPJ.
- Oferecer um menu para cadastrar publicações mensais e semanais e editoras, e para mostrá-las, cada
  publicação com o nome da sua editora.

## Conteúdo

| Arquivo | O que tem |
|---|---|
| [Publication.java](Publication.java) | a publicação mensal, `calculateAnnualFee` e `printData` |
| [WeeklyPublication.java](WeeklyPublication.java) | a publicação semanal, a sua taxa de entrega e os seus próprios `calculateAnnualFee` e `printData` |
| [Publisher.java](Publisher.java) | a editora |
| [Test.java](Test.java) | as listas, começando com duas editoras e quatro publicações, e o menu |

## Como rodar

### Em container

Na raiz do repositório (veja o [guia de execução](../../../docs/running.pt-BR.md) para a primeira
configuração):

```sh
./run object-oriented-programming/inheritance/publications test     # compila e roda todos os testes
./run object-oriented-programming/inheritance/publications run      # roda o menu
./run object-oriented-programming/inheritance/publications shell    # abre um shell na mesma imagem
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos.

### Nativo

Na pasta da área, `object-oriented-programming`, com as ferramentas listadas no
[README dela](../../README.pt-BR.md#scripts-compartilhados):

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | um JDK 25, como o Temurin; os jars do JUnit e do google-java-format | `sh build.sh inheritance/publications && sh run-main.sh inheritance/publications Test` |
| macOS | o mesmo, e o GNU coreutils para o `timeout` | o mesmo |
| Windows | WSL, com os requisitos do Linux | o mesmo |

Os comandos nativos foram conferidos no Linux, dentro do container, e não no macOS nem no Windows.

### Exemplo

Mostrando as editoras, com a sequência que limpa a tela retirada pelo `sed`:

```text
$ printf '7\n0\n' | ./run object-oriented-programming/inheritance/publications run | sed 's/\x1b\[[0-9;]*[A-Za-z]//g'
|OPTIONS MENU|
|   (1) Register a monthly publication.|
|   (2) Register a weekly publication.|
|   (3) Register a publisher.|
|   (4) Show every monthly publication.|
|   (5) Show every weekly publication.|
|   (6) Show every publication.|
|   (7) Show every publisher.|
|   (0) Close.|


|   PUBLISHERS: |
------------------------------
|   Code: 1|
|   Name: Borzz|
|   CNPJ: 11.111.111/1111-11|
------------------------------
|   Code: 2|
|   Name: Brazziliense|
|   CNPJ: 22.222.222/2222-22|
------------------------------
...
|   Closing program...|
```

## Conceitos

- **Sobrescrita.** `WeeklyPublication` sobrescreve `calculateAnnualFee` e `printData`; o menu os chama em
  cada objeto, e a classe do objeto decide qual versão roda. Com um preço de exemplar $p$, a anuidade mensal
  é $`12\,p`$ e a semanal $`52\,(p + 0.05\,p)`$.
- **Encapsulamento.** Os atributos são privados, com getters e setters; a publicação semanal acessa o preço
  da sua superclasse por `getIssuePrice`.

A explicação completa está em
[Classes, herança e polimorfismo](../../notes/classes-inheritance-and-polymorphism.pt-BR.md), com a
anuidade como exemplo resolvido.

## Testes

```sh
./run object-oriented-programming/inheritance/publications test
```

- Dois casos gravados, em [tests/Test](tests/Test/): mostrar cada lista, e cadastrar publicações e editoras,
  com uma editora desconhecida, um cadastro cancelado e um código de editora repetido. Os
  [scripts compartilhados](../../README.pt-BR.md#scripts-compartilhados) explicam como eles rodam.
- Testes unitários em [tests/PublicationTest.java](tests/PublicationTest.java): o código da editora de uma
  publicação e as anuidades de uma publicação mensal e de uma semanal.
- A conferência de formatação do código.

## Limitações

- Uma publicação guarda o código da sua editora, não a editora: o menu encontra o nome procurando na lista
  de editoras a cada vez.
- O construtor de `WeeklyPublication` põe na taxa de entrega o preço do exemplar, e a taxa só fica certa
  depois de `calculateDeliveryFees`, que o menu sempre chama.
- O cadastro de uma editora pede o nome e o CNPJ antes de conferir o código, e os descarta se o código já
  está em uso.
- O menu lê números com `nextInt` e `nextDouble`; uma resposta que não é número encerra o programa com uma
  `InputMismatchException`.
- A tela é limpa com uma sequência ANSI, que um terminal sem suporte a ANSI imprime como texto.
