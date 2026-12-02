[English](exceptions-and-input-validation.md) · **Português**

# Exceções e validação de entrada

Um método que não consegue fazer o seu trabalho precisa avisar quem o chamou, e quem chamou precisa
decidir o que fazer. O Java faz isso com exceções: objetos que um método lança e que sobem pelas chamadas
até algum código capturá-los. Este texto as acompanha pela loja desta área, onde cada regra de um produto
vira uma exceção e os menus transformam cada uma numa mensagem.

**Antes de ler:** classes, herança e interfaces, como em
[Classes, herança e polimorfismo](classes-inheritance-and-polymorphism.pt-BR.md).
**Neste repositório:** o [sistema de loja](../store-system/README.pt-BR.md).

## Lançar e capturar

`throw` para um método na hora e entrega um objeto de exceção ao código que o chamou. Se esse código faz a
chamada dentro de um bloco `try` com um `catch` que combina, o `catch` roda; se não, quem chamou também
para, e a exceção sobe mais uma chamada. Um programa cujo `main` não a captura termina com a exceção e a
sua pilha de chamadas.

### Exemplo resolvido: uma venda de 151 garrafas

O Corote tem 150 garrafas em estoque, e alguém pede 151 no menu de produtos.

1. `ProductsMenu.sellProduct` chama `store.sell("Corote", 151)` dentro de um `try`. `Store.sell` acha o
   Corote e chama `product.sell(151)`, sem `try`.
2. `Product.sell` confere a quantidade, que é pelo menos 1, depois o estoque, que é menor que a quantidade,
   e lança:

   ```java
   public Money sell(int amount) throws InsufficientStockException {
       Require.atLeast("quantity to sell", 1, amount);
       if (!checkStock(amount)) {
           throw new InsufficientStockException(name, stock, amount);
       }
       Money total = priceFor(amount);
       stock -= amount; // never reached for 151
       return total;
   }
   ```

3. As linhas depois do `throw` não rodam, então o estoque continua 150.
4. `Store.sell` não tem `catch`, então também para, antes de registrar uma venda.
5. A exceção chega a `sellProduct`, cujo `catch` imprime a mensagem, e o menu se mostra de novo.

```mermaid
sequenceDiagram
    participant M as ProductsMenu.sellProduct
    participant S as Store.sell
    participant P as Product.sell
    M->>S: sell("Corote", 151)
    S->>P: sell(151)
    Note over P: quantidade ≥ 1: passa
    Note over P: 151 > estoque 150
    P--)S: lança InsufficientStockException(disponível 150, pedido 151)
    Note over S: sem catch: nenhuma venda é registrada
    S--)M: a mesma exceção
    Note over M: catch: "Less in stock than requested", "Sale not made."
```

## Exceções verificadas e não verificadas

O Java separa as exceções pela classe. Uma subclasse de `RuntimeException` (ou de `Error`) é *não
verificada*: qualquer método pode lançá-la sem avisar. Toda outra subclasse de `Exception` é
*verificada*: um método que pode lançar uma precisa declará-la com `throws`, e o compilador recusa uma
chamada a esse método a menos que quem chama capture a exceção ou também a declare.

A loja usa os dois tipos, com uma regra: um valor que quebra uma regra de uma classe é não verificado, e
uma operação que não pode ser feita com valores válidos é verificada.

```mermaid
classDiagram
    Exception <|-- RuntimeException
    RuntimeException <|-- IllegalArgumentException
    IllegalArgumentException <|-- InvalidValueException
    InvalidValueException <|-- InvalidPriceException
    InvalidValueException <|-- InvalidQuantityException
    InvalidValueException <|-- InvalidNameException
    Exception <|-- StoreException
    StoreException <|-- UnknownProductException
    StoreException <|-- DuplicateProductException
    StoreException <|-- InsufficientStockException
    StoreException <|-- StoreFileException
    class StoreException {
        <<abstract>>
    }
```

| Exceção | Tipo | Lançada quando |
|---|---|---|
| `InvalidPriceException` | não verificada | um preço, um depósito ou um salário é negativo, ou uma quantia de dinheiro tem mais de duas casas decimais |
| `InvalidQuantityException` | não verificada | um estoque é negativo, um volume não é maior que 0, uma venda ou reposição é de menos de uma unidade, ou se pede o preço de uma quantidade negativa |
| `InvalidNameException` | não verificada | um nome, um nome fantasia, um recheio ou um nome de arquivo está em branco |
| `UnknownProductException` | verificada | nenhum produto do catálogo tem o nome digitado |
| `DuplicateProductException` | verificada | um produto é acrescentado com um nome que o catálogo já tem |
| `InsufficientStockException` | verificada | uma venda pede mais unidades do que o estoque tem |
| `StoreFileException` | verificada | uma linha de um arquivo da loja não segue o formato; ela leva a mensagem da exceção acima que achou o problema, com o número da linha |

As não verificadas estendem `IllegalArgumentException`, a exceção que a biblioteca do Java lança para um
argumento ruim, e vêm dos construtores e métodos que conferem os seus argumentos. Um código que passa
valores válidos, como os dados de exemplo e os testes, nunca as vê, então não é obrigado a capturá-las;
os menus, que montam objetos a partir do que alguém digitou, as capturam. As verificadas podem acontecer
com todos os argumentos válidos: uma venda de 151 é uma quantidade válida, o estoque é que é menor. O
compilador garante que cada chamada a `Catalog.find`, `Catalog.add` e `Product.sell` se prepare para isso.

`StoreException` é `abstract`, então um `catch (StoreException e)` cobriria as quatro, mas nada lança uma
`StoreException` que não seja uma delas.

## Validar primeiro, mudar depois

