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
| [exercises/input](exercises/input/) | `Scan`, `Teste1` | leitura de números e texto do console com `Scanner` |
| [exercises/bank-account](exercises/bank-account/) | `Programa` | uma classe com atributos e métodos, `Conta`, usada por um menu |
| [exercises/arrays](exercises/arrays/) | `JArray` | vetores |
| [exercises/students-and-courses](exercises/students-and-courses/) | `Programa` | objetos que guardam outros objetos: alunos e disciplinas |
| [exercises/quadratic-equation](exercises/quadratic-equation/) | `Programa` | uma classe que resolve uma equação do segundo grau; não compila |
| [exercises/review](exercises/review/) | nenhum | duas classes com getters e setters: `Material` e `Tweet` |
| [classes-and-objects](classes-and-objects/) | nenhum | composição: um medicamento com um laboratório e uma data de validade; não compila |
| [store-system](store-system/) | `Programa` | uma loja com bebidas, clientes, empresas e funcionários em listas, com menus |
| [inheritance/zoo](inheritance/zoo/) | `TesteAnimais` | herança: `Animal`, com `Mamifero` e `Peixe`, gerenciados por menus |
| [inheritance/publications](inheritance/publications/) | `Teste` | herança e sobrescrita: uma publicação semanal que muda o cálculo da anuidade |
| [inheritance/payroll](inheritance/payroll/) | `Principal`, `Ternario` | `Usuario` estende `Pessoa` e sobrescreve `toString`; o operador ternário |
| [inheritance/payroll/Empresa](inheritance/payroll/Empresa/) | `FolhaPagamento` | polimorfismo: uma folha de pagamento de programadores, analistas e gerentes vistos como empregados |
| [inheritance/payroll/Interface](inheritance/payroll/Interface/) | nenhum | uma interface para figuras com área; não compila |
| [inheritance/payroll/TrabsonMesmo](inheritance/payroll/TrabsonMesmo/) | `Program`, `TesteAnimais` | outra versão da hierarquia de animais |
| [inheritance/payroll/testeEclipse](inheritance/payroll/testeEclipse/) | `TesteAnimais`, `HelloWorld` | a mesma hierarquia de animais e um primeiro programa, como projetos do Eclipse |

`inheritance/payroll` também tem `Ternario.c` e `Ternario2.c`, o operador ternário em C; eles compilam com o
GCC da imagem `c-cpp`.

## Como rodar

A pasta inteira é um trabalho só. `build.sh` compila cada pasta com `javac` em `build/<pasta>` e confere que
as pastas que não compilam são exatamente as de `known-build-failures.txt`. `run-each.sh` roda cada ponto de
entrada uma vez, com uma entrada pequena que chega à saída, e confere que ele termina.

Em container, na raiz do repositório:

```sh
./run object-oriented-programming test
```

Nativo, nesta pasta, com um JDK instalado:

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | um JDK, por exemplo `openjdk-25-jdk` ou Temurin | `sh build.sh && sh run-each.sh` |
| macOS | um JDK, por exemplo Temurin | `sh build.sh && sh run-each.sh` |
| Windows | WSL com um JDK, ou Git Bash com um JDK no `PATH` | `sh build.sh && sh run-each.sh` |

Um programa à mão: `javac -d build/store-system store-system/*.java && java -cp build/store-system Programa`.

Os comandos nativos foram conferidos no Linux, dentro do container, e não no macOS nem no Windows.

## Limitações

Três pastas não compilam como foram escritas, e estão em `known-build-failures.txt`:

- `classes-and-objects`: `Medicamento.java` tem um `;` sobrando dentro de uma chamada (linha 71).
- `exercises/quadratic-equation`: `Programa.main` não tem tipo de retorno e não é `static`.
- `inheritance/payroll/Interface`: as figuras não implementam o método de `AreaCalculavel`.

Também:

- `exercises/bank-account`: sacar encerra o programa com uma exceção, porque a mensagem usa o formato `%2.f`.
- `run-each.sh` confere que cada programa termina, não o que ele imprime.
- `inheritance/payroll` mistura vários exercícios numa pasta só.
