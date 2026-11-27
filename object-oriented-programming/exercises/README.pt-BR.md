[English](README.md) · **Português**

# Exercícios de console

Seis exercícios curtos em Java: leitura de valores do console, uma conta bancária usada por um menu, um
vetor, alunos matriculados em disciplinas, uma equação do segundo grau e duas classes com getters e setters.
São os primeiros passos da área: uma classe, os seus atributos e métodos, e objetos que guardam outros
objetos.

| | |
|---|---|
| Área | [Programação orientada a objetos](../README.pt-BR.md) |
| Linguagem e ferramentas | Java 25; JUnit 6 e google-java-format |
| Roda em | `java` |

## O que pede

- Ler um inteiro, dois números decimais e uma letra, e imprimi-los de volta; ler uma quantidade e essa
  quantidade de números.
- Modelar uma conta bancária com número, dono e saldo, e um menu que faz saques.
- Ler um vetor de inteiros e somar os seus valores.
- Modelar alunos e disciplinas, matricular um aluno em disciplinas e encerrar uma delas.
- Calcular as raízes de uma equação do segundo grau numa classe própria.
- Escrever classes com atributos privados, construtores, getters e setters: um material em estoque e um
  tweet.

## Conteúdo

| Pasta | Classe principal | O que faz |
|---|---|---|
| [input](input/) | `Scan`, `Test1` | `Scan` lê um inteiro, dois decimais e uma letra; `Test1` lê uma quantidade e essa quantidade de números |
| [bank-account](bank-account/) | `Program` | um `Account` com um menu de saque; a opção de depósito não faz nada |
| [arrays](arrays/) | `JArray` | lê o tamanho de um vetor e os seus valores, e imprime a soma |
| [students-and-courses](students-and-courses/) | `Program` | um `Student` matriculado em três `Course`, um deles encerrado |
| [quadratic-equation](quadratic-equation/) | `Program` | `Bhaskara` calcula as raízes; não compila |
| [review](review/) | nenhuma | `material/Material` e `tweet/Tweet`, sem `main` |

## Como rodar

### Em container

Na raiz do repositório (veja o [guia de execução](../../docs/running.pt-BR.md) para a primeira
configuração):

```sh
./run object-oriented-programming/exercises test                        # compila e roda todos os testes
./run object-oriented-programming/exercises run bank-account Program    # roda um exercício
./run object-oriented-programming/exercises shell                       # abre um shell na mesma imagem
```

`run` recebe a pasta do exercício e a sua classe principal: `input Scan`, `input Test1`, `arrays JArray`,
`bank-account Program` ou `students-and-courses Program`. No Windows PowerShell, use `.\run.ps1` com os
mesmos argumentos.

### Nativo

Na pasta da área, `object-oriented-programming`, com as ferramentas listadas no
[README dela](../README.pt-BR.md#scripts-compartilhados):

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | um JDK 25, como o Temurin; os jars do JUnit e do google-java-format | `sh build.sh exercises && sh run-main.sh exercises bank-account Program` |
| macOS | o mesmo, e o GNU coreutils para o `timeout` | o mesmo |
| Windows | WSL, com os requisitos do Linux | o mesmo |

Os comandos nativos foram conferidos no Linux, dentro do container, e não no macOS nem no Windows.

### Exemplo

```text
$ printf '42\nAda Crosby\n100\n1\n30\n6\n' | ./run object-oriented-programming/exercises run bank-account Program
Enter the account number
Enter your name
Enter your balance
Account number: 42
Name: Ada Crosby
Balance: R$ 100.00
To carry out an operation enter its number:
1 - Withdraw
2 - Deposit
6 - Exit
Enter an amount to withdraw
Withdrawal made.
Balance left: R$ 70.00
To carry out an operation enter its number:
1 - Withdraw
2 - Deposit
6 - Exit
Exiting...
Thank you very much for using our services
```

## Conceitos

- **Classe e objeto.** `Account` declara um número, um dono e um saldo, e `withdraw` muda o saldo da conta
  em que é chamado.
- **Composição.** Um `Student` guarda um vetor de quatro referências a `Course`; encerrar `courses[1]` muda
  o próprio objeto de disciplina que o aluno guarda.
- **Encapsulamento.** `Material` guarda o estoque num atributo privado e só retira quando há o bastante;
  `Tweet` acessa os seus atributos por getters e setters.

A explicação completa está em
[Classes, herança e polimorfismo](../notes/classes-inheritance-and-polymorphism.pt-BR.md).

## Testes

```sh
./run object-oriented-programming/exercises test
```

- Seis casos gravados, na pasta `tests/<ClassePrincipal>/` de cada exercício: `Scan` e `Test1` com uma
  entrada cada, `JArray` com três números, a conta bancária pelo menu e por um saque, e o programa de alunos e
  disciplinas. Os [scripts compartilhados](../README.pt-BR.md#scripts-compartilhados) explicam como eles
  rodam.
- Testes unitários: `AccountTest` saca dentro e acima do saldo, e `StudentTest` matricula um aluno em duas
  disciplinas e encerra uma.
- A conferência de formatação do código.

## Limitações

- `quadratic-equation` não compila: `Program.main` não tem tipo de retorno e não é `static`. Em `Bhaskara`,
  `(-b - delta) / 2 * this.a` divide por 2 e depois multiplica por `a`, e um discriminante negativo dá
  `NaN`. `Program.java` não é reconhecido pelo formatador, então a conferência de formatação o deixa de
  fora.
- `JArray` declara `largest` e `smallest` e tem um segundo laço com o corpo vazio; ele imprime só a soma. Ele
  lê os valores no vetor da última posição para a primeira.
- A opção de depósito da conta bancária não lê nada nem muda nada.
- Um `Student` guarda quatro disciplinas; uma quinta matrícula encerra o programa com uma
  `ArrayIndexOutOfBoundsException`.
- `Material` e `Tweet` não têm `main` nem testes.
- Os programas leem números com `nextInt` e `nextDouble`; uma resposta que não é número os encerra com uma
  `InputMismatchException`.
