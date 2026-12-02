[English](semantic-analysis.md) · **Português**

# Análise semântica: atributos, esquemas de tradução e checagem de tipos

Uma gramática diz como um programa se escreve, não se ele faz sentido: `rooms = true;` passa pelo
analisador sintático exista `rooms` ou não, e qualquer que seja o seu tipo. A análise semântica checa o que
a gramática não consegue, prendendo valores, chamados atributos, aos símbolos da gramática e, às suas
produções, regras que os calculam. As mesmas regras constroem a árvore anotada que a geração de código lê.

**Antes de ler:** [Análise sintática ascendente](bottom-up-parsing.pt-BR.md), para gramáticas, produções e
árvores de derivação.
**Neste repositório:** a [análise semântica](../semantic-analysis/README.pt-BR.md) de Tatu, sobre a árvore
de derivação do [front end](../front-end/README.pt-BR.md).

## Atributos

Um atributo é um valor preso a um símbolo da gramática e, portanto, a cada nó de uma árvore de derivação
rotulado por esse símbolo: o tipo de uma expressão, o seu valor, o escopo onde os seus nomes são
procurados. Cada produção traz regras semânticas que dizem como calcular os atributos dos seus símbolos.

Há dois tipos, conforme a direção em que a informação anda:

- um atributo **sintetizado** de um nó é calculado a partir dos atributos dos seus filhos (e dos seus
  próprios): ele sobe na árvore. O tipo de `2 + 3` vem dos tipos de `2` e de `3`.
- um atributo **herdado** de um nó é calculado pelo pai, a partir dos atributos do pai e dos irmãos: ele
  desce na árvore. O escopo onde `rooms` é procurado vem do comando em volta.

Terminais só têm atributos sintetizados, que vêm do analisador léxico: `IDENT.lexeme`, `NUMBER.lexval`.

### Exemplo resolvido

As regras de uma soma em Tatu, com `sum₁` para a ocorrência de `sum` no corpo:

```math
\mathit{sum} \to \mathit{sum}_1 \;\texttt{+}\; \mathit{product}
\qquad
\begin{aligned}
\mathit{sum}_1.\mathit{env} &= \mathit{sum}.\mathit{env} \qquad
\mathit{product}.\mathit{env} = \mathit{sum}.\mathit{env}\cr
\mathit{sum}.\mathit{type} &= \mathtt{int} \quad\text{(depois de checar que os dois operandos são int)}\cr
\mathit{sum}.\mathit{val} &= \mathit{fold}(+,\ \mathit{sum}_1.\mathit{val},\ \mathit{product}.\mathit{val})
\end{aligned}
```

Para `int main() { return 2 + 3 * 4; }`, a parte da árvore de derivação da expressão, depois do cálculo dos atributos,
com cada cadeia de filhos únicos escrita numa linha (`sema tree --cst` imprime a árvore inteira):

```text
sum (40)  ↓ env=function main  ↑ type=int val=14 node=Add
├── sum (42)  ↓ env=function main  ↑ type=int val=2 node=Number 2
│   └── product → unary → primary → NUMBER 2
├── "+"
└── product (43)  ↓ env=function main  ↑ type=int val=12 node=Mul
    ├── product → unary → primary → NUMBER 3       ↑ val=3
    ├── "*"
    └── unary → primary → NUMBER 4                 ↑ val=4
```

`env` desceu do comando até cada nó da expressão; `type` e `val` subiram dos números, e `val` foi
calculado no caminho: $3 \times 4 = 12$, depois $2 + 12 = 14$. Uma árvore de derivação com os valores dos
atributos nos seus nós é uma **árvore de derivação anotada**.

## Definições dirigidas pela sintaxe e esquemas de tradução

Uma **definição dirigida pela sintaxe** (SDD) é uma gramática com um conjunto de regras por produção,
escritas como equações, sem ordem: $X.a = f(\ldots)$. Regras com efeitos colaterais, como pôr um nome numa
tabela ou informar um erro, são permitidas desde que a sua ordem não importe, ou seja fixada por uma
dependência.

Um **esquema de tradução dirigida pela sintaxe** (SDT) escreve as mesmas regras como ações dentro dos
corpos das produções, entre chaves, no lugar onde rodam. Lendo um corpo da esquerda para a direita, uma
ação roda quando tudo à sua esquerda já foi avaliado:

