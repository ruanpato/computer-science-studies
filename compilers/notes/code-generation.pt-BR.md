[English](code-generation.md) · **Português**

# Geração de código: código de três endereços, otimização e RISC-V

A árvore anotada diz o que um programa significa; um processador quer uma lista de instruções que façam,
cada uma, uma coisa pequena com registradores e memória. A geração de código atravessa essa distância em
etapas: primeiro um código intermediário simples que dá nome a cada valor, depois melhorias sobre esse
código, depois as instruções da máquina, com cada valor recebendo um registrador ou um lugar na memória,
e chamadas que seguem as convenções que toda função aceita.

**Antes de ler:** [Análise semântica](semantic-analysis.pt-BR.md), para a árvore anotada, os símbolos e os
slots; [RISC-V: acesso à memória, recursão e a pilha](../../computer-organization/notes/riscv-memory-and-recursion.pt-BR.md),
para as instruções, os registradores e a pilha.
**Neste repositório:** o [back end](../back-end/README.pt-BR.md) do compilador de Tatu, `tatuc`.

## Código de três endereços

Um código intermediário que é uma lista de instruções, cada uma com no máximo um operador e três
endereços: dois operandos e um resultado. Um endereço é uma constante, uma variável da fonte ou um
**temporário**, um nome que o tradutor cria para um valor que não tem nome. O fluxo de controle são
rótulos e saltos.

```text
x = y op z      x = op y      x = y      goto L      if x rel y goto L      x = call f(a, b)      return x
```

O código fica de propósito entre a árvore e a máquina. Como a máquina, ele é linear e todo valor
intermediário tem nome, então um passe pode perguntar "onde este valor é calculado, onde é lido?". Como a
árvore, ele não sabe nada de registradores, então o mesmo código pode ser otimizado uma vez e depois
traduzido para qualquer processador.

### Como funciona

A tradução é um percurso da árvore que devolve, para cada expressão, o endereço do seu valor:

```text
gen(e):
    se e é uma constante ou uma variável: devolve e
    t = novo temporário
    para um operador:  a = gen(esquerda); b = gen(direita); emite t = a op b
    para uma chamada:  args = gen(cada argumento); emite t = call f(args)
    devolve t
```

Um comando emite o código das suas expressões e depois a sua própria instrução. Uma atribuição pode
pular o temporário do topo: `x = a + b` em vez de `t = a + b; x = t`.

### Exemplo resolvido

`int rooms = 2 + 3 * 4; return rooms;`: `gen` de `2 + 3 * 4` pede `gen(3 * 4)`, que emite `t1 = 3 * 4` e
devolve `t1`; a soma vai direto para `rooms`.

```text
t1 = 3 * 4
rooms = 2 + t1
return rooms
```

## Código de desvio para condições

Uma condição num `if` ou num `while` nunca é necessária como valor: o que importa é para onde o controle
vai. Então ela é traduzida com dois rótulos, para onde ir quando vale e para onde quando não vale:

```text
cond(a < b, V, F):    if a < b goto V; goto F
cond(!c, V, F):       cond(c, F, V)
cond(c1 && c2, V, F): cond(c1, prox, F); prox: cond(c2, V, F)
cond(c1 || c2, V, F): cond(c1, V, prox); prox: cond(c2, V, F)
```

`&&` salta para `F` assim que o operando da esquerda falha, sem avaliar o da direita, que é exatamente o
que a linguagem promete. Quando um dos dois destinos é a instrução seguinte, o seu salto é omitido e a
comparação é negada onde preciso, então um laço custa um desvio por teste.

### Exemplo resolvido

`while (i < 3 && !(i == 1)) { i = i + 1; }`, com o corpo vindo logo em seguida:

```text
L1:
    if i >= 3 goto L2       # i < 3 falha: sai; vale: segue para o próximo teste
    if i == 1 goto L2       # !(i == 1) falha quando i == 1
    i = i + 1
    goto L1
L2:
```

## Blocos básicos e vivacidade

Um **bloco básico** é uma sequência de instruções em que o controle entra só pela primeira e sai só
depois da última. Um bloco começa num rótulo ou depois de um salto, e termina num salto ou antes de um
rótulo. Os blocos e os saltos possíveis entre eles formam o **grafo de fluxo de controle**.

