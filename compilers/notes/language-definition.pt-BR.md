[English](language-definition.md) · **Português**

# Definir uma linguagem: tokens, gramática e significado

Um compilador responde de algum jeito a toda pergunta sobre uma linguagem. Uma definição responde antes dele: quais
textos são programas, e o que cada programa faz. Ela vem em camadas, de caracteres a tokens, de tokens a árvores, de
árvores a programas válidos, de programas válidos a comportamento, e cada camada só precisa falar do que a anterior
aceitou.

**Antes de ler:** [Análise léxica](../../theory-of-computation/notes/lexical-analysis.pt-BR.md), para definições
regulares e o casamento mais longo; [Análise sintática ascendente](bottom-up-parsing.pt-BR.md), para gramáticas e
derivações; [Análise semântica](semantic-analysis.pt-BR.md), para escopos e tipos.
**Neste repositório:** [Tatu: referência da linguagem e programas de exemplo](../tatu-language/README.pt-BR.md), cuja
referência segue as camadas deste texto.

## As camadas de uma definição

| Camada | Pergunta | Escrita como | Um texto que ela recusa |
|---|---|---|---|
| léxica | quais caracteres formam cada token? | expressões regulares | `int água = 1;` |
| sintática | quais tokens formam um programa? | uma gramática livre de contexto | `1 < 2 < 3` |
| semântica estática | quais árvores fazem sentido? | regras sobre nomes e tipos | `int x = true;` |
| semântica dinâmica | o que uma execução faz? | regras sobre valores e estado | a divisão por 0, enquanto roda |

Cada camada usa a ferramenta menos poderosa que resolve. Expressões regulares não casam chaves aninhadas, então os
blocos são da gramática; uma gramática livre de contexto não consegue dizer que um nome foi declarado antes, então os
nomes são da semântica estática; e nenhuma análise decide, em geral, se um divisor será 0, então isso é da execução.

### Exemplo resolvido

`int naps = 3 + x;` passa pelas quatro:

1. Tokens: `INT`, `IDENT` naps, `=`, `NUMBER` 3, `+`, `IDENT` x, `;`. Os espaços sumiram.
2. Árvore: uma declaração local cujo valor é uma soma.
3. Estática: `x` tem que significar uma variável de algum escopo em volta, e ser um `int`, como `+` pede. Então a soma é
   um `int`, que é do que `naps` precisa.
4. Dinâmica: ler `x`, somar 3 em 32 bits e criar uma variável nova `naps` com o resultado.

## Decisões na borda dos tokens

Expressões regulares dizem o que pode ser um token, e não como cortar um texto em tokens. Faltam duas regras, que têm
lugar na referência porque mudam o que os programas significam:

- **O casamento mais longo.** `a<=b` poderia ser `a`, `<`, `=`, `b`. O token mais longo vence, então são `a`, `<=`, `b`.
- **A primeira regra no empate.** `while` casa com a regra das palavras-chave e com a dos nomes. A palavra-chave está
  escrita antes, então vence; e como o casamento mais longo vem primeiro, `whiles` é um nome.

Uma consequência que surpreende: um `/* …` sem fim não casa com a expressão dos comentários, então o casamento mais
longo naquele lugar é `/`, e o erro aparece no analisador sintático, como um `/` inesperado. Uma definição pode fazer
disso um erro léxico com mais uma regra; Tatu não a tem, e a referência diz o que acontece.

## Precedência e associatividade na gramática

$`E \to E + E \mid E * E \mid \mathit{num}`$ gera todas as somas e produtos, mas dá a `2 + 3 * 4` duas árvores e, com elas,
dois valores. Um jeito de resolver é escrever a ordem na gramática, com um não terminal para cada nível:

```math
\mathit{sum} \to \mathit{sum} + \mathit{product} \mid \mathit{product} \qquad
\mathit{product} \to \mathit{product} * \mathit{unary} \mid \mathit{unary}
```

- **Precedência** é profundidade. Um `sum` é feito de produtos, então um `*` está sempre abaixo de um `+` na árvore, e o
  que está abaixo é calculado antes.
