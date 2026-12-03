[English](classes-inheritance-and-polymorphism.md) · **Português**

# Classes, herança e polimorfismo

A programação orientada a objetos junta os dados ao código que os muda. Uma classe descreve um tipo de
coisa, os seus objetos são as coisas, e as classes podem ser construídas umas sobre as outras, de modo que
o código escrito para um tipo geral também funcione para cada tipo mais específico. Este texto acompanha
essas ideias pelos programas em Java desta área.

**Antes de ler:** variáveis, métodos, condicionais e laços em Java ou em C.
**Neste repositório:** os trabalhos de [programação orientada a objetos](../README.pt-BR.md): a conta
bancária, os alunos e disciplinas, o zoológico, as publicações, a folha de pagamento e a loja.

## Classes e objetos

Uma classe declara atributos, os dados que cada objeto guarda, e métodos, as operações sobre esses dados.
`new` cria um objeto da classe com a sua própria cópia de cada atributo, e um método chamado num objeto lê e
muda os atributos desse objeto, que o método chama de `this`.

### Exemplo resolvido

`Account`, em `exercises/bank-account`, tem um número, um dono e um saldo, e um método que retira
dinheiro:

```java
public boolean withdraw(double amount) {
    if (amount <= this.balance) {
        this.balance -= amount;
        ...
        return true;
    }
    ...
    return false;
}
```

Duas contas criadas com `new Account()` têm dois saldos. Com 100 na primeira e 50 na segunda,
`first.withdraw(30)` deixa 70 na primeira e não mexe na segunda; `second.withdraw(80)` devolve `false` e
deixa 50, porque a condição falha.

```mermaid
classDiagram
    class Account {
        int number
        String owner
        double balance
        withdraw(double amount) boolean
    }
```

## Encapsulamento

Um atributo declarado `private` só pode ser lido e mudado pelos métodos da sua própria classe. As outras
classes passam por métodos, getters e setters ou operações com regras, então a classe decide quais mudanças
são permitidas.

### Exemplo resolvido

`Material`, em `exercises/review`, guarda o estoque num atributo privado. Outra classe não consegue gravar
um estoque negativo; ela chama `takeOut`, que confere o pedido:

| Chamada | Estoque antes | O que acontece | Estoque depois |
|---|---|---|---|
| `takeOut(4)` | 10 | imprime "Taken out" | 6 |
| `takeOut(9)` | 6 | imprime "Not enough in stock!!" e o estoque | 6 |
| `takeOut(-1)` | 6 | imprime "Invalid quantity requested to take out!!!" | 6 |
| `restock(5)` | 6 | imprime o novo estoque | 11 |

## Composição

Um objeto pode guardar referências a outros objetos nos seus atributos. O objeto de fora não copia os de
dentro: ele guarda os mesmos objetos que recebeu.

### Exemplo resolvido

O `main` de `exercises/students-and-courses` matricula um aluno em três disciplinas e depois encerra a
segunda disciplina por meio do aluno:

```java
student.enrol(new Course(11, "Algoritmos e Programação", 4, true));
student.enrol(new Course(13, "Programação I", 4, false));
student.enrol(new Course(14, "Programação II", 4, false));
student.courses[1].close();
```

```mermaid
classDiagram
    Student o-- "0..4" Course : courses
    class Student {
        int enrolmentNumber
        String name
        Course[] courses
        int courseCount
        enrol(Course d)
        listCourses()
    }
    class Course {
        int code
        String name
        int credits
        boolean completed
        close()
    }
```

`courses[1]` é o próprio objeto criado para a disciplina 13, então depois de `close()` a lista impressa por
`listCourses` mostra essa disciplina como concluída. O vetor tem quatro posições, e `courseCount` diz
quantas estão em uso.

## Herança e sobrescrita

Uma classe pode estender outra. A subclasse tem todos os atributos e métodos da superclasse e acrescenta os
seus; o seu construtor chama o construtor da superclasse com `super(...)` antes de qualquer outra coisa.
Uma subclasse também pode sobrescrever um método, declarando um com o mesmo nome e os mesmos parâmetros, e
então os seus objetos respondem a essa chamada com o código novo. `@Override` pede ao compilador que
confira se um método da superclasse está mesmo sendo substituído.

```mermaid
classDiagram
    Animal <|-- Mammal
    Animal <|-- Fish
    class Animal {
        -String name
        -int length
        -String colour
        -String environment
        -double speed
        -int legs
        +printData()
    }
    class Mammal {
        -String food
        +printData()
    }
    class Fish {
        -String feature
        +printData()
    }
```

No zoológico, `Mammal` passa `"Terra"` como ambiente ao construtor de `Animal`, e `Fish` passa a cor
`"Cinzenta"`, o ambiente `"Mar"` e zero patas; cada um sobrescreve `printData` para acrescentar o seu
atributo.

