[English](README.md) · **Português**

# Programação orientada a objetos

Programas em Java sobre classes e objetos, encapsulamento, composição, herança, polimorfismo e interfaces,
dos primeiros exercícios de console a um zoológico, uma folha de pagamento e uma pequena loja com menus.
Cada programa é pequeno o bastante para ser lido de uma vez, e juntos eles mostram as mesmas ideias várias
vezes.

| | |
|---|---|
| Área | Programação orientada a objetos |
| Linguagem e ferramentas | Java 25; google-java-format e JUnit 6; dois arquivos pequenos em C |
| Roda em | `java` |

## O que pede

Um conjunto de exercícios, cada um uma pasta com suas classes e, na maioria, um método `main` que as
experimenta:

- ler valores do console e imprimi-los de volta;
- modelar uma coisa como uma classe com atributos e métodos: uma conta bancária, um material em estoque,
  um tweet;
- montar objetos a partir de outros objetos: um aluno matriculado em disciplinas, um medicamento com o seu
  laboratório;
- montar hierarquias de classes e sobrescrever métodos: animais de um zoológico, publicações mensais e
  semanais, um usuário que é uma pessoa;
- chamar métodos por uma superclasse ou uma interface: uma folha de pagamento sobre tipos de empregados,
  figuras com área;
- guardar listas de objetos atrás de menus: o zoológico, as publicações e uma loja de bebidas, clientes e
  funcionários.

## Conteúdo

| Pasta | Classe principal | O que mostra |
|---|---|---|
| [exercises/input](exercises/input/) | `Scan`, `Test1` | leitura de números e texto do console com `Scanner` |
| [exercises/bank-account](exercises/bank-account/) | `Program` | uma classe com atributos e um método, `Account`, usada por um menu |
| [exercises/arrays](exercises/arrays/) | `JArray` | leitura de um vetor e soma dos seus valores |
| [exercises/students-and-courses](exercises/students-and-courses/) | `Program` | composição: um `Student` guarda os `Course` em que está matriculado |
| [exercises/quadratic-equation](exercises/quadratic-equation/) | `Program` | uma classe que calcula as raízes de uma equação do segundo grau; não compila |
| [exercises/review](exercises/review/) | nenhuma | encapsulamento: `Material` e `Tweet`, com atributos privados, getters e setters |
| [classes-and-objects](classes-and-objects/) | nenhuma | composição: um `Medicine` com um `Laboratory` e uma `Date` de validade; não compila |
| [store-system](store-system/) | `Program` | uma loja de bebidas, clientes e funcionários em listas, com um menu para cada |
| [inheritance/zoo](inheritance/zoo/) | `TestAnimals` | herança: `Mammal` e `Fish` estendem `Animal`, gerenciados por menus |
| [inheritance/publications](inheritance/publications/) | `Test` | sobrescrita: uma `WeeklyPublication` calcula a anuidade do seu jeito |
| [inheritance/payroll](inheritance/payroll/) | `Main`, `Ternary` | `User` estende `Person` e sobrescreve `toString`; o operador condicional |
| [inheritance/payroll/company](inheritance/payroll/company/) | `Payroll` | polimorfismo: uma folha de pagamento sobre um `Employee` abstrato e seus três tipos |
| [inheritance/payroll/shapes](inheritance/payroll/shapes/) | nenhuma | uma interface para figuras com área; não compila |
| [inheritance/payroll/actual-assignment](inheritance/payroll/actual-assignment/) | `TestAnimals`, `Program` | outra versão da hierarquia de animais, com atributos protegidos |
| [inheritance/payroll/eclipse-test](inheritance/payroll/eclipse-test/) | `TestAnimals`, `HelloWorld` | a mesma hierarquia de animais e um primeiro programa, na organização de projetos do Eclipse |

`inheritance/payroll` também tem `ternary.c` e `ternary_2.c`, o operador condicional em C. Eles não fazem
parte dos testes deste trabalho; compilam com o GCC da imagem `c-cpp`.

## Como rodar

### Em container

A pasta inteira é um trabalho só. Na raiz do repositório (veja o
[guia de execução](../docs/running.pt-BR.md) para a primeira configuração):