Uma variável está **viva** num ponto quando algum caminho a partir desse ponto lê o seu valor atual antes
de escrevê-la de novo. A vivacidade é calculada de trás para a frente sobre o grafo. Para um bloco $B$,
$\mathit{use}[B]$ são as variáveis que ele lê antes de escrever, $\mathit{def}[B]$ as que ele escreve:

$$
\mathit{out}[B] = \bigcup_{S \in \mathit{succ}(B)} \mathit{in}[S]
\qquad
\mathit{in}[B] = \mathit{use}[B] \cup (\mathit{out}[B] - \mathit{def}[B])
$$

Começando de conjuntos vazios e aplicando as equações até nada mudar, chega-se à menor solução.

### Exemplo resolvido

`int i = 0; int s = 0; while (i < 3) { s = s + i; i = i + 1; } print(s);`

```mermaid
flowchart TD
    B0["B0<br/>i = 0<br/>s = 0"] --> L1["L1<br/>if i >= 3 goto L2"]
    L1 --> B2["B2<br/>s = s + i<br/>i = i + 1<br/>goto L1"]
    B2 --> L1
    L1 --> L2["L2<br/>call print(s)<br/>return"]
```

| Bloco | use | def | in | out |
|---|---|---|---|---|
| B0 | — | i, s | — | i, s |
| L1 | i | — | i, s | i, s |
| B2 | s, i | s, i | i, s | i, s |
| L2 | s | — | s | — |

A primeira rodada dá $`\mathit{in}[L2] = \{s\}`$ e $`\mathit{in}[B2] = \{s, i\}`$; depois
$`\mathit{out}[L1] = \{s, i\}`$, e assim por diante até uma rodada não mudar nada. Depois do laço só `s`
está viva: `i` pode ficar num registrador que o `print` reaproveita.

### Custo

Cada rodada visita todos os blocos; uma variável só pode ser acrescentada a um conjunto, então o número
de rodadas é limitado pelo número de variáveis vezes o número de blocos, e é pequeno na prática quando
os blocos são visitados do último para o primeiro.

## Otimização

Uma otimização muda o código sem mudar o que o programa faz. As daqui são clássicas e simples.

- **Dobramento de constantes** calcula uma operação cujos operandos são constantes: `t1 = 3 * 4` vira
  `t1 = 12`. Ele precisa calcular como o alvo calcula: em 32 bits que dão a volta, com divisão em direção
  ao zero, e não pode dobrar uma divisão por zero, que tem de continuar um erro de execução.
- **Propagação de constantes e de cópias** trocam uma leitura de `x` por 7 depois de `x = 7`, ou por `y`
  depois de `x = y`, até `x` (ou `y`) ser escrita de novo. Dentro de um bloco básico isso é uma só
  passada para a frente; entre blocos, precisa de uma análise de fluxo de dados, já que outro caminho pode
  trazer outro valor.
- **Identidades algébricas**: $x + 0 = x$, $x \cdot 1 = x$, $x \cdot 0 = 0$, $x - x = 0$, $x / 1 = x$,
  $x \bmod 1 = 0$.
- **Eliminação de subexpressões comuns** por numeração de valores: dentro de um bloco, lembra qual
  variável guarda `a * b`; um segundo `a * b`, sem nenhum operando mudado, vira uma cópia dessa variável.
- **Eliminação de código morto** remove uma atribuição a uma variável que não está viva depois dela, a
  menos que a instrução faça outra coisa: uma chamada, ou uma divisão que pode parar o programa.
- **Código inalcançável e saltos**: blocos que nenhum caminho alcança somem; um salto para um salto vai
  ao fim da cadeia; um salto para a instrução seguinte some.

Os passes alimentam uns aos outros, então rodam em rodadas até nenhum mudar nada.

### Exemplo resolvido

```text
per_night = 60 * 60 / 1200        fold:  t1 = 3600; per_night = 3
twice = beetles * per_night + 7   fold:  t2 = beetles * 3; twice = t2 + 7
again = beetles * per_night + 7   fold:  t3 = beetles * 3;   cse: t3 = t2
                                  rodada seguinte, fold: again = t2 + 7;   cse: again = twice
                                  dce: t1, per_night e t3 nunca são lidos
```