```text
stmt → type IDENT "=" { expr.env = stmt.env } expr ";"
       { check type.type = expr.type; declare(stmt.env, IDENT.lexeme, local, type.type);
         stmt.node = Local(expr.node) }
```

A ordem é o ponto: a declaração vem depois de `expr`, então em `int naps = naps + 1;` o `naps` da direita é
o de um escopo de fora, e o novo só existe a partir do fim da sua declaração.

### Como funciona: de uma SDD a um SDT

1. Ponha cada regra que calcula um atributo herdado de um símbolo $X$ do corpo logo antes de $X$.
2. Ponha todas as outras regras, os atributos sintetizados da cabeça e as ações, no fim do corpo.
3. Rode o esquema com uma travessia em profundidade da árvore de derivação, da esquerda para a direita: em
   cada nó, rode as ações na ordem em que aparecem na sua produção, visitando cada filho no seu lugar.

`sema scheme --inline` imprime o esquema de Tatu construído exatamente assim a partir das equações.

### Definições S-atribuídas e L-atribuídas

O passo acima só funciona quando cada ação encontra as suas entradas já calculadas:

- uma definição **S-atribuída** só tem atributos sintetizados; um analisador ascendente a avalia enquanto
  reduz, já que cada redução tem os atributos dos filhos na pilha.
- uma definição **L-atribuída** também tem atributos herdados, mas um atributo herdado de $X_i$ em
  $A \to X_1 X_2 \cdots X_n$ só pode depender
  - dos atributos herdados de $A$,
  - de qualquer atributo de $X_1, \ldots, X_{i-1}$, os símbolos à esquerda de $X_i$,
  - dos atributos do próprio $X_i$, desde que não formem um ciclo.

  Uma passada em profundidade da esquerda para a direita a avalia.

A definição de Tatu é L-atribuída, com uma regra que usa o terceiro caso:

$$
\mathit{program} \to \mathit{decls}
\qquad
\mathit{decls}.\mathit{env} = \mathit{scope}(\mathit{program},\ \mathtt{print},\ \mathit{decls}.\mathit{sigs})
$$

O escopo do programa guarda as assinaturas de todas as declarações, para que uma função possa chamar outra
escrita abaixo dela. `decls.sigs` é sintetizado pelo próprio `decls` e não depende de `decls.env`, então
não há ciclo, mas uma passada só entra em `decls` antes de ter calculado `decls.sigs`. O avaliador visita as
declarações duas vezes: primeiro só pelos seus nomes e tipos, depois por todo o resto. É por isso que C
precisa de protótipos e Tatu não.

## Grafos de dependência

As regras de uma produção definem um **grafo de dependência**: um nó por instância de atributo, e uma
aresta $b \to a$ quando $a$ é calculado a partir de $b$. Para a soma:

```mermaid
flowchart BT
    senv["sum.env"] --> s1env["sum₁.env"]
    senv --> penv["product.env"]
    s1type["sum₁.type"] --> check["check: os dois int"]
    ptype["product.type"] --> check
    s1val["sum₁.val"] --> sval["sum.val"]
    pval["product.val"] --> sval
    s1node["sum₁.node"] --> snode["sum.node"]
    pnode["product.node"] --> snode
```

Numa árvore de derivação inteira, os grafos das suas produções se juntam num só. Qualquer **ordem
topológica** desse grafo, uma ordem em que cada atributo vem depois de tudo de que depende, é uma ordem de
cálculo; um ciclo quer dizer que não há nenhuma.

### Como funciona: uma ordem topológica

```text
in[v] = número de arestas que chegam em v, para todo nó v
order = []
enquanto algum nó v tem in[v] = 0 e não está em order:
    acrescente v a order
    para cada aresta v → w: in[w] = in[w] - 1
se faltar um nó em order: o grafo tem um ciclo
```

### Custo

Cada nó e cada aresta são tratados uma vez: $O(V + E)$ para um grafo de $V$ instâncias de atributos e $E$
dependências. Uma definição L-atribuída nem precisa construir o grafo: a sua ordem já está fixada pela
travessia, em tempo linear no tamanho da árvore.

### No código

`sema deps 40` imprime o grafo acima e a ordem `sum.env, sum₁.env, product.env, sum₁.type, …`;
`sema deps --dot 40` o desenha. `LAttributed`, em
[sema/scheme.go](../semantic-analysis/sema/scheme.go), verifica os três casos acima em cada produção.