### Exemplo resolvido: a anuidade

Em `inheritance/publications`, uma `Publication` mensal com preço de exemplar $p$ custa doze exemplares por
ano, e uma `WeeklyPublication` sobrescreve `calculateAnnualFee` para cobrar 52 exemplares mais uma taxa de
entrega de 5% de cada exemplar:

```math
F_{\text{mensal}} = 12\,p \qquad F_{\text{semanal}} = 52\,(p + 0.05\,p) = 54.6\,p
```

| Publicação | Tipo | $p$ | Taxa por entrega | Anuidade |
|---|---|---|---|---|
| Analitica do zentido | mensal | 15.32 | nenhuma | $12 \times 15.32 = 183.84$ |
| Engenharia da Engenharia | semanal | 1000.32 | 50.016 | $52 \times 1050.336 = 54617.47$ |

O menu das publicações chama `calculateAnnualFee` em cada objeto, e a classe do próprio objeto decide qual
fórmula roda.

`User`, em `inheritance/payroll`, sobrescreve `toString` e reaproveita o de `Person` com `super`:

```java
@Override
public String toString() {
    return super.toString() + " Email: " + this.email;
}
```

## Polimorfismo

Uma variável cujo tipo é uma superclasse pode guardar um objeto de qualquer das suas subclasses. Uma
chamada por essa variável roda o método da classe do objeto, escolhido enquanto o programa roda: é o
despacho dinâmico. O código escrito para a superclasse passa a funcionar para cada subclasse, inclusive as
escritas depois.

### Exemplo resolvido: a folha de pagamento

`Employee`, em `inheritance/payroll/company`, é abstrata: define o salário e deixa os benefícios para as
subclasses. `Payroll.calculatePayroll` só conhece empregados:

```java
public double calculatePayroll(Employee emp) {
    double total = 0.0;
    total = emp.defineSalary();
    total = emp.defineBenefits(total); // polymorphic call
    return total;
}
```

```mermaid
classDiagram
    Employee <|-- Programmer
    Employee <|-- Analyst
    Employee <|-- Manager
    class Employee {
        <<abstract>>
        +defineSalary() double
        +defineBenefits(double total)* double
    }
    class Programmer {
        +defineBenefits(double total) double
    }
    class Analyst {
        +defineBenefits(double total) double
    }
    class Manager {
        +defineBenefits(double total) double
    }
```

Com um salário de 1000 digitado a cada vez, a mesma chamada dá três totais:

| Objeto em `emp` | Segunda resposta digitada | `defineBenefits` calcula | Total |
|---|---|---|---|
| `Programmer` | produtividade 10 | $1000 + 1000 \times 10 / 100$ | 1100.0 |
| `Analyst` | 500 economizados no projeto | $1000 + 0.10 \times 500$ | 1050.0 |
| `Manager` | bônus 200 | $1000 + 200$ | 1200.0 |

O `main` guarda cada objeto novo numa variável do tipo `Employee` (um upcast), e `Company` os guarda num
`Employee[]`; nenhum dos dois precisa conhecer as três subclasses.

## Classes abstratas e interfaces

Uma classe abstrata não pode ser instanciada, e os seus métodos abstratos não têm corpo: cada subclasse
concreta precisa dar um. Uma interface vai além: ela só lista métodos, e uma classe que a implementa
(`implements`) promete dar um corpo a cada um. O compilador cobra essa promessa das classes.

`inheritance/payroll/shapes` mostra a promessa sendo conferida. `AreaCalculable` declara
`double calculateArea()`, e `Circle`, `Square` e `Rectangle` declaram que a implementam sem dar o método,
então a pasta não compila:

```text
Circle is not abstract and does not override abstract method calculateArea() in AreaCalculable
```

Um quadrado que cumprisse a promessa ficaria assim (este código não está no repositório):

```java
class Square implements AreaCalculable {
    float sides;

    public double calculateArea() {
        return sides * sides;
    }
}
```

### Exemplo resolvido: a loja

O [sistema de loja](../store-system/README.pt-BR.md) usa as duas. `Product` é abstrata: guarda o nome, o
preço unitário e o estoque que todo produto tem, vende e repõe, e deixa `kind` e `details` sem corpo.
`Priced` é uma interface cujo `priceFor` tem um *método default*, um corpo escrito na interface (Java 8 em
diante):

```java
interface Priced {
    Money unitPrice();

    default Money priceFor(int quantity) {
        return unitPrice().times(quantity);
    }
    ...
}

abstract class Product implements Priced, Printable {
    ...
    public Money sell(int amount) {
        stock -= amount;
        return priceFor(amount); // which priceFor? the one of the object's class
    }
}
```

