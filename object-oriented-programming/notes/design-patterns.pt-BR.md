[English](design-patterns.md) · **Português**

# Padrões de projeto

Alguns problemas de projeto voltam de programa em programa: um algoritmo que precisa ser trocado enquanto o programa
roda, um objeto que precisa avisar outros que não conhece, um lugar que precisa criar objetos de uma classe que não
deveria citar. Um *padrão de projeto* é um arranjo conhecido de classes para um desses problemas, com um nome, para
que duas pessoas possam falar dele numa palavra. Este texto explica três deles, Strategy, Observer e Factory Method,
com a loja desta área.

**Antes de ler:** interfaces, classes abstratas e despacho dinâmico, como em
[Classes, herança e polimorfismo](classes-inheritance-and-polymorphism.pt-BR.md).
**Neste repositório:** o [sistema de loja](../store-system/README.pt-BR.md#padrões-de-projeto), cujo README mostra o
código que havia antes de cada padrão e quanto cada um custou.

## O que um padrão é, e o que não é

Um padrão tem quatro partes: um nome, um problema, um arranjo de classes e objetos, e as suas consequências. O arranjo
não é uma biblioteca que se chama. Cada programa escreve as suas classes, com nomes do seu assunto: a Strategy da loja
se chama `PricingPolicy`, porque é isso que ela é para quem lê a loja.

Os padrões daqui são três dos 23 do livro de Gamma, Helm, Johnson e Vlissides, que os separa pelo assunto:

| Grupo | Do que trata | Neste texto |
|---|---|---|
| de criação | quem cria os objetos, e de que classe | Factory Method |
| estruturais | como objetos se juntam em outros maiores | Decorator, de passagem |
| comportamentais | quem faz o quê, e quem chama quem | Strategy, Observer e, de passagem, Template Method |

Os três têm um movimento em comum: a parte que muda vai para trás de uma interface, e a parte que fica chama a
interface. A diferença é o que muda: como algo é calculado, quem quer saber, ou o que é criado.

Um padrão também tem um preço: mais classes, e uma chamada que passa por uma interface em vez de ir direto ao código.
Ele compensa quando acontece a mudança para a qual ele prepara, e é um peso quando essa mudança nunca vem.

## Strategy

Um algoritmo vai para um objeto só dele, atrás de uma interface, e o objeto que precisa dele, o *contexto*, guarda um.
Para mudar o algoritmo, dê outro objeto ao contexto.

### Como funciona

1. Declare uma interface com a operação que tem várias versões.
2. Escreva uma classe para cada versão.
3. O contexto guarda uma referência do tipo da interface e chama a operação por ela.
4. Alguém de fora do contexto escolhe a versão e pode trocá-la depois.

```mermaid
classDiagram
    direction LR
    class Store {
        -PricingPolicy prices
        +changePrices(PricingPolicy prices)
    }
    class PricingPolicy {
        <<interface>>
        +priceFor(Priced item, int quantity) Money
        +ruleFor(Priced item, int quantity) String
    }
    Store o-- "1" PricingPolicy
    PricingPolicy <|.. RegularPrices
    PricingPolicy <|.. PercentOff
    PricingPolicy <|.. NoCoins
```

### Por que não herança

Na loja, o preço já mudava com a classe do produto: um salgado é três pelo preço de dois. Por que não escrever também
uma subclasse para o happy hour? Há dois motivos.

O primeiro é o número de classes. Com $k$ tipos de produto e $p$ jeitos de dar preço num dia, a herança precisa de uma
classe para cada par, e a estratégia de uma para cada tipo e uma para cada jeito:

```math
\text{subclasses: } k \cdot p \qquad \text{com uma estratégia: } k + p
```

Para três tipos e três políticas são 9 contra 6, e uma quarta política acrescenta três classes à primeira conta e uma
à segunda.

O segundo motivo é o tempo. A classe de um objeto fica definida quando o `new` roda. As garrafas na prateleira às seis
horas são os mesmos objetos que estavam lá às cinco, e um objeto não tem como virar um `HappyHourDrink`. Um atributo
pode mudar.

### Exemplo resolvido: três garrafas no happy hour

O Litrão custa 8.9, mais um depósito de 1.5 que o cliente recebe de volta com a garrafa vazia. A política é `PercentOff`
com 20%:

```java
public Money priceFor(Priced item, int quantity) {
    Money deposit = item.depositFor(quantity);
    return item.priceFor(quantity).minus(deposit).percent(100 - percent).plus(deposit);
}
```

| Passo | Quem responde | Valor |
|---|---|---|
| `item.depositFor(3)` | `ReturnableDrink` | $3 \times 1.5 = 4.5$ |
| `item.priceFor(3)` | `ReturnableDrink` | $3 \times 8.9 + 4.5 = 31.2$ |
| `minus(deposit)` | `Money` | 26.7 |
| `percent(80)` | `Money` | 21.36 |
| `plus(deposit)` | `Money` | 25.86 |

Duas escolhas foram feitas numa venda: o objeto em `prices` escolheu a política, e a classe do produto escolheu a regra
do tipo. Nenhum dos dois olhou a classe do outro.

Um desconto precisa ser arredondado em algum lugar. Tirar 20% de 21.99 dá 17.592, e o centavo é a menor moeda: a
política arredonda uma vez, no total, e `Money.percent` diz como, para o centavo mais próximo, com meio centavo subindo.
Arredondar cada unidade antes de multiplicar daria outro total para 100 garrafas: 1759 em vez de 1759.2.

### Custo

Uma chamada passa por um objeto a mais. Quem escolhe precisa saber que as versões existem, então a lista delas mora em
algum lugar, na loja em `ProductsMenu`. Em Java, quando a interface tem um método só, um lambda pode fazer o papel de
uma classe inteira; `PricingPolicy` tem três métodos, porque uma política também precisa dizer o seu nome e a sua regra.

### No código

`Store.changePrices` troca a política, `Product.sell(int, PricingPolicy)` a usa, e
[PricingPolicyTest.java](../store-system/tests/PricingPolicyTest.java) testa cada uma sozinha, com produtos feitos para
o teste.

## Observer

Um objeto cujo estado muda, o *sujeito*, guarda uma lista de objetos que querem saber, os *observadores*, e chama o
mesmo método de cada um depois de uma mudança. O sujeito conhece a interface e mais nada.

### Como funciona

```text
acrescentar(observador):   põe o observador no fim da lista
tirar(observador):         tira o observador da lista

quando o estado muda:
    muda o estado
    para cada observador numa cópia da lista:
        chama observador.stockChanged(o que mudou)
        se falhou: informa a falha e segue
```

A ordem importa. O estado muda primeiro, então um observador que o consulta vê o novo; e o laço percorre uma cópia, pelo
motivo que está no exemplo resolvido.

### Exemplo resolvido: as últimas coxinhas

Doze `Coxinha de Ontem` em estoque, um limite de 5, e dois observadores: a lista de mudanças e o aviso. Alguém compra 8 e
depois 4:

```mermaid
sequenceDiagram
    participant S as Store.sell
    participant P as Product
    participant L as StockLog
    participant A as LowStockAlert
    S->>P: sell(8, prices)
    Note over P: estoque: 12 → 4
    P->>L: stockChanged(12 → 4)
    Note over L: guarda
    P->>A: stockChanged(12 → 4)
    Note over A: 12 > 5 e 4 ≤ 5:<br>"Low stock: 4"
    P-->>S: total
    Note over S: registra a venda
    S->>P: sell(4, prices)
    Note over P: estoque: 4 → 0
    P->>L: stockChanged(4 → 0)
    P->>A: stockChanged(4 → 0)
    Note over A: 0: "Sold out"
    P-->>S: total
```

O aviso recebe o estoque de antes e o de depois, e não só o de depois. Só com o valor novo, ele não saberia distinguir um
produto que acabou de cruzar o limite de um que está abaixo dele há uma semana, e avisaria a cada venda.

Agora seja a lista Ana, Bia e Caio, e que Bia se tire dela quando for avisada. Um `for` sobre o próprio `ArrayList` guarda
uma posição e a compara com o tamanho da lista:

| Passo | Posição | Lista | O que o laço faz |
|---|---|---|---|
| avisa Ana | 1 | Ana, Bia, Caio | 1 ≠ 3: segue |
| avisa Bia, que sai | 2 | Ana, Caio | 2 = 2: acaba |

Caio não foi avisado, e nada falhou. Se Bia fosse a primeira, a posição seria 1 e o tamanho 2, então o laço seguiria e o
passo seguinte lançaria uma `ConcurrentModificationException`. O Java só promete essa exceção na medida do possível, então
um programa não pode contar com ela para achar o erro. Com uma cópia, o laço não vê a mudança, e Bia está fora a partir do
próximo aviso.

### O que um observador não pode fazer

O código de um observador roda no meio de uma operação que é de outro. Na loja essa operação é uma venda, e o sujeito a
protege:

- uma exceção de um observador é capturada, então a venda é registrada e os outros são avisados. Ela não é jogada fora: vai
  para o mesmo tratador que recebe as exceções que ninguém captura, que a imprime;
- um observador que vende ou repõe enquanto uma mudança é contada é recusado. Senão a mudança que ele fez também seria
  contada, o que poderia levar a outra, sem fim: com a conferência tirada, o teste que repõe a partir de um observador
  termina num `StackOverflowError`;
- o que ele recebe, um `StockChange`, tem o nome do produto e dois números, e nenhum jeito de mudar nada.

### Custo

Com $n$ observadores, cada mudança custa $n$ chamadas, feitas uma depois da outra dentro da operação, mais a cópia da
lista. O custo maior está na leitura: o código que muda o estoque já não diz o que acontece em seguida. E um observador que
nunca é tirado continua vivo enquanto o sujeito viver, mesmo quando ninguém mais se lembra dele.

### No código

[StockObservers.java](../store-system/StockObservers.java) é a lista com as suas proteções, `Product.changeStock` é o único
lugar que avisa, e `MainMenu.open` acrescenta os dois observadores a cada loja aberta.

## Factory Method

Um método cujo trabalho é criar um objeto é declarado com o tipo da interface ou da classe base, e cada *criador* o
preenche com a classe que ele cria. O código que pede o objeto nunca escreve `new` com uma classe concreta.

### Como funciona

Em Java um `enum` pode dar um corpo a cada uma das suas constantes, então a loja tem um criador para cada tipo de produto:

```java
enum ProductFactory {
    DRINK("Drink", 2) {
        @Override
        Product create(String name, ProductData data) {
            return new Drink(
                    name,
                    data.text("Alcohol content"),
                    data.measure("Quantity (In ml)", "volume"),
                    data.stock(),
                    data.price());
        }
    },
    ...
    abstract Product create(String name, ProductData data);
```

O polimorfismo não ajuda antes de o objeto existir: alguém precisa ir de "a pessoa digitou 3" ou "o arquivo diz Snack"
até uma classe. A fábrica é o único lugar que faz isso. `values()[2]` e `ofKind("Snack")` dão o mesmo criador, e depois
disso ninguém pergunta o tipo de novo.

### Exemplo resolvido: um salgado, duas fontes

Os tipos precisam de valores diferentes, e os valores vêm de dois lugares que não podiam ser menos parecidos. `ProductData`
esconde a diferença. O criador pergunta, e a fonte responde:

| `SNACK.create` pede | `ProductQuestions`, no console | `ProductFields`, de `product;Snack;Pastel de Vento;30;2.0;air` |
|---|---|---|
| `text("Filling")` | imprime `Filling: ` e lê uma linha | o próximo valor depois dos compartilhados: `air` |
| `stock()` | imprime `Quantity in stock: ` e lê um número | o quarto campo: 30 |
| `price()` | imprime `Price: $` e lê uma quantia | o quinto campo: 2.0 |

O console precisa das perguntas numa ordem sensata, e o arquivo tem os campos numa ordem dele. Os dois funcionam porque os
valores só daquele tipo, como o recheio, são pedidos na ordem em que são salvos.

A ordem das perguntas vem da ordem dos argumentos: o Java os calcula da esquerda para a direita, e a especificação da
linguagem diz isso (15.7.4). Em C a ordem dos argumentos não é especificada, e o mesmo código precisaria de uma variável
para cada valor.

### Custo

Uma classe a mais para cada lugar de onde vêm os valores, e uma interface entre eles. Com um lugar só criando objetos e
dois ou três tipos, um `switch` é mais curto e tão claro quanto. A loja tinha dois lugares, e cada tipo aparecia nos dois,
no texto do menu e numa mensagem de erro.

Outras coisas também são chamadas de fábrica. Um método estático que devolve um objeto, como `Money.of("8.9")`, é uma; ele
dá um nome à criação, e nenhuma subclasse o muda. Uma *Abstract Factory* cria famílias inteiras de objetos que andam
juntos.

## Mais dois padrões por perto

- **Template Method.** Um método de uma classe base fixa os passos e deixa alguns deles para as subclasses.
  `Product.toString` escreve a ficha e chama `details`, que cada tipo preenche. Ele muda uma parte de um algoritmo por
  herança, onde a Strategy muda o algoritmo inteiro por composição.
- **Decorator.** Um objeto com a mesma interface daquele que ele embrulha, que acrescenta algo ao que o de dentro responde.
  Um `NoCoins` que recebesse outra `PricingPolicy` no construtor e tirasse os centavos do total *dela* seria um, e
  permitiria um happy hour sem moedas.

## Erros comuns

- **Um padrão para uma mudança que nunca vem.** Três classes e uma interface para um algoritmo que só tem uma versão.
  Comece com o código simples, e traga o padrão quando chegar a segunda versão.
- **Uma estratégia que pergunta a classe do que recebe.** Uma política com `if (item instanceof Snack)` tomou de volta a
  regra do tipo. A loja deu a `Priced` um `depositFor` para que `PercentOff` não precisasse perguntar que produtos têm
  depósito.
- **Avisar antes de mudar.** Um observador avisado antes de o estoque mudar lê o valor antigo.
- **Percorrer a própria lista de observadores.** Funciona até que um deles saia, e então pode pular outro sem dizer nada.
- **Esquecer de acrescentar os observadores de novo.** Eles são de um objeto. Quando a loja é trocada por uma lida de um
  arquivo, a nova não tem nenhum.
- **Um `switch` esquecido.** Depois da fábrica, qualquer outro lugar que ainda teste o tipo é um lugar que um tipo novo vai
  quebrar.

## Teste-se

1. Uma loja tem 5 tipos de produto e 4 políticas de preço. De quantas classes a herança precisa para todas as combinações,
   e de quantas uma estratégia?
2. Quanto `PercentOff` com 20% cobra por sete `Pastel de Vento` de 2 cada, três pelo preço de dois? Confira no menu de
   produtos, com as opções 8 e 6.
3. Quatro observadores estão na lista, e o terceiro se tira dela enquanto é avisado. Quem não é avisado, se o laço percorre
   a própria lista? E se quem sai é o segundo?
4. No exemplo resolvido do aviso, alguém repõe 3 unidades depois que o estoque chega a 4, e então 5 são vendidas. Que avisos
   aparecem?
5. Escreva um `LowStockAlert` que não precise do estoque de antes da mudança. O que ele precisa lembrar?
6. Acrescente à loja um tipo de produto seu. Que arquivo diz quantos valores o seu tipo tem, e que teste falha se você
   escrever o número errado ali?

## Referências

Os ISBNs e onde cada entrada foi conferida estão nas
[referências de programação orientada a objetos](../../docs/references/object-oriented-programming.md).

- GAMMA, E.; HELM, R.; JOHNSON, R.; VLISSIDES, J. Design patterns: elements of reusable object-oriented software.
  Addison-Wesley, 1995. Os capítulos 3 a 5 são o catálogo: padrões de criação, estruturais e comportamentais, cada um com
  o seu problema, a sua estrutura e as suas consequências.
- WEISFELD, M. A. The object-oriented thought process. 3. ed. Addison-Wesley, 2009. Capítulo 15: para que servem os padrões,
  e os três grupos.
- ORACLE. The Java Language Specification, Java SE 25, seções 8.9.1, para as constantes de um `enum` com corpo, e 15.7.4,
  para a ordem dos argumentos.
- ORACLE. Java SE 25 & JDK 25 API Specification: `ConcurrentModificationException` e `Thread.UncaughtExceptionHandler`.