## A tabela de símbolos

A **tabela de símbolos** associa cada nome ao que ele significa: o seu tipo de símbolo (função, global,
parâmetro, local), o seu tipo e onde ele mora. Os nomes são declarados em **escopos**, que se aninham: em
Tatu, o programa, cada função e cada bloco dentro de uma função. Um escopo é um mapa de nomes para símbolos
com uma ligação para o escopo em volta.

- **Declarar** um nome: acrescentá-lo ao escopo atual, a não ser que o escopo atual já o tenha, o que é
  erro. Um nome de um escopo de fora pode ser declarado de novo: o novo **esconde** o antigo.
- **Procurar** um nome: buscar no escopo atual, depois no que está em volta, e assim por diante até o
  escopo do programa; não achar em nenhum quer dizer não declarado.
- **Entrar** num bloco: abrir um escopo dentro do atual. **Sair** dele: voltar ao escopo em volta.

### Exemplo resolvido

`testdata/valid/scopes.tatu` da análise semântica:

```text
int acorns = 1;
int stash(int acorns) {
    int hidden = acorns;          // the parameter
    {
        int acorns = hidden * 10; // a new local, in the inner block
        { hidden = acorns + 1; }  // that local
    }
    return hidden + acorns;       // the parameter again: the block is closed
}
```

```mermaid
flowchart TD
    P["program: print, acorns (global), stash, main"] --> F["function stash: acorns (parâmetro), hidden (local, posição 0)"]
    F --> B1["block 6:5: acorns (local, posição 1)"]
    B1 --> B2["block 8:9: nada"]
    P --> M["function main: total (local, posição 0)"]
    M --> B3["block 17:5: total (local, posição 1)"]
```

Procurar `acorns` a partir do bloco mais interno acha a local da posição 1; a partir do `return`, no
escopo da função, acha o parâmetro. As locais de uma função são numeradas por todos os seus blocos, então o
back end dá a cada uma uma palavra do registro de ativação de `stash`, duas ao todo.

### Custo

Com um mapa de hash por escopo, declarar custa $O(1)$ em média e uma busca custa $O(d)$ para um nome
achado $d$ escopos para fora. Na prática o aninhamento é raso, então as buscas são quase constantes.

### No código

[symtab/symtab.go](../semantic-analysis/symtab/symtab.go): `Declare`, `Lookup`, `Open`. No esquema, o
escopo é o atributo herdado `env`; `block.fresh` diz se um bloco abre um escopo próprio, o que o corpo de
uma função não faz, para que uma local não possa repetir um parâmetro.

## Checagem de tipos

Um **sistema de tipos** dá um tipo a cada expressão por regras sobre as suas partes, e a checagem de tipos
aplica as regras, informando onde elas falham. As regras costumam ser escritas como inferências: acima da
linha o que precisa valer, abaixo o que se conclui. Com $\Gamma$ o escopo:

$$
\frac{\Gamma \vdash e_1 : \mathtt{int} \qquad \Gamma \vdash e_2 : \mathtt{int}}
     {\Gamma \vdash e_1 + e_2 : \mathtt{int}}
\qquad
\frac{\Gamma \vdash e_1 : t \qquad \Gamma \vdash e_2 : t}
     {\Gamma \vdash e_1 == e_2 : \mathtt{bool}}
\qquad
\frac{\Gamma(x) = t}{\Gamma \vdash x : t}
$$

$$
\frac{\Gamma(f) = t_1 \times \cdots \times t_n \to t \qquad \Gamma \vdash e_i : t_i \ (1 \le i \le n)}
     {\Gamma \vdash f(e_1, \ldots, e_n) : t}
$$

Numa SDD, o tipo é um atributo sintetizado e cada regra é a checagem de uma produção. Comandos não têm tipo,
mas também são checados: a condição de `if` e de `while` precisa ser `bool`, uma atribuição precisa do tipo
da sua variável, e `return e` do tipo de resultado da função, que desce como o atributo herdado `fn`.

### Erros que não se propagam

Quando `ghost` não está declarado, `(ghost + 1) * 2` deveria dar um erro, não três. A checagem dá à
expressão errada um **tipo de erro** especial, que combina com qualquer tipo: `+` vê um operando do tipo de
erro, não informa nada e passa o tipo de erro para cima, e `*` faz o mesmo. A análise continua, e todos os
enganos independentes do programa são informados de uma vez.