- **Associatividade** é o lado da recursão. `sum → sum + product` só cresce pela esquerda, então `1 - 2 - 3` tem a árvore
  de `(1 - 2) - 3`. O outro lado daria `1 - (2 - 3)`, que é 2 e não -4.
- **Sem associatividade** é sem recursão. `relation → sum < sum` não tem `relation` à direita, então `a < b < c` não está
  na linguagem. É uma escolha: com um `bool` de um lado e um `int` do outro, isso não significaria nada em Tatu.

```mermaid
flowchart TD
    A["sum"] --> B["sum"]
    A --> P["+"]
    A --> C["product"]
    B --> B1["product → … → 2"]
    C --> D["product → … → 3"]
    C --> M["*"]
    C --> F["unary → … → 4"]
```

O **else pendente** é o mesmo tipo de problema com comandos: em `if (a) if (b) x; else y;`, de quem é o `else`? Tatu pede
chaves em volta de todo corpo, então a pergunta nem pode ser escrita.

### No código

[tatu.grammar](../front-end/examples/tatu.grammar) tem os sete níveis, de `expr` a `unary`. `TestPrecedence`, em
[reference_test.go](../tatu-language/reference/reference_test.go), analisa `a op₁ b op₂ c` para os 169 pares de
operadores e compara a árvore com a tabela da referência.

## A semântica estática como regras

As regras de tipos podem ser escritas como inferências: o que está acima da linha tem que valer para o que está abaixo
valer. $\Gamma \vdash e : \tau$ se lê "com as declarações $\Gamma$, a expressão $e$ tem tipo $\tau$":

```math
\frac{x : \tau \in \Gamma}{\Gamma \vdash x : \tau}
\qquad
\frac{\Gamma \vdash a : \mathtt{int} \quad \Gamma \vdash b : \mathtt{int}}{\Gamma \vdash a < b : \mathtt{bool}}
\qquad
\frac{\Gamma \vdash a : \tau \quad \Gamma \vdash b : \tau \quad \tau \in \{\mathtt{int}, \mathtt{bool}\}}{\Gamma \vdash a == b : \mathtt{bool}}
```

Um programa tem tipos certos quando dá para montar uma árvore dessas regras para cada expressão dele. `1 < 2 == true` tem
uma: os dois lados do `==` são `bool`. `1 < (2 == true)` não tem, porque `2 == true` precisaria de um $\tau$ só para os dois
lados.

O **escopo** é o que $\Gamma$ tem em cada lugar. Entrar num bloco o estende, sair o restaura, e uma declaração nova esconde
uma mais antiga do mesmo nome. Uma definição tem que dizer quando um nome começa a existir. Em Tatu, uma local começa
depois da própria declaração, e as funções e globais existem em todo lugar, que é o que deixa duas funções chamarem uma
à outra.

## Semântica dinâmica: o que a gramática não decide

Dois compiladores podem concordar em todas as árvores e ainda dar resultados diferentes. Estas são as perguntas que uma
referência tem que responder, com o que Tatu diz:

| Pergunta | Resposta | Um programa que a mostra |
|---|---|---|
| Em que ordem os operandos são calculados? | da esquerda para a direita | `crumbs + eat(1) + crumbs`, quando `eat` muda `crumbs` |
| O lado direito de `&&` é sempre calculado? | só quando o esquerdo é verdadeiro | `false && bite()` não chama `bite` |
| E se um resultado não couber? | ficam os 32 bits mais baixos | `65536 * 65536` é 0 |
| Para onde `/` arredonda? | na direção do zero | `-7 / 2` é -3, e `-7 % 2` é -1 |
| O que tem uma variável sem valor? | 0, cada vez que a declaração roda | `int n;` dentro de um laço |
| Como os argumentos são passados? | por valor | mudar um parâmetro não muda nada fora |

Algumas linguagens deixam respostas em aberto, para cada compilador escolher a mais rápida: em C, a ordem de cálculo dos
operandos de `+` não é especificada, e o estouro de uma soma com sinal não tem significado nenhum. O preço é que um
programa pode funcionar com um compilador e não com outro. Tatu decide tudo, e o back end tem que obedecer: em
`crumbs + eat(1)`, ele carrega a global antes da chamada e guarda o valor antigo num registrador salvo.