`Drink` fica com o default, `ReturnableDrink` soma um depósito a cada garrafa e chama por `super` o corpo
que sobrescreve, e `Snack` dá de graça um salgado a cada três:

```java
class ReturnableDrink extends Drink {
    @Override
    public Money priceFor(int quantity) {
        return super.priceFor(quantity).plus(depositFor(quantity));
    }
}

class Snack extends Product {
    @Override
    public Money priceFor(int quantity) {
        return unitPrice().times(quantity - quantity / 3);
    }
}
```

Quando alguém compra três unidades num dia de preços normais, `Store` chama `sell` numa variável do tipo `Product`. `sell` é
escrito uma vez, em `Product`, mas a sua chamada a `priceFor` é resolvida em tempo de execução pela classe
do objeto, um mecanismo chamado *despacho dinâmico*:

```mermaid
sequenceDiagram
    participant M as Store
    participant P as Product (um Snack)
    M->>P: sell(3)
    Note over P: stock -= 3
    P->>P: priceFor(3), procurado a partir de Snack para cima
    Note over P: Snack.priceFor: 2 × (3 − 3 / 3) = 4
    P-->>M: 4
```

Para três unidades, com um preço unitário $p$ e um depósito $d$:

| Classe do objeto | Corpo que roda | Produto | `priceFor(3)` |
|---|---|---|---|
| `Drink` | o default de `Priced`: $p \cdot q$ | Corote, $p = 1.5$ | 4.5 |
| `ReturnableDrink` | o seu: $(p + d) \cdot q$ | Litrão Estupidamente Gelado, $p = 8.9$, $d = 1.5$ | 31.2 |
| `Snack` | o seu: $p \cdot (q - \lfloor q / 3 \rfloor)$ | Pastel de Vento, $p = 2$ | 4 |

`Printable` funciona do mesmo jeito entre classes que não têm pai em comum: `Product`, `Customer`,
`Employee` e `Company` implementam `kind`, `name` e `summary`, então uma `List<Printable>` guarda as quatro,
e `Printable.table` imprime uma linha para cada uma sem saber de que classe ela é.

### Chamadas polimórficas no lugar de testes de tipo

Sem os métodos sobrescritos, o cálculo do preço teria de perguntar a cada objeto o que ele é (este código
não está no repositório):

```java
Money total;
if (product instanceof ReturnableDrink) {
    ReturnableDrink returnable = (ReturnableDrink) product;
    total = returnable.unitPrice().plus(returnable.deposit()).times(quantity);
} else if (product instanceof Snack) {
    total = product.unitPrice().times(quantity - quantity / 3);
} else {
    total = product.unitPrice().times(quantity);
}
```