### Caminhos que retornam

Uma função que retorna um valor precisa fazê-lo em todo caminho. Um atributo sintetizado
$\mathit{returns}$ diz se todo caminho por um comando termina num retorno:

$$
\begin{aligned}
\mathit{returns}(\texttt{return}\ e) &= \mathit{true}\\
\mathit{returns}(s_1; \ldots; s_n) &= \mathit{returns}(s_1) \lor \cdots \lor \mathit{returns}(s_n)\\
\mathit{returns}(\texttt{if}\ (c)\ b_1\ \texttt{else}\ b_2) &= \mathit{returns}(b_1) \land \mathit{returns}(b_2)\\
\mathit{returns}(\texttt{while}\ (c)\ b) &= (c \text{ é a constante } \mathtt{true})
\end{aligned}
$$

Um `if` sem `else` pode pular o seu corpo, e um `while` pode rodar zero vezes, a não ser que a sua condição
seja a constante true, quando só um return sai dele. A checagem: uma função cujo resultado não é `void`
precisa de $\mathit{returns}$ verdadeiro no seu corpo.

### Valores constantes

Um atributo sintetizado $\mathit{val}$ guarda o valor de uma expressão quando ele é conhecido antes de o
programa rodar, e $\bot$ caso contrário. O cálculo precisa dar o que a máquina calcularia: para ints de
32 bits,

```math
a \oplus b = \big((a \oplus_{\mathbb{Z}} b + 2^{31}) \bmod 2^{32}\big) - 2^{31}
\qquad \oplus \in \{+, -, \times\}
```

então $2147483647 + 1 = -2147483648$, e a divisão trunca em direção a zero: $-7 / 2 = -3$,
$-7 \bmod 2 = -1$. Tatu usa $\mathit{val}$ para exigir valores iniciais constantes nas globais, para
rejeitar uma divisão pela constante 0 e para o `while (true)`.

### No código

As checagens estão em [sema/rules.go](../semantic-analysis/sema/rules.go), ao lado das equações que elas
executam; `types.Error` é o tipo de erro e `annotated.Fold` a aritmética.

## Erros comuns

- Declarar um nome antes de avaliar o seu valor inicial, de modo que `int x = x;` lê o novo `x`, sem valor,
  em vez do de fora ou de um erro.
- Dar ao corpo de uma função um escopo próprio: uma local passa a esconder em silêncio um parâmetro de
  mesmo nome.
- Informar uma incompatibilidade em cada operador acima de um nome não declarado; em vez disso, dê à
  expressão errada o tipo de erro.
- Escrever um atributo herdado que depende de um símbolo à sua direita e avaliá-lo numa passada só mesmo
  assim: o valor lido é o de um nó ainda não visitado.
- Calcular constantes com a aritmética da linguagem do próprio compilador, em 64 bits, quando o alvo tem
  32: o valor calculado na compilação e o calculado na execução passam a diferir.

## Teste-se

1. Quais atributos de Tatu são herdados, e por que o `type` de uma expressão não poderia ser um deles?
2. Desenhe o grafo de dependência de `relation → sum₁ "<" sum₂` e confira com `sema deps 35`.
3. Por que `decls.env` precisa de uma passada própria? O que mudaria no esquema se toda função tivesse de
   ser declarada antes de ser chamada?
4. Em `int main() { int a = 1; { int a = a + 1; print(a); } return a; }`, que `a` cada uso significa?
   Confira com `sema tree --text`.
5. Uma função pode sempre retornar e, mesmo assim, o atributo $\mathit{returns}$ a informar como sem
   retorno. Como?

## Referências

- AHO, A. V.; LAM, M. S.; SETHI, R.; ULLMAN, J. D. *Compiladores: princípios, técnicas e ferramentas*. 2.
  ed. Pearson Addison Wesley, 2008. Capítulo 5, sobre tradução dirigida pela sintaxe: atributos, SDDs e
  SDTs, definições S-atribuídas e L-atribuídas, grafos de dependência; e capítulo 6, sobre checagem de
  tipos.
- KNUTH, D. E. Semantics of context-free languages. *Mathematical Systems Theory*, 2(2), 1968. DOI
  10.1007/BF01692511. De onde vêm os atributos sintetizados e herdados.

A lista completa está nas [referências de compiladores](../../docs/references/compilers.md).