## Seleção de instruções

Cada instrução do código intermediário vira uma sequência curta de RISC-V, escolhida pela forma dos
operandos:

| Código de três endereços | RISC-V |
|---|---|
| `x = y + 5` | `addi x, y, 5` (uma constante de 12 bits é um imediato) |
| `x = y + 5000` | `li t, 5000` e depois `add x, y, t` |
| `x = y < z` | `slt x, y, z` |
| `x = y >= z` | `slt x, y, z` e depois `xori x, x, 1` |
| `x = y == z` | `xor x, y, z` e depois `seqz x, x` |
| `if y > z goto L` | `blt z, y, L` (operandos trocados: não há `bgt` no conjunto base) |
| `x = y / z` | `beqz z, erro` e depois `div x, y, z` |
| `x = @g` | `la t, g` e depois `lw x, 0(t)` |

O registrador `zero` faz as vezes da constante 0 sem custo. Toda sequência lê os seus operandos antes de
escrever o resultado, então o resultado pode ficar no registrador de um operando lido pela última vez.

## A convenção de chamada e o quadro

Funções compiladas separadamente combinam por onde passam argumentos e resultados e quais registradores
uma chamada pode destruir. No RISC-V:

| Registradores | Papel | Salvos por |
|---|---|---|
| `a0`–`a7` | os oito primeiros argumentos; `a0` o resultado | quem chama, se precisar deles |
| `ra` | o endereço de retorno, escrito por `jal` | a função chamada, se ela fizer chamadas |
| `t0`–`t6` | temporários | quem chama, se precisar deles |
| `s0`–`s11` | registradores salvos; `s0` também é o ponteiro de quadro | a função chamada, se os usar |
| `sp` | o ponteiro de pilha, múltiplo de 16 | a função chamada o restaura |

Cada chamada ganha um **quadro** na pilha, feito pelo prólogo e desfeito pelo epílogo:

```text
           ┌──────────────────────┐  ← s0 (o sp de quem chamou); argumentos 9, 10, … acima dele
 s0 − 4    │ ra                   │
 s0 − 8    │ o s0 de quem chamou  │
 s0 − 12…  │ registradores s      │
           │ variáveis derramadas │
 sp + 0…   │ argumentos de saída  │  ← sp
           └──────────────────────┘
```

```text
prólogo:  addi sp, sp, -F;  sw ra, F-4(sp);  sw s0, F-8(sp);  addi s0, sp, F;  sw s1, -12(s0) …
epílogo:  lw s1, -12(s0) …; lw ra, F-4(sp);  lw s0, F-8(sp);  addi sp, sp, F;  ret
```

A regra que importa para a alocação: um valor que precisa sobreviver a uma chamada ou vive num
registrador `s`, que a função chamada devolve intacto, ou é salvo por quem chama em volta da chamada.

## Alocação de registradores por varredura linear

Há mais valores que registradores. A alocação decide quais valores vivem em registradores e quais são
**derramados** (spill) para o quadro. A [coloração de grafos](../../algorithms-and-data-structures/notes/graph-colouring.pt-BR.md) constrói o grafo dos valores vivos ao mesmo
tempo e o colore com $k$ registradores; a varredura linear é um esquema mais barato que trabalha com
intervalos.

### Como funciona

1. Numere as instruções. Cada variável ganha um **intervalo de vida** $[\mathit{start}, \mathit{end}]$,
   da primeira escrita à última leitura, a partir da vivacidade de cada ponto. Ler no ponto $2i$ e
   escrever no ponto $2i+1$ deixa um resultado reaproveitar o registrador de um operando que morre na
   mesma instrução.
2. Ordene os intervalos pelo início. Mantenha os **ativos**, os que têm registrador, ordenados pelo fim.
3. Para cada intervalo: expire os ativos com $\mathit{end} < \mathit{start}$, liberando os registradores;
   se houver um registrador livre, pegue-o; se não, entre os ativos e o novo, derrame o que termina por
   último, e dê o registrador dele ao novo se ele era um ativo.
