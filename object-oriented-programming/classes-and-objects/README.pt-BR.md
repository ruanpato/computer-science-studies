[English](README.md) · **Português**

# Classes e objetos: uma farmácia

Três classes Java para uma farmácia: um `Medicine` que guarda o seu `Laboratory` e a sua `Date` de
validade, vende com ou sem receita e tem o preço reajustado. O trabalho mostra composição e membros
privados, e não compila como foi escrito; este README diz por quê.

| | |
|---|---|
| Área | [Programação orientada a objetos](../README.pt-BR.md) |
| Linguagem e ferramentas | Java 25; google-java-format |
| Roda em | `java` |

## O que pede

- Modelar um laboratório com um código tirado de uma sequência, os seus nomes, números de registro,
  endereço e telefone.
- Modelar uma data de validade.
- Modelar um medicamento com um código de uma sequência, um nome, um preço de venda, um laboratório, uma
  data de validade, se exige receita e o seu estoque, com métodos para reajustar o preço, vender, comprar e
  mostrar os seus dados.

## Conteúdo

| Arquivo | O que tem |
|---|---|
| [Medicine.java](Medicine.java) | o medicamento, o seu construtor e os métodos `adjustMedicineSalePrice`, `sellMedicine`, `buyMedicine` e `showMedicineData` |
| [Laboratory.java](Laboratory.java) | o laboratório e `showLaboratory` |
| [Date.java](Date.java) | a data de validade e `showDate` |

Não há `main`: nenhuma classe da pasta cria os objetos.

## Como rodar

### Em container

Na raiz do repositório (veja o [guia de execução](../../docs/running.pt-BR.md) para a primeira
configuração):

```sh
./run object-oriented-programming/classes-and-objects build    # tenta compilar; falha como esperado
./run object-oriented-programming/classes-and-objects test     # compila e depois confere a formatação
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos. O trabalho não tem comando `run`.

### Nativo

Na pasta da área, `object-oriented-programming`:

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | um JDK 25, como o Temurin | `sh build.sh classes-and-objects` |
| macOS | um JDK 25, como o Temurin | `sh build.sh classes-and-objects` |
| Windows | WSL, com os requisitos do Linux | `sh build.sh classes-and-objects` |

Os comandos nativos foram conferidos no Linux, dentro do container, e não no macOS nem no Windows.

### Exemplo

`build.sh` informa que a pasta falha, como [known-build-failures.txt](../known-build-failures.txt) espera,
e por isso termina com sucesso:

```text
$ ./run object-oriented-programming/classes-and-objects build
ok      classes-and-objects (fails)

Folders that do not build: classes-and-objects
```

## Conceitos

- **Composição.** Um `Medicine` guarda um `Laboratory` e uma `Date` nos seus atributos, e o seu construtor
  cria os dois.
- **Membros privados e atributos estáticos.** Todos os atributos são privados, e os códigos vêm de
  contadores estáticos compartilhados por todos os objetos de uma classe.

A explicação completa está em
[Classes, herança e polimorfismo](../notes/classes-inheritance-and-polymorphism.pt-BR.md).

## Testes

```sh
./run object-oriented-programming/classes-and-objects test
```

O teste compila a pasta, que precisa falhar como está em `known-build-failures.txt`, e confere a formatação
de `Date.java` e `Laboratory.java`. Sem compilação, não há casos gravados nem testes unitários.

## Limitações

O que impede a pasta de compilar, como o `javac` informa e como o código mostra:

- `Medicine.java`, linha 71, tem um `;` sobrando dentro da chamada do último `println`, o que para o
  analisador.
- `Date.showDate` imprime os atributos `day`, `month` e `year`, que não existem; os atributos são `dateDay`,
  `dateMonth` e `dateYear`.
- Os construtores e os métodos são `private`, então `Medicine` não consegue criar um `Laboratory` nem uma
  `Date`, nem chamar os seus métodos.
- `Medicine` cria a `Date` com três textos, enquanto o construtor recebe três números.

Atrás desses erros há outros, que apareceriam quando o código compilasse:

- `showLaboratory` junta o nome ao texto de `printf` com `+` em vez de passá-lo como argumento, então o
  `%s` fica sem valor.
- `adjustMedicineSalePrice` imprime com `println`, então o seu `%2.lf` sai como texto, seguido do preço;
  `showMedicineData` passa `%lf` ao `printf`, que o Java não aceita.
- `sellMedicine` lê a resposta sobre a receita com `nextBoolean`, enquanto a mensagem pede 1 ou 2.
- `buyMedicine` troca o estoque pela quantidade comprada em vez de somá-la.

`Medicine.java` não é reconhecido pelo formatador, então a conferência de formatação o deixa de fora, e ele
mantém a disposição com que foi escrito.