As regras podem ser escritas como um passo de um estado a outro. Com um estado $\sigma$ que dá um valor a cada variável,
$\langle e, \sigma \rangle \Downarrow (v, \sigma')$ se lê "no estado $\sigma$, $e$ dá $v$ e deixa o estado $\sigma'$":

```math
\frac{\langle a, \sigma \rangle \Downarrow (m, \sigma') \quad \langle b, \sigma' \rangle \Downarrow (n, \sigma'')}
     {\langle a + b, \sigma \rangle \Downarrow (m + n \bmod 2^{32}, \sigma'')}
\qquad
\frac{\langle a, \sigma \rangle \Downarrow (\mathtt{false}, \sigma')}
     {\langle a \mathbin{\&\&} b, \sigma \rangle \Downarrow (\mathtt{false}, \sigma')}
```

A ordem de cálculo está nos estados: $b$ começa em $\sigma'$, onde $a$ terminou. O curto-circuito está no que falta: a
segunda regra nunca olha para $b$. O resultado da primeira é lido como um número com sinal.

### Exemplo resolvido

Com $\mathtt{crumbs} = 6$ e `eat(n)`, que subtrai `n` de `crumbs` e devolve `n`, siga `crumbs + eat(1) + crumbs`, que é
`(crumbs + eat(1)) + crumbs`:

| Passo | Valor | `crumbs` depois dele |
|---|---:|---:|
| `crumbs` | 6 | 6 |
| `eat(1)` | 1 | 5 |
| `6 + 1` | 7 | 5 |
| `crumbs` | 5 | 5 |
| `7 + 5` | 12 | 5 |

Da direita para a esquerda, o mesmo texto dá 5 + 1 + 6 em outros passos, e o mesmo 12; mas `crumbs * 100 + eat(1)` dá 601
numa ordem e 501 na outra.

## Manter uma definição verdadeira

Uma referência em prosa e um compilador se afastam com o tempo. O que os mantém juntos é fazer da referência algo que uma
máquina possa conferir:

- uma fonte só para os tokens e a gramática, lida pelas ferramentas que constroem os analisadores;
- exemplos que rodam, com as suas saídas;
- uma segunda implementação que tenha pouco em comum com a primeira, como um interpretador, para um engano numa delas
  aparecer como diferença.

A referência de Tatu faz os três: os blocos de tokens e de produções são comparados com os arquivos de que o compilador é
construído, e cada exemplo roda compilado, compilado sem o otimizador e interpretado.

## Erros comuns

- Ler "precedência maior" como "calculado antes no tempo". A precedência decide a árvore. Em `f() + g() * h()`, `f` ainda é
  chamada primeiro em Tatu.
- Tomar a ordem das regras de um analisador léxico como enfeite. Ela decide todos os empates.
- Descrever só os programas que funcionam. Uma definição também diz quais textos são recusados, e por qual camada.
- Achar que as verificações estáticas eliminam os erros de execução. Elas eliminam alguns tipos: em Tatu nenhuma execução
  encontra um valor do tipo errado, e uma divisão por 0 ainda pode acontecer.

## Confira

1. `a = b = 1;` está em Tatu? Qual regra da gramática decide? Confira com `tatu run --text`.
2. Como é a árvore de `!a == b && c < d + 1`?
3. Que mudança numa regra da gramática faz o `-` agrupar pela direita? Quanto seria `10 - 4 - 3`?
4. Como fica a regra de inferência de `while (c) { … }`: o que `c` tem que ser?
5. Quais são as duas regras de $\Downarrow$ para `a || b`?
6. `x * 100 + f()` e `f() + x * 100`, em que `f` muda a global `x`: em qual das duas a ordem de cálculo importa? Confira com
   `tatu run`.

## Referências

- AHO, A. V.; LAM, M. S.; SETHI, R.; ULLMAN, J. D. *Compiladores: princípios, técnicas e ferramentas*. 2. ed. Pearson
  Addison Wesley, 2008. Capítulo 1, sobre escopos e a passagem de parâmetros; capítulo 3, sobre tokens e definições
  regulares; capítulo 4, sobre gramáticas, precedência e o else pendente; capítulo 6, sobre tipos.

A lista completa está nas [referências de compiladores](../../docs/references/compilers.md).