4. Uma variável derramada vive numa palavra do quadro; cada uso a carrega num registrador de rascunho,
   cada escrita a guarda de volta.

A heurística de derramar o intervalo que termina por último libera um registrador pelo maior tempo. Uma
variável viva através de uma chamada só recebe registradores `s`, então as chamadas não precisam salvar
nada em volta delas.

### Exemplo resolvido

```text
0  c = a + b      a, b chegam em a0, a1: os intervalos deles começam na entrada, ponto -1
1  d = c * a
2  t1 = d - b
3  return t1
```

| Variável | Intervalo (pontos) |
|---|---|
| a | −1 a 2 |
| b | −1 a 4 |
| c | 1 a 2 |
| d | 3 a 4 |
| t1 | 5 a 6 |

Com dois registradores, `t0` e `t1`: `a` recebe `t0` e `b` recebe `t1`. No ponto 1, `c` precisa de um e
nenhum está livre; `b` termina em 4, depois de `c` (2), então `b` é derramada e `c` fica com `t1`. No
ponto 3, `a` e `c` terminaram e `d` fica com `t0`; no ponto 5, `d` terminou e `t1` fica com `t0`. Só `b`
toca a memória.

### Custo

Depois da ordenação, cada intervalo é visitado uma vez e comparado com no máximo $k$ ativos, então a
varredura custa $O(n \log n + n k)$ para $n$ intervalos e $k$ registradores, contra o grafo da coloração,
que pode ter $O(n^2)$ arestas. O preço é que um intervalo é derramado inteiro, mesmo onde há um
registrador livre em parte dele.

## Erros comuns

- Dobrar com a aritmética da linguagem do próprio compilador, em 64 bits, quando o alvo tem 32.
- Dobrar `x / 0` em alguma coisa, ou remover uma divisão morta por uma variável: o erro de execução some.
- Propagar uma constante através de um rótulo: outro caminho até o bloco pode trazer outro valor.
- Manter um valor vivo através de uma chamada num registrador `t`: a função chamada pode sobrescrevê-lo.
- Escrever o resultado de uma sequência antes de ler todos os operandos, quando o resultado divide um
  registrador com um deles.
- Esquecer que `sp` precisa continuar múltiplo de 16, ou restaurar `s0` antes de ler por ele os
  registradores salvos.

## Confira

1. Traduza `x = (a + b) * (a + b) - c` para código de três endereços e aplique `cse` e `fold` à mão;
   confira com `tatuc opt --text`.
2. Por que o `fold` deixa `greedy = 5` fora do laço em `examples/pantry.tatu`? Que análise o levaria para
   dentro?
3. Em `int f(int x) { int y = g(x); return x + y; }`, por que `x` fica com `s1` e não com `t0`? Confira com
   `tatuc alloc`.
4. Com `--registers 2`, quais variáveis de `examples/pantry.tatu` são derramadas, e por que essas?
   Confira com `tatuc alloc --registers 2 --steps`.
5. Escreva o código de desvio de `if (a || b && c) { … }` com o corpo vindo logo em seguida.

## Referências

- AHO, A. V.; LAM, M. S.; SETHI, R.; ULLMAN, J. D. *Compiladores: princípios, técnicas e ferramentas*. 2.
  ed. Pearson Addison Wesley, 2008. Capítulo 6, sobre código intermediário: código de três endereços e a
  tradução do fluxo de controle; capítulo 7, sobre ambientes de execução e registros de ativação;
  capítulo 8, sobre geração de código: blocos básicos, grafos de fluxo, a otimização de blocos básicos e
  a alocação de registradores; capítulo 9, sobre análise de fluxo de dados e variáveis vivas.
- POLETTO, M.; SARKAR, V. Linear scan register allocation. *ACM Transactions on Programming Languages and
  Systems*, 21(5), 1999. DOI 10.1145/330249.330250. O algoritmo do alocador.
- PATTERSON, D. A.; HENNESSY, J. L. *Computer organization and design RISC-V edition*. 2. ed. Morgan
  Kaufmann/Elsevier, 2021. Chamadas de procedimento, os registradores e a pilha do RISC-V.

A lista completa está nas [referências de compiladores](../../docs/references/compilers.md).