Uma operação que falha deveria deixar os objetos como estavam, para que quem chamou possa tentar de novo.
A loja consegue isso conferindo todo valor antes de mudar qualquer coisa:

- `Product.sell` confere a quantidade e o estoque, e calcula o total, antes de tirar unidades.
- O construtor de `Employee` confere o nome e o salário antes de pegar o próximo id do contador estático.
  Pegar o id antes deixaria um buraco nos ids depois de um funcionário recusado.
- `Catalog.add` procura o nome antes de acrescentar o produto.
- `PriceList.save` monta a tabela, que confere a quantidade, antes de abrir o arquivo, então uma
  quantidade negativa não cria arquivo.

Os testes conferem isso depois de cada falha: o estoque, o tamanho do catálogo e o próximo id são os
mesmos de antes.

## Entrada que não é número

`Scanner.nextInt` lança `InputMismatchException` quando a próxima palavra digitada não é um número
inteiro, e deixa essa palavra no scanner. Ler de novo sem descartá-la falha de novo, para sempre.
`Input.nextInt` descarta a linha inteira e pede outra vez:

```java
static int nextInt(Scanner in) {
    while (true) {
        try {
            return in.nextInt();
        } catch (InputMismatchException e) {
            System.out.print("|\n|   Type a whole number, not \"" + in.nextLine().trim() + "\": ");
        }
    }
}
```

Com as linhas `seis`, `2.5` e `6` digitadas, a primeira chamada lança e descarta `seis`, a segunda lança e
descarta `2.5` (um número, mas não inteiro), e a terceira devolve 6.

## Fechar o que foi aberto

Um `Writer` sobre um arquivo segura um recurso do sistema operacional até ser fechado. Se uma exceção for
lançada entre a abertura e o fechamento, uma chamada simples a `close` no fim nunca roda. Um `try` com um
recurso, o *try-with-resources*, o fecha aconteça o que acontecer:

```java
try (Writer out = Files.newBufferedWriter(file, StandardCharsets.UTF_8)) {
    out.write("|   Price of " + quantity + " of each product|\n");
    out.write(table.toString());
}
```

Ele faz o mesmo que esta forma com `finally`, que roda depois do bloco `try` tenha ele terminado
normalmente ou com uma exceção (este código não está no repositório):

```java
Writer out = Files.newBufferedWriter(file, StandardCharsets.UTF_8);
try {
    out.write("|   Price of " + quantity + " of each product|\n");
    out.write(table.toString());
} finally {
    out.close();
}
```

A primeira forma é mais curta, fecha vários recursos na ordem inversa da abertura e guarda a primeira
exceção quando `close` lança outra. `PriceList.save` declara `IOException`, e `FileQuestion.write`, que os
menus chamam para escrever qualquer arquivo, a captura e diz qual arquivo não pôde ser escrito.
[Salvar objetos em arquivos](saving-objects-to-files.pt-BR.md) continua daqui, com o arquivo da loja.

A loja não fecha o seu `Scanner` sobre o console, que todos os menus compartilham: fechá-lo fecha o
`System.in`, e nenhum menu conseguiria mais ler.

## Erros comuns

- **Um `catch` vazio.** `catch (Exception e) {}` esconde o erro e deixa o programa seguir com dados
  errados. Capture as exceções que você sabe tratar, e diga o que aconteceu.
- **Capturar demais.** `catch (Exception e)` em volta de um menu inteiro também captura defeitos como uma
  `NullPointerException`. A loja captura as classes exatas que espera.
- **Mudar o estado antes de conferir.** Tirar unidades do estoque e só depois descobrir que a quantidade
  era negativa deixa um estoque errado para trás.
- **Ler de novo sem descartar a palavra ruim.** Um `catch (InputMismatchException e)` que só imprime uma
  mensagem, dentro de um laço em volta de `nextInt`, a imprime para sempre.
- **Exceções no caminho normal.** `Catalog.contains` responde se um nome existe; chamar `find` e capturar
  `UnknownProductException` para descobrir funcionaria, mas parece um erro onde não há nenhum.

## Teste-se

1. Por que `Product.sell` declara `throws InsufficientStockException` mas não
   `throws InvalidQuantityException`, se pode lançar as duas?
2. No exemplo resolvido, quais linhas de `sell` rodam, e qual seria o estoque se `stock -= amount` viesse
   antes do `if`?
3. Digite `-3` quando o menu de produtos perguntar quantas unidades repor. Que classe lança, que método
   captura, e o que é impresso?
4. Tire de cabeça o `in.nextLine()` do `catch` de `Input.nextInt` e digite uma palavra no menu principal. O
   que acontece?
5. Reescreva `PriceList.save` com `finally` e sem try-with-resources. Onde deve ficar a abertura do
   arquivo, para que `close` nunca seja chamado num writer que não existe?

## Referências

Os ISBNs e onde cada entrada foi conferida estão nas
[referências de programação orientada a objetos](../../docs/references/object-oriented-programming.md).

- DEITEL, P. J.; DEITEL, H. M. Java: como programar. 8. ed. Pearson Prentice Hall, 2010. Tratamento de
  exceções, exceções verificadas e não verificadas e `finally`, com exercícios.
- HORSTMANN, C. S.; CORNELL, G. Core Java, volume 1: fundamentos. 8. ed. Pearson Education do Brasil, 2010.
  Os mesmos assuntos, para quem já programa.
- ORACLE. The Java Language Specification, Java SE 25: capítulo 11, sobre exceções e quais são
  verificadas, e seção 14.20, sobre `try`, `finally` e try-with-resources.
- ORACLE. Java SE 25 & JDK 25 API Specification: `InputMismatchException` e `Files`.