A ordem dos testes importa (`ReturnableDrink` também é um `Drink`), a cadeia se repete onde quer que um
preço seja preciso, e um tipo novo de produto obriga a achar todas as cadeias. Com
`product.priceFor(quantity)`, a regra mora na classe do produto, e um tipo novo é uma classe nova. A loja
ainda escolhe pelo tipo num lugar, `ProductFactory`, onde o tipo digitado no menu ou lido de um arquivo escolhe o
construtor: um objeto precisa existir antes de responder a uma chamada. O texto
[Padrões de projeto](design-patterns.pt-BR.md#factory-method) acompanha essa escolha, e os
[preços do dia](design-patterns.pt-BR.md#strategy), que nenhuma classe de produto poderia mudar.

### Interfaces ou uma classe abstrata

| | Classe abstrata (`Product`) | Interface (`Priced`, `Printable`) |
|---|---|---|
| Estado | tem atributos: `name`, `price`, `stock` | nenhum atributo de instância, só constantes |
| Construtor | sim; `Drink` chama `super(name, price, stock)` | nenhum |
| Corpos | métodos concretos e abstratos | métodos abstratos; métodos default e estáticos desde o Java 8 |
| Quantas por classe | uma: `ReturnableDrink` estende só `Drink` | várias: `Product` implementa `Priced` e `Printable` |
| Quem pode usar | subclasses, que passam a ser um tipo dela | qualquer classe, estenda o que estender: `Customer` e `Company` implementam `Printable` |

Uma regra prática tirada da loja: o que os produtos *são* e *têm* foi para a classe abstrata, e o que
várias classes sem relação *sabem fazer* foi para interfaces. Um cliente não é um produto, mas pode ser
impresso na mesma tabela.

## Membros estáticos

Um atributo declarado `static` pertence à classe, e não a cada objeto: há uma cópia só, compartilhada por
todos os objetos. O `Employee` da loja numera os seus objetos com um:

```java
public static int employeeIdSequence = 0;
...
this.employeeId = Require.atLeast("id of an employee", 0, employeeId);
Employee.employeeIdSequence = Math.max(Employee.employeeIdSequence, employeeId + 1);
```

Um funcionário novo pega o valor do contador como id, e um lido de um arquivo já tem o seu; os dois deixam o
contador depois do maior id até então. Os três funcionários de exemplo recebem os ids 0, 1 e 2, e o
contratado pelo menu recebe 3. Ler o atributo como `this.employeeIdSequence` também funciona, mas esconde
que ele é compartilhado; o `javac -Xlint` avisa sobre isso.

## Erros comuns

Todos estes estavam nos programas desta área. Os cinco primeiros foram corrigidos e são cobertos por
testes; o último está descrito nas limitações dos trabalhos que o têm.

- **Um setter que grava outro atributo.** `setPublisherCode(double annualFee)` guardava o argumento na
  anuidade, então toda publicação tinha código de editora 0. O parâmetro e o atributo de um setter devem ter
  o mesmo nome e o mesmo tipo.
- **Uma variável local que falta.** `addCustomer` lia o telefone novo em `customerPhone` sem declará-la, e
  o Java usava o atributo do objeto cujo método estava rodando: o primeiro cliente ficava com o telefone do
  novo.
- **Um construtor que ignora o parâmetro.** Um construtor de `Animal` punha quatro patas fosse qual fosse o
  valor recebido, então um peixe tinha quatro patas.
- **`nextInt` seguido de `nextLine`.** `nextInt` deixa o fim da linha no scanner, e o `nextLine` seguinte
  devolve esse resto vazio em vez da linha que o usuário digita em seguida: as publicações perdiam o nome
  de toda publicação depois da primeira.
- **Um formato sem dígito de precisão.** `"%2.f"` não é um formato válido, e o `printf` encerra o programa
  com uma exceção; duas casas decimais são `"%.2f"`.
- **Vários objetos `Scanner` sobre `System.in`.** Cada scanner lê adiante para o seu próprio buffer. Num
  terminal, uma leitura devolve uma linha, então funciona; com a entrada num arquivo, o primeiro scanner
  leva tudo.

## Teste-se

1. No exemplo dos alunos e disciplinas, por que encerrar `student.courses[1]` muda o que `listCourses`
   imprime, se `close()` não foi chamado num atributo de `Student`?
2. Uma `WeeklyPublication` custa 2 por exemplar. Que anuidade ela paga, e quanto disso é entrega? Confira
   cadastrando-a pelo menu de `inheritance/publications`.
3. Acrescente de cabeça um quarto tipo de empregado à folha de pagamento: que métodos ele precisa ter, e
   que linha de `calculatePayroll` muda?
4. Dê um raio a `Circle`, e um método `calculateArea` a `Circle`, `Square` e `Rectangle`. Quando a pasta
   compilar, o `build.sh` a aponta como mudada até `inheritance/payroll/shapes` sair de
   `known-build-failures.txt`.
5. O zoológico guarda animais, mamíferos e peixes em três listas. Qual `printData` rodaria para cada objeto
   se todos estivessem numa só `ArrayList<Animal>`?
6. Quanto custa uma `ReturnableDrink` com preço unitário 3.25 e depósito 0.5 por quatro garrafas, e quais
   corpos de `priceFor` rodam para calcular isso? Confira cadastrando uma no menu de produtos da loja e
   dando o preço de quatro de cada produto com a opção 6.
7. Acrescente de cabeça à loja um tipo de produto vendido por peso. Que classe você escreve, que métodos
   ela precisa ter, e que linhas de `ProductFactory` mudam?

## Referências

Os ISBNs e onde cada entrada foi conferida estão nas
[referências de programação orientada a objetos](../../docs/references/object-oriented-programming.md).

- DEITEL, P. J.; DEITEL, H. M. Java: como programar. 8. ed. Pearson Prentice Hall, 2010. Para classes,
  herança, polimorfismo e interfaces, com `Scanner`, `printf` e `ArrayList`.
- HORSTMANN, C. S.; CORNELL, G. Core Java, volume 1: fundamentos. 8. ed. Pearson Education do Brasil, 2010.
  Os mesmos temas, para quem já programa.
- SANTOS, R. Introdução à programação orientada a objetos usando Java. Elsevier, 2003. Classes, objetos,
  composição e herança, num livro escrito em português.
- BORATTI, I. C. Programação orientada a objetos em Java. Visual Books, 2007. Os mesmos temas, também em
  português.
- WEISFELD, M. A. The object-oriented thought process. 3. ed. Addison-Wesley, 2009. As ideias sem uma
  linguagem: composição contra herança, classes abstratas e interfaces.
- ORACLE. The Java Language Specification, Java SE 25, capítulos 8 e 9, e as páginas da API do Java SE 25
  de `Scanner`, `Formatter` e `ArrayList`.