```sh
./run object-oriented-programming test     # compila e roda todos os testes
./run object-oriented-programming shell    # abre um shell na imagem java
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos.

`build.sh` compila cada pasta com `javac -Xlint:all -Werror` em `build/<pasta>` e confere que as pastas que
não compilam são exatamente as de `known-build-failures.txt`. Um programa à mão, no shell da imagem:

```sh
sh build.sh && java -cp build/store-system Program
```

### Nativo

Nesta pasta, com um JDK 25, o jar do JUnit Platform Console Standalone e o google-java-format, nas versões
da [imagem java](../containers/README.pt-BR.md):

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | um JDK, por exemplo Temurin 25; os dois jars | `sh build.sh && sh run-tests.sh && JUNIT_JAR=<jar> sh run-unit-tests.sh` |
| macOS | um JDK, por exemplo Temurin 25; os dois jars; GNU coreutils, para o `timeout` | o mesmo |
| Windows | WSL com os requisitos do Linux | o mesmo |

`check-format.sh` chama o comando `google-java-format`; a imagem java o oferece como um pequeno script que
roda o jar. Os comandos nativos foram conferidos no Linux, dentro do container, e não no macOS nem no
Windows.

### Exemplo

```text
$ sh build.sh > /dev/null && java -cp build/inheritance/payroll Main
Age: 15 Name: Priscila
Age: 18 Name: Pedro Email: [removed]
Pedro is older!
Access granted!
```

## Conceitos

- **Classe e objeto.** Uma classe declara atributos e métodos; cada objeto criado com `new` tem os seus
  próprios atributos. `Account` tem um saldo, e `withdraw` muda o saldo da conta em que é chamado.
- **Encapsulamento.** Atributos privados acessados por getters e setters deixam a classe decidir como os
  seus dados mudam: `Material` só retira do estoque quando há o bastante.
- **Composição.** Um objeto pode guardar outros objetos: um `Student` guarda um vetor de `Course`, e
  encerrar uma disciplina muda o objeto que o aluno guarda.
- **Herança e sobrescrita.** Uma subclasse reaproveita os atributos e métodos da superclasse e pode
  substituir um método: `WeeklyPublication` sobrescreve `calculateAnnualFee`, e `User` sobrescreve
  `toString` e chama o de `Person` com `super`.
- **Polimorfismo.** Uma variável do tipo da superclasse pode guardar um objeto de qualquer subclasse, e a
  chamada roda o método da classe do próprio objeto: `Payroll.calculatePayroll(Employee)` obtém os
  benefícios de um programador, de um analista ou de um gerente sem saber qual deles recebeu.
- **Classes abstratas e interfaces.** `Employee` é abstrata e deixa `defineBenefits` para as subclasses;
  `AreaCalculable` é uma interface que cada figura deveria implementar.
- **Membros estáticos.** Um atributo estático pertence à classe: o `Employee` da loja numera os seus objetos
  com um contador estático.

A explicação completa está em
[Classes, herança e polimorfismo](notes/classes-inheritance-and-polymorphism.pt-BR.md).

## Testes

```sh
./run object-oriented-programming test
```

O teste do trabalho roda três scripts depois da compilação:

- [run-tests.sh](run-tests.sh) roda cada programa com as entradas gravadas ao lado dele e compara o que ele
  imprime com a saída gravada: `store-system/tests/Program/drinks.in` é uma entrada da classe principal
  `Program` de `store-system`, e `drinks.expected` o que ela imprime. São 27 casos, que passam pelos menus
  de todos os programas que compilam. Uma falha mostra o caso e as primeiras linhas da diferença.
  - Os programas rodam por meio de [test-support/TerminalInput.java](test-support/TerminalInput.java), que
    entrega a entrada uma linha por vez, como um terminal. Vários programas leem o console por mais de um
    `Scanner`; a partir de um arquivo, o primeiro leria todas as linhas.
  - Eles rodam com a localidade em inglês, então os números são lidos e impressos com ponto decimal.
  - A saída é comparada sem a sequência de escape que limpa a tela. Um programa que para com uma exceção deixa
    `[exit status N]` como última linha.
  - `sh run-tests.sh --record`, depois de `sh build.sh`, grava os arquivos `.expected` a partir dos
    programas.
- [run-unit-tests.sh](run-unit-tests.sh) compila os testes JUnit da pasta `tests` de cada pasta de
  programa e os roda com o lançador de console do JUnit: 25 testes em nove pastas, sobre o comportamento que
  cada `main` demonstra (saques, matrículas, conferência de acesso, a folha de pagamento, as anuidades, as
  patas e os ambientes dos animais, o estoque, os ids e os clientes da loja).
- [check-format.sh](check-format.sh) confere que todo código Java está formatado pelo
  `google-java-format --aosp`, e `sh check-format.sh --fix` os formata.

## Limitações

- Três pastas não compilam como foram escritas, e estão em `known-build-failures.txt`:
  - `classes-and-objects`: `Medicine.java` tem um `;` sobrando dentro de uma chamada (linha 71); os
    construtores e métodos são privados, e `Date` é criada com textos enquanto o construtor recebe números.
  - `exercises/quadratic-equation`: `Program.main` não tem tipo de retorno e não é `static`. Em
    `Bhaskara`, `(-b - delta) / 2 * this.a` divide por 2 e depois multiplica por `a`, e um discriminante
    negativo dá `NaN`.
  - `inheritance/payroll/shapes`: as figuras não implementam o método de `AreaCalculable`, e `Test` está
    vazia.

  `Medicine.java` e `quadratic-equation/Program.java` não são reconhecidos pelo formatador, então a
  conferência de formatação os deixa de fora.
- Os programas que leem por vários `Scanner` funcionam num terminal, mas não com a entrada redirecionada de
  um arquivo (`java Program < entrada`): o primeiro scanner lê adiante e os outros não encontram nada. Os
  testes passam por `TerminalInput` por isso.
- Os menus leem números com `nextInt`; uma resposta que não é número encerra o programa com uma
  `InputMismatchException`.
- O `Company` da folha de pagamento guarda dez empregados; o décimo primeiro cadastro encerra o programa
  com uma `ArrayIndexOutOfBoundsException`. Um `Student` guarda quatro disciplinas do mesmo jeito.
- `JArray` declara `largest` e `smallest` e tem um segundo laço com o corpo vazio; ele imprime só a soma.
- Na loja, a empresa `bodega` é criada, mas nenhum menu a usa, e a opção que muda a confiabilidade de um
  cliente não fecha a linha com `|`.
- O zoológico e as publicações limpam a tela com uma sequência ANSI, que um terminal sem suporte a ANSI
  imprime como texto.
- As mensagens estão em inglês; os dados de exemplo, como os nomes de animais, cores e ambientes
  (`Amarelo`, `Terra`, `Mar`), ficam em português.
- `inheritance/payroll` mistura vários exercícios numa pasta só, e `actual-assignment` e
  `eclipse-test/animals` guardam duas cópias da mesma hierarquia.
