[English](README.md) · **Português**

# Folha de pagamento e outros exercícios de herança

Uma pasta de exercícios em Java sobre herança e polimorfismo: um usuário que é uma pessoa, uma folha de
pagamento que paga programadores, analistas e gerentes pela sua superclasse abstrata, uma interface para
figuras, duas cópias de uma hierarquia de animais e o operador condicional, em Java e em C.

| | |
|---|---|
| Área | [Programação orientada a objetos](../../README.pt-BR.md) |
| Linguagem e ferramentas | Java 25; JUnit 6 e google-java-format; dois arquivos em C |
| Roda em | `java` |

## O que pede

- Estender uma pessoa num usuário com e-mail e senha, sobrescrever `toString`, comparar idades e conferir
  um acesso.
- Calcular uma folha de pagamento por meio de um `Employee` abstrato: cada tipo de empregado define os seus
  benefícios, e a folha os chama sem saber o tipo.
- Declarar uma interface para figuras com área, implementada por um círculo, um quadrado e um retângulo.
- Montar uma hierarquia de animais com atributos protegidos, e imprimir um camelo, um tubarão e um urso.
- Escolher entre valores com o operador condicional `?:`.

## Conteúdo

| Pasta | Classes principais | O que tem |
|---|---|---|
| [.](./) | `Main`, `Ternary` | `Person` e `User`, que a estende; `Ternary` imprime uma de três palavras para um número abaixo de 4, a partir de 7 ou entre os dois |
| [company](company/) | `Payroll` | o `Employee` abstrato, `Programmer`, `Analyst` e `Manager`, um `Company` que os cadastra, e o menu da folha |
| [shapes](shapes/) | nenhuma | `AreaCalculable` e as figuras que deveriam implementá-la; não compila |
| [actual-assignment](actual-assignment/) | `TestAnimals`, `Program` | `Animal`, `Mammal` e `Fish` com atributos protegidos; `Program` tem um `main` vazio |
| [eclipse-test/animals/src](eclipse-test/animals/src/) | `TestAnimals` | a mesma hierarquia de animais, na organização de um projeto do Eclipse |
| [eclipse-test/hello/src](eclipse-test/hello/src/) | `HelloWorld` | um primeiro programa e uma interface vazia, `HelloScreen` |

[ternary.c](ternary.c) é o `Ternary` em C, e [ternary_2.c](ternary_2.c) imprime `Male`, `Female` ou
`Other` pela primeira letra de uma linha.

## Como rodar

### Em container

Na raiz do repositório (veja o [guia de execução](../../../docs/running.pt-BR.md) para a primeira
configuração):

```sh
./run object-oriented-programming/inheritance/payroll test                  # compila e roda todos os testes
./run object-oriented-programming/inheritance/payroll run company Payroll   # roda um programa
./run object-oriented-programming/inheritance/payroll shell                 # abre um shell na mesma imagem
```

`run` recebe a pasta do programa, quando não é esta, e a sua classe principal: `Main`, `Ternary`,
`company Payroll`, `actual-assignment TestAnimals`, `actual-assignment Program`,
`eclipse-test/animals/src TestAnimals` ou `eclipse-test/hello/src HelloWorld`. No Windows PowerShell, use
`.\run.ps1` com os mesmos argumentos.

Os arquivos em C não são compilados por este trabalho, cuja imagem não tem compilador de C. Com o GCC,
nesta pasta: `gcc -o /tmp/ternary ternary.c && echo 7 | /tmp/ternary`.

### Nativo

Na pasta da área, `object-oriented-programming`, com as ferramentas listadas no
[README dela](../../README.pt-BR.md#scripts-compartilhados):

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | um JDK 25, como o Temurin; os jars do JUnit e do google-java-format | `sh build.sh inheritance/payroll && sh run-main.sh inheritance/payroll company Payroll` |
| macOS | o mesmo, e o GNU coreutils para o `timeout` | o mesmo |
| Windows | WSL, com os requisitos do Linux | o mesmo |

Os comandos nativos foram conferidos no Linux, dentro do container, e não no macOS nem no Windows.

### Exemplo

Um gerente com salário de 1000 e bônus de 200, e depois a saída:

```text
$ printf '3\n1000\n200\n4\n' | ./run object-oriented-programming/inheritance/payroll run company Payroll
1 - Programmer
2 - Analyst
3 - Manager
4 - Exit
Choose the option:
Enter the salary
Enter the bonus: 
Total salary: 1200.0
1 - Programmer
2 - Analyst
3 - Manager
4 - Exit
Choose the option:
```

## Conceitos

- **Herança e `super`.** `User` estende `Person`, e o seu `toString` acrescenta o e-mail ao de `Person`.
- **Polimorfismo.** `Payroll.calculatePayroll(Employee)` chama `defineBenefits` em qualquer tipo de
  empregado que receba; cada subclasse responde com a sua própria regra.
- **Classes abstratas e interfaces.** `Employee` é abstrata, e as figuras prometem implementar
  `AreaCalculable`, o que o compilador confere.
- **Atributos protegidos.** Em `actual-assignment`, os atributos de `Animal` são `protected`, então as
  subclasses os imprimem diretamente.

A explicação completa está em
[Classes, herança e polimorfismo](../../notes/classes-inheritance-and-polymorphism.pt-BR.md), com a folha de
pagamento como exemplo resolvido.

## Testes

```sh
./run object-oriented-programming/inheritance/payroll test
```

- Dez casos gravados, na pasta `tests/<ClassePrincipal>/` de cada programa: `Main`, `Ternary` com um número
  de cada faixa, a folha de pagamento com cada tipo de empregado e com opções inválidas, e as demonstrações
  das duas hierarquias de animais, de `Program` e de `HelloWorld`. Os
  [scripts compartilhados](../../README.pt-BR.md#scripts-compartilhados) explicam como eles rodam.
- Testes unitários: `UserTest` (como um usuário e uma pessoa são impressos, a comparação de idades e a
  conferência de acesso), `PayrollTest` (a chamada polimórfica, os benefícios de cada tipo e o cadastro em
  `Company`) e `AnimalHierarchyTest` em cada cópia dos animais (as patas e os ambientes).
- A conferência de formatação do código.

## Limitações

- `shapes` não compila: `Circle`, `Square` e `Rectangle` não implementam `calculateArea`, e `Test` está
  vazia.
- `Company` guarda dez empregados; o décimo primeiro cadastro encerra a folha com uma
  `ArrayIndexOutOfBoundsException`. O menu não tem opção para listá-los.
- Cada tipo de empregado cria o seu próprio `Scanner` sobre o console para ler a sua resposta; o comando
  `run` e os testes passam por `TerminalInput` para que isso funcione também com a entrada vinda de um
  arquivo.
- O `Program` de `actual-assignment` tem um `main` vazio, e `HelloScreen` é uma interface vazia.
- `actual-assignment` e `eclipse-test/animals/src` guardam duas cópias da mesma hierarquia.
- Os arquivos em C não fazem parte dos testes deste trabalho.
- O e-mail do usuário de exemplo é `[removed]`.
