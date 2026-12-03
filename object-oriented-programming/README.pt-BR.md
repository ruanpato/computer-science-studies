[English](README.md) · **Português**

# Programação orientada a objetos

Programas em Java sobre classes e objetos, encapsulamento, composição, herança, polimorfismo e interfaces,
dos primeiros exercícios de console a um zoológico, uma folha de pagamento e uma pequena loja com menus.
Cada pasta abaixo é um trabalho próprio, com o seu README, os seus testes e os seus comandos.

| Trabalho | O que mostra | Classes principais | Roda em |
|---|---|---|---|
| [exercises](exercises/README.pt-BR.md) | entrada pelo console, uma conta bancária, vetores, alunos e disciplinas, getters e setters | várias, uma por exercício | `java` |
| [classes-and-objects](classes-and-objects/README.pt-BR.md) | composição: um medicamento com um laboratório e uma data de validade; não compila | nenhuma | `java` |
| [store-system](store-system/README.pt-BR.md) | uma loja de bebidas, salgados, clientes e funcionários, com um menu para cada: um produto abstrato, as interfaces `Priced` e `Printable`, um preço que cada tipo de produto calcula do seu jeito, exceções próprias para valores inválidos e operações que falham, vendas com seis relatórios feitos de coleções e streams, um arquivo de texto que guarda tudo, e os padrões Strategy, Observer e Factory Method | `Program`, `Product`, `Store` | `java` |
| [inheritance/zoo](inheritance/zoo/README.pt-BR.md) | `Mammal` e `Fish` estendem `Animal`, gerenciados por menus | `TestAnimals` | `java` |
| [inheritance/publications](inheritance/publications/README.pt-BR.md) | uma publicação semanal sobrescreve o cálculo da anuidade | `Test` | `java` |
| [inheritance/payroll](inheritance/payroll/README.pt-BR.md) | um usuário que é uma pessoa, uma folha de pagamento polimórfica, uma interface para figuras, duas hierarquias de animais | várias | `java` |

Na raiz do repositório:

```sh
./run object-oriented-programming/store-system test    # compila e roda todos os testes de um trabalho
./run object-oriented-programming/store-system run     # roda o seu programa
```

A explicação completa está em
[Classes, herança e polimorfismo](notes/classes-inheritance-and-polymorphism.pt-BR.md): classes e objetos,
encapsulamento, composição, herança e sobrescrita, polimorfismo, classes abstratas e interfaces e membros
estáticos, cada um com um exemplo destes trabalhos.
[Exceções e validação de entrada](notes/exceptions-and-input-validation.pt-BR.md) acompanha as exceções da
loja: lançar e capturar, exceções verificadas e não verificadas, validar antes de mudar, entrada que não é
número e try-with-resources.
[Salvar objetos em arquivos](notes/saving-objects-to-files.pt-BR.md) acompanha a mesma loja até um arquivo de
texto e de volta: camadas, um formato de texto, ler o que outra pessoa editou, substituir um arquivo num
passo só e dinheiro em decimal.
[Padrões de projeto](notes/design-patterns.pt-BR.md) explica Strategy, Observer e Factory Method com os preços do dia,
os avisos sobre o estoque e a criação de produtos nessa loja.
[Coleções, streams e lambdas](notes/collections-streams-and-lambdas.pt-BR.md) é sobre os relatórios dela: listas, conjuntos
e mapas, condições e ordens como valores, agrupar e somar, e quando um stream paralelo perde.

Os livros e manuais estão nas
[referências de programação orientada a objetos](../docs/references/object-oriented-programming.md).

## Scripts compartilhados

Os trabalhos compartilham os scripts desta pasta. Cada um recebe a pasta de um trabalho, como
`store-system` ou `inheritance/zoo`, e sem ela age sobre todos os trabalhos; o `work.toml` de cada trabalho
os chama.

| Script | O que faz |
|---|---|
| [build.sh](build.sh) | compila cada pasta com `javac -Xlint:all -Werror` em `build/<pasta>` e confere que as pastas que não compilam são exatamente as de [known-build-failures.txt](known-build-failures.txt) |
| [run-tests.sh](run-tests.sh) | roda cada programa com as entradas gravadas nas pastas `tests/<ClassePrincipal>/` e compara o que ele imprime com a saída gravada; `--record` grava as saídas |
| [run-unit-tests.sh](run-unit-tests.sh) | compila e roda os testes JUnit da pasta `tests` de cada pasta de programa |
| [check-format.sh](check-format.sh) | confere que o código Java está formatado pelo `google-java-format --aosp`; `--fix` o formata |
| [test-work.sh](test-work.sh) | roda os três scripts acima para um trabalho |
| [run-main.sh](run-main.sh) | roda uma classe principal com a entrada padrão ligada |

Os programas rodam por meio de [test-support/TerminalInput.java](test-support/TerminalInput.java), que
entrega a entrada uma linha por leitura, como um terminal. Vários programas leem o console por mais de um
`Scanner`; com a entrada vinda de um arquivo ou de um pipe, o primeiro leria todas as linhas.

Nativo, nesta pasta, com um JDK 25, o jar do JUnit Platform Console Standalone e o google-java-format, nas
versões da [imagem java](../containers/README.pt-BR.md):

```sh
sh build.sh && JUNIT_JAR=<caminho do jar> sh test-work.sh store-system
```

No Windows, rode no WSL. Os comandos nativos foram conferidos no Linux, dentro do container, e não no macOS
nem no Windows.
