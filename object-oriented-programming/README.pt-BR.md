[English](README.md) · **Português**

# Programação orientada a objetos

Programas em Java sobre classes e objetos, encapsulamento, herança, polimorfismo e interfaces, dos
primeiros exercícios de console a um pequeno sistema de loja com menus.

| | |
|---|---|
| Área | Programação orientada a objetos |
| Linguagem e ferramentas | Java (compilado com o JDK da imagem); dois arquivos pequenos em C |
| Roda em | `java` |

## Conteúdo

| Pasta | Ponto de entrada | O que mostra |
|---|---|---|
| [exercises/input](exercises/input/) | `Scan`, `Test1` | leitura de números e texto do console com `Scanner` |
| [exercises/bank-account](exercises/bank-account/) | `Program` | uma classe com atributos e métodos, `Account`, usada por um menu |
| [exercises/arrays](exercises/arrays/) | `JArray` | vetores |
| [exercises/students-and-courses](exercises/students-and-courses/) | `Program` | objetos que guardam outros objetos: alunos e disciplinas |
| [exercises/quadratic-equation](exercises/quadratic-equation/) | `Program` | uma classe que resolve uma equação do segundo grau; não compila |
| [exercises/review](exercises/review/) | nenhum | duas classes com getters e setters: `Material` e `Tweet` |
| [classes-and-objects](classes-and-objects/) | nenhum | composição: um medicamento com um laboratório e uma data de validade; não compila |
| [store-system](store-system/) | `Program` | uma loja com bebidas, clientes, empresas e funcionários em listas, com menus |
| [inheritance/zoo](inheritance/zoo/) | `TestAnimals` | herança: `Animal`, com `Mammal` e `Fish`, gerenciados por menus |
| [inheritance/publications](inheritance/publications/) | `Test` | herança e sobrescrita: uma publicação semanal que muda o cálculo da anuidade |
| [inheritance/payroll](inheritance/payroll/) | `Main`, `Ternary` | `User` estende `Person` e sobrescreve `toString`; o operador ternário |
| [inheritance/payroll/company](inheritance/payroll/company/) | `Payroll` | polimorfismo: uma folha de pagamento de programadores, analistas e gerentes vistos como empregados |
| [inheritance/payroll/shapes](inheritance/payroll/shapes/) | nenhum | uma interface para figuras com área; não compila |
| [inheritance/payroll/actual-assignment](inheritance/payroll/actual-assignment/) | `Program`, `TestAnimals` | outra versão da hierarquia de animais |
| [inheritance/payroll/eclipse-test](inheritance/payroll/eclipse-test/) | `TestAnimals`, `HelloWorld` | a mesma hierarquia de animais e um primeiro programa, como projetos do Eclipse |

`inheritance/payroll` também tem `ternary.c` e `ternary_2.c`, o operador ternário em C; eles compilam com o
GCC da imagem `c-cpp`.

## Como rodar

A pasta inteira é um trabalho só. `build.sh` compila cada pasta com `javac` em `build/<pasta>` e confere que
as pastas que não compilam são exatamente as de `known-build-failures.txt`. `run-tests.sh` roda cada
programa com as entradas da pasta `tests` ao lado dele e compara o que ele imprime com a saída
gravada.

Em container, na raiz do repositório:

```sh
./run object-oriented-programming test
```

Nativo, nesta pasta, com um JDK instalado:

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | um JDK, por exemplo `openjdk-25-jdk` ou Temurin | `sh build.sh && sh run-tests.sh` |
| macOS | um JDK, por exemplo Temurin | `sh build.sh && sh run-tests.sh` |
| Windows | WSL com um JDK, ou Git Bash com um JDK no `PATH` | `sh build.sh && sh run-tests.sh` |

Um programa à mão: `javac -d build/store-system store-system/*.java && java -cp build/store-system Program`.

Os comandos nativos foram conferidos no Linux, dentro do container, e não no macOS nem no Windows.

## Limitações

Três pastas não compilam como foram escritas, e estão em `known-build-failures.txt`:

- `classes-and-objects`: `Medicamento.java` tem um `;` sobrando dentro de uma chamada (linha 71).
- `exercises/quadratic-equation`: `Program.main` não tem tipo de retorno e não é `static`.
- `inheritance/payroll/shapes`: as figuras não implementam o método de `AreaCalculable`.

Também:

- `exercises/bank-account`: sacar encerra o programa com uma exceção, porque a mensagem usa o formato `%2.f`.
- `inheritance/payroll` mistura vários exercícios numa pasta só.
