[English](README.md) · **Português**

# Back end: código de três endereços, otimização e RISC-V

A última etapa do compilador deste repositório. Ela recebe a árvore sintática anotada que a
[análise semântica](../semantic-analysis/README.pt-BR.md) constrói para um programa Tatu, traduz a árvore
em código de três endereços, melhora esse código com quatro passes de otimização, dá a cada valor um
registrador ou um lugar no quadro de pilha por varredura linear e escreve assembly RV32IM que segue a
convenção de chamada do RISC-V. O comando `tatuc` mostra cada etapa, roda o resultado no RARS, compara-o
com o interpretador da análise semântica e grava os acessos à memória de uma execução no formato do
[simulador de cache](../../computer-organization/cache-simulator/README.pt-BR.md). A
[referência de Tatu](../tatu-language/README.pt-BR.md) define a linguagem, tem mais programas de exemplo e
compara o código deste back end com as mesmas rotinas escritas à mão. O
[interpretador de Scheme](../../programming-languages/scheme-interpreter/README.pt-BR.md) roda programas do
outro jeito: avalia a árvore e não traduz nada.

| | |
|---|---|
| Área | [Compiladores](../README.pt-BR.md) |
| Linguagem e ferramentas | Go 1.27, só a biblioteca padrão; RARS 1.6 e `rars-trace`; o simulador de cache, em Python |
| Roda em | `riscv` |

O trabalho é em Go, como o front end e a análise semântica, para importá-los como pacotes. Ele roda na
imagem `riscv` porque os testes de ponta a ponta precisam do compilador, do RARS e do simulador de cache
num só lugar: essa imagem tem o RARS e o Python, e o Go ao lado deles.

## O que pede

O back end do compilador, da árvore anotada até um assembly que roda:

- Definir um código de três endereços e gerá-lo a partir da árvore anotada.
- Escrever uma otimização simples, como o dobramento de constantes ou a remoção de código morto, com uma
  opção que a desliga.
- Gerar assembly RISC-V: quadros de pilha, a convenção de chamada, expressões e fluxo de controle.
- Dar registradores aos valores com um esquema simples e derramá-los (spill) na pilha quando não houver
  registradores bastantes.
- Rodar os programas gerados num simulador de RISC-V de linha de comando e no Ripes.
- Gravar os acessos à memória de uma execução no formato que o simulador de cache lê.
- Seguir um programa da fonte, passando pelo código de três endereços, até o assembly.

## Como rodar

### Num contêiner

Da raiz do repositório (veja o [guia de execução](../../docs/running.pt-BR.md) para a primeira configuração):

```sh
./run compilers/back-end test     # gofmt, go vet, todos os testes, e os programas rodando no RARS
./run compilers/back-end demo     # um passeio por todos os comandos, sem entrada
./run compilers/back-end run path examples/pantry.tatu      # um programa, etapa por etapa
./run compilers/back-end run run examples/tunnels.tatu      # compila e roda no RARS
./run compilers/back-end run trace --cache examples/pantry.tatu   # um traço de memória, reproduzido na cache
./run compilers/back-end shell    # abre um shell na mesma imagem
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos. `./run <pasta> run` inicia o `tatuc` e
acrescenta os seus próprios argumentos, daí o `run run`.

### Nativamente

O módulo precisa da análise semântica, do front end, do gerador de analisadores léxicos e do conjunto de
autômatos ao lado dele, como neste repositório: o seu `go.mod` aponta para eles com linhas `replace`.
Sem o RARS, todo comando que não roda um programa funciona, e os testes que rodam o RARS são pulados.

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | Go 1.27 ou mais novo; para `run`, `check`, `trace` e `counts`: Java, o jar do RARS 1.6 e os dois scripts abaixo | `cd compilers/back-end && go test ./... && go run ./cmd/tatuc demo` |
| macOS | o mesmo (`brew install go openjdk`) | `cd compilers/back-end && go test ./... && go run ./cmd/tatuc demo` |
| Windows | o mesmo (`winget install GoLang.Go`), e um shell que rode os scripts, como o Git Bash | `cd compilers\back-end; go test ./...; go run ./cmd/tatuc demo` |

O `tatuc` procura dois comandos no `PATH`: `rars`, que roda `java -jar rars1_6.jar nc` com os seus
argumentos, e `rars-trace`, compilado de
[containers/riscv/RarsTrace.java](../../containers/riscv/RarsTrace.java) como o
[Containerfile da riscv](../../containers/riscv/Containerfile) o compila. Os comandos nativos não foram
rodados: a máquina onde este trabalho foi escrito não tem Go fora dos contêineres.

### Comandos

```text
tac FILE         o código de três endereços, otimizado (--no-opt: como gerado a partir da árvore)
opt FILE         o código antes e depois do otimizador, lado a lado, e cada mudança que ele fez
cfg FILE         os blocos básicos de cada função, as suas arestas e variáveis vivas (--dot: Graphviz)
alloc FILE       o intervalo de vida de cada variável e o registrador ou a posição na pilha que ela recebeu (--steps)
asm FILE         o assembly RISC-V (-o FILE: grava num arquivo)
path FILE        todas as etapas, da fonte ao assembly
stats FILE...    instruções do código de três endereços e do assembly, com e sem o otimizador
run FILE         compila, roda no RARS e imprime o que o programa imprime; o código de saída é o do programa
check FILE...    roda no RARS compilado de quatro jeitos, e o código de três endereços, contra o interpretador
trace FILE       grava os acessos à memória de uma execução (-o FILE; --cache: reproduz no simulador de cache)
counts FILE...   instruções executadas, leituras e escritas de dados, com e sem o otimizador
```

| Opção | Significado |
|---|---|
| `--no-opt` | sem otimização: a opção que desliga o otimizador (o mesmo que `--passes none`) |
| `--passes LIST` | os passes a rodar, separados por vírgula: `fold`, `cse`, `dce`, `jumps`; `all`, o padrão, ou `none` |
| `--registers N` | deixa o alocador usar só N dos seus 14 registradores, de 0 a 14, para vê-lo derramar |
| `--no-comments` | sem o código de três endereços como comentário no assembly |
| `--text TEXT` | lê o programa da linha de comando em vez de um arquivo |
| `--no-color` | sem cores; a variável `NO_COLOR` faz o mesmo |

Os erros saem com código 1 (um programa com erros, ou uma comparação que difere) ou 2 (uma linha de
comando errada) e dizem o que fazer em seguida; `run` sai com o código do programa. Os programas de
exemplo estão em [examples](examples/), nos [exemplos da análise semântica](../semantic-analysis/examples/)
e nos [exemplos do front end](../front-end/examples/); os três conjuntos vêm embutidos no `tatuc`, então um
nome como `examples/winter.tatu` que não está no disco é lido deles.

| Exemplo | O que mostra |
|---|---|
| [pantry.tatu](examples/pantry.tatu) | um laço, uma chamada, uma global, uma constante a dobrar: o programa seguido abaixo |
| [leftovers.tatu](examples/leftovers.tatu) | trabalho para cada passe: constantes, uma soma calculada duas vezes, valores que ninguém lê, um desvio que nunca roda |
| [crowded.tatu](examples/crowded.tatu) | uma função de nove parâmetros e muitos valores vivos ao mesmo tempo: argumentos na pilha e spills |
| [tunnels.tatu](examples/tunnels.tatu) | recursão, uma global mudada por chamadas, `||`, e um resultado de `main` que vira o código de saída |
| [crumbs.tatu](examples/crumbs.tatu) | uma divisão por zero durante a execução |

## Código de três endereços

Cada instrução faz uma coisa com no máximo três endereços: dois operandos e um resultado. Um endereço é
uma constante, uma variável da fonte (uma local ou um parâmetro) ou um temporário, `t1`, `t2`, … que o
gerador cria para um valor sem nome. As globais vivem na memória, e duas instruções as movem.

| Instrução | Significado |
|---|---|
| `x = y op z` | `op` é `+ - * / %` ou uma comparação, `== != < <= > >=`, que dá 1 ou 0 |
| `x = -y`, `x = !y` | negação; `!` de um bool, 1 ou 0 |
| `x = y` | cópia |
| `x = @g`, `@g = y` | carrega e guarda uma global |
| `L:`, `goto L` | um rótulo e um salto |
| `if y rel z goto L` | um salto condicional sobre uma comparação |
| `x = call f(a, b)`, `call f(a, b)` | uma chamada, com os argumentos como operandos; `print` também é uma chamada |
| `return y`, `return` | sai da função |

A tradução segue a árvore um nó de cada vez ([tac/gen.go](tac/gen.go)). Um operador ganha um temporário
novo, exceto no topo de uma atribuição, onde o resultado vai direto para a variável:
`int rooms = 2 + 3 * 4;` vira `t1 = 3 * 4` e `rooms = 2 + t1`. Nada é calculado durante a tradução; isso
é trabalho do otimizador. As condições viram código de desvio: uma comparação salta para onde a condição
manda, `&&` e `||` saltam por cima do operando da direita quando o da esquerda decide, `!` troca os dois
destinos, e um `if` ou um `while` cai no código que roda quando a condição vale. `&&` e `||` usados como
valor são código de desvio que termina escrevendo 1 ou 0.

[tac/run.go](tac/run.go) executa código de três endereços, e [tac/flow.go](tac/flow.go) divide cada
função em blocos básicos, liga-os num grafo de fluxo de controle e calcula quais variáveis estão vivas
em cada ponto.

## O otimizador

Quatro passes ([opt/passes.go](opt/passes.go)), rodados em rodadas até que uma rodada não mude nada:

| Passe | O que faz |
|---|---|
| `fold` | dobramento de constantes com propagação de constantes e de cópias dentro de cada bloco básico: depois de `x = 7`, uma leitura de `x` é 7 até `x` mudar; uma operação sobre constantes vira o seu valor, calculado como o RISC-V calcula; `x + 0`, `x * 1`, `x * 0`, `x - x`, `x / 1` e `x % 1` se simplificam; um desvio sobre constantes vira um salto ou some |
| `cse` | eliminação de subexpressões comuns dentro de cada bloco básico: o segundo `a * b` sobre operandos que não mudaram vira uma cópia do primeiro |
| `dce` | eliminação de código morto: uma atribuição cujo valor nenhum caminho lê some, pela análise de vivacidade; uma chamada fica e só esquece o resultado; uma divisão por variável fica, porque pode parar o programa |
| `jumps` | blocos que nenhum caminho alcança somem; um salto para um return vira o return; um salto para um salto vai direto ao destino final; um salto para a instrução seguinte some; depois, os rótulos que nenhum salto cita |

`--no-opt` desliga todos, e `--passes` escolhe alguns. `tatuc opt` mostra cada função antes e depois,
lado a lado, e cada mudança com o seu passe e a sua rodada:

```text
$ tatuc opt examples/leftovers.tatu
  …
  round 1 fold  per_night = t1 / 1200  →  per_night = 3
  round 1 fold  t2 = beetles * per_night  →  t2 = beetles * 3
  round 1 fold  t3 = beetles * per_night  →  t3 = beetles * 3
  round 1 fold  if 1 <= 2 goto L2  →  goto L2
  round 1 cse   t3 = beetles * 3  →  t3 = t2
  round 1 dce   removed per_night = 3, never read
  round 1 jumps removed the block B4, which no path reaches (1 instruction)
  round 2 fold  again = t3 + 7  →  again = t2 + 7
  round 2 cse   again = t2 + 7  →  again = twice
  …
changes by pass: fold 11, cse 2, dce 7, jumps 5; 27 instructions → 18
```

## O back end RISC-V

### Seleção de instruções

[riscv/emit.go](riscv/emit.go) escreve uma sequência curta para cada instrução do código de três
endereços, e o código como comentário acima dela. Uma constante que cabe em 12 bits vai num imediato
(`addi`, `slti`), 0 é o registrador `zero`, e qualquer outra constante é carregada com `li`. `<` é `slt`,
`>` é `slt` com os operandos trocados, `>=` e `<=` acrescentam `xori … 1`, `==` e `!=` são `xor` (ou
`addi` com a constante negada) seguido de `seqz` ou `snez`. Um desvio usa `beq`, `bne`, `blt` ou `bge`,
com os operandos trocados para `>` e `<=`. `*`, `/` e `%` são `mul`, `div` e `rem` da extensão M. O
RISC-V divide por zero sem exceção, então uma divisão por qualquer coisa que não seja uma constante
diferente de 0 vem precedida de `beqz divisor, …`, que escreve a mensagem do interpretador,
`3:19: runtime error: division by zero`, na saída de erro e sai com código 1.

Os nomes do programa ganham um prefixo, para que uma função chamada `add` ou uma global chamada `sp` não
sejam confundidas com uma instrução ou um registrador: `fn_` para uma função, `g_` para uma global; os
rótulos de uma função terminam com o nome dela, `L3_main`.

### A convenção de chamada e o quadro

O código segue a convenção padrão do RISC-V: os oito primeiros argumentos em `a0`–`a7`, os outros na
pilha, o resultado em `a0`, o endereço de retorno em `ra`; `s0`–`s11` são salvos pela função que os usa,
`t0`–`t6` e `a0`–`a7` podem ser sobrescritos por uma chamada. Cada função tem um quadro cujo tamanho é
múltiplo de 16 bytes, com `s0` apontando para o topo dele, que é o `sp` de quem chamou:

```text
s0 + 4·(k−8)   o argumento k, para k ≥ 8, escrito por quem chama no fundo do próprio quadro
s0 − 4         ra
s0 − 8         o s0 de quem chamou
s0 − 12 …      os registradores salvos que esta função usa
   …           as variáveis derramadas, uma palavra cada
sp + 0 …       os argumentos depois do oitavo das chamadas que esta função faz
```

`main` é chamada por três instruções no topo de `.text`, e o resultado dela, ou 0, vira o código de
saída, pela chamada de sistema `exit` (93).

### Alocação de registradores

O alocador ([riscv/alloc.go](riscv/alloc.go)) distribui 14 registradores: `t0`–`t2` e `s1`–`s11`.
`t3`–`t6` são de rascunho para valores derramados e endereços, `a0`–`a7` levam argumentos e resultados,
`s0` é o ponteiro de quadro. Ele trabalha por varredura linear:

1. A análise de vivacidade dá a cada variável um intervalo, da primeira escrita à última leitura. A
   instrução de índice $i$ lê no ponto $2i$ e escreve no ponto $2i+1$, então um valor lido pela última
   vez pode passar o seu registrador para o resultado da mesma instrução.
2. Uma variável viva através de uma chamada de função só pode receber um registrador salvo, já que a
   função chamada pode sobrescrever `t0`–`t6`; `print` não é uma chamada assim, ela só usa `a0` e `a7`.
3. Os intervalos são visitados pelo início. Os que terminaram liberam os seus registradores; o novo
   intervalo recebe um registrador livre, um temporário primeiro.
4. Quando nenhum registrador serve, o intervalo que termina por último, entre os ativos que poderiam
   ceder o registrador e o novo, é derramado: ele vive no quadro durante todo o seu intervalo, e cada uso
   o carrega num registrador de rascunho.

`--registers N` restringe o alocador aos N primeiros de `t0, t1, t2, s1, …, s11`, de modo que
`--registers 0` põe toda variável no quadro; os testes de ponta a ponta rodam com 14, 2 e 0.

## Um programa, da fonte ao assembly

A despensa do tatu, [examples/pantry.tatu](examples/pantry.tatu). `tatuc path` imprime todas as etapas;
aqui estão elas, com o que acontece em cada uma.

```text
// The armadillo eats from its pantry, night after night, until the pantry is empty.
int pantry = 20;

int appetite(int night) {
    return night % 3 + 1;
}

void main() {
    int night = 0;
    int greedy = 2 * 2 + 1;
    while (pantry > 0) {
        night = night + 1;
        int bites = appetite(night);
        if (bites * 2 > greedy) {
            bites = bites - 1;
        }
        pantry = pantry - bites;
    }
    print(night, pantry);
}
```

**1. A árvore anotada.** A análise semântica diz o que cada nome é: `pantry` é a global do slot 0,
`night`, `greedy` e `bites` são locais de `main`, `night` em `appetite` é um parâmetro. Ela já sabe que
`2 * 2 + 1` vale 5, mas a tradução não usa isso: o dobramento fica com o otimizador.

```text
├── Local greedy  type=int  slot=1
│   └── Add  type=int  value=5
│       ├── Mul  type=int  value=4
…
├── While  returns=false
│   ├── Gt  type=bool
│   │   ├── Name pantry  type=int  of=global pantry (slot 0)
│   │   └── Number 0  type=int  value=0
```

**2. O código de três endereços, como gerado.** O laço testa no topo, `L1`, e salta para fora, `L2`,
quando `pantry > 0` falha, então a condição é escrita negada: `if t2 <= 0 goto L2`. O `if` salta por cima
do seu bloco para `L3` quando `bites * 2 > greedy` falha. Cada leitura de `pantry` é um carregamento,
já que uma chamada pode tê-la mudado.

```text
global @pantry = 20

function appetite(night): int
    t2 = night % 3
    t1 = t2 + 1
    return t1

function main(): void
    night = 0
    t1 = 2 * 2
    greedy = t1 + 1
L1:
    t2 = @pantry
    if t2 <= 0 goto L2
    night = night + 1
    bites = call appetite(night)
    t3 = bites * 2
    if t3 <= greedy goto L3
    bites = bites - 1
L3:
    t5 = @pantry
    t4 = t5 - bites
    @pantry = t4
    goto L1
L2:
    t6 = @pantry
    call print(night, t6)
    return
```

**3. O otimizador.** Três mudanças: `t1 = 2 * 2` dobra para 4, o 4 se propaga para a instrução seguinte
do mesmo bloco, que dobra para `greedy = 5`, e `t1`, que ninguém mais lê, some.

```text
  fold  t1 = 2 * 2  →  t1 = 4
  fold  greedy = t1 + 1  →  greedy = 5
  dce   removed t1 = 4, never read
```

`greedy` continua uma variável: o 5 não é levado para dentro do laço, porque o laço é outro bloco básico
e o `fold` trabalha dentro de um só. É uma limitação deste otimizador, dita abaixo.

**4. Registradores.** `night` e `greedy` estão vivas através da chamada a `appetite`, então recebem
registradores salvos, `s1` e `s2`; os outros valores nunca atravessam uma chamada e dividem `t0` e `t1`.

```text
  variable  kind       live   across a call  lives in
  ───────────────────────────────────────────────────
  night     local      0–17   yes            s1
  greedy    local      1–14   yes            s2
  t2        temporary  3–4                   t0
  bites     local      6–12                  t0
  t3        temporary  7–8                   t1
  t5        temporary  11–12                 t1
  t4        temporary  12–13                 t0
  t6        temporary  16–17                 t0
frame: 16 bytes; saved registers: s1 s2; spilled words: 0; words for arguments: 0
```

**5. O assembly.** `appetite` é uma folha: o parâmetro chega em `a0` e o resultado sai em `a0`. `main`
salva `s1` e `s2` no seu quadro, porque os usa, e os restaura antes do `ret`. `t2 <= 0` vira
`bge zero, t0`, com os operandos trocados; `bites * 2` carrega o 2 no registrador de rascunho `t4`. O
código de três endereços é o comentário acima de cada sequência.

```text
fn_appetite:  # function appetite(night): int
    # frame 16 bytes: ra -4(s0), s0 -8(s0)
    # variables: night t0, t2 t0, t1 t0
    addi sp, sp, -16             # prologue: make the frame
    sw ra, 12(sp)
    sw s0, 8(sp)
    addi s0, sp, 16              # s0 points to the top of the frame
    mv t0, a0                    # parameter night
    # t2 = night % 3
    li t4, 3
    rem t0, t0, t4
    # t1 = t2 + 1
    addi t0, t0, 1
    # return t1
    mv a0, t0
Lret_appetite:  # epilogue
    lw ra, 12(sp)
    lw s0, 8(sp)
    addi sp, sp, 16
    ret

fn_main:  # function main(): void
    # frame 16 bytes: ra -4(s0), s0 -8(s0), s1 -12(s0), s2 -16(s0)
    # variables: night s1, greedy s2, t2 t0, bites t0, t3 t1, t5 t1, t4 t0, t6 t0
    addi sp, sp, -16             # prologue: make the frame
    sw ra, 12(sp)
    sw s0, 8(sp)
    addi s0, sp, 16              # s0 points to the top of the frame
    sw s1, -12(s0)
    sw s2, -16(s0)
    # night = 0
    li s1, 0
    # greedy = 5
    li s2, 5
L1_main:
    # t2 = @pantry
    la t6, g_pantry
    lw t0, 0(t6)
    # if t2 <= 0 goto L2
    bge zero, t0, L2_main
    # night = night + 1
    addi s1, s1, 1
    # bites = call appetite(night)
    mv a0, s1
    jal ra, fn_appetite
    mv t0, a0
    # t3 = bites * 2
    li t4, 2
    mul t1, t0, t4
    # if t3 <= greedy goto L3
    bge s2, t1, L3_main
    # bites = bites - 1
    addi t0, t0, -1
L3_main:
    # t5 = @pantry
    la t6, g_pantry
    lw t1, 0(t6)
    # t4 = t5 - bites
    sub t0, t1, t0
    # @pantry = t4
    la t6, g_pantry
    sw t0, 0(t6)
    # goto L1
    j L1_main
L2_main:
    # t6 = @pantry
    la t6, g_pantry
    lw t0, 0(t6)
    # call print(night, t6)
    mv a0, s1
    li a7, 1                     # print an int
    ecall
    li a0, 32                    # a space
    li a7, 11                    # print a character
    ecall
    mv a0, t0
    li a7, 1                     # print an int
    ecall
    li a0, 10                    # a new line
    li a7, 11
    ecall
    # return
Lret_main:  # epilogue
    lw s1, -12(s0)
    lw s2, -16(s0)
    lw ra, 12(sp)
    lw s0, 8(sp)
    addi sp, sp, 16
    ret
```

O arquivo começa com o segmento de dados, `g_pantry: .word 20`, e as três instruções que chamam `main` e
saem. **6. A execução.** `tatuc run examples/pantry.tatu` imprime `12 0`: doze noites, e a despensa
vazia.

## Rodando os programas

### No RARS

`tatuc run` grava o assembly num arquivo temporário e roda `rars ae2 se3 me 20000000 program.s`: o RARS
sem janela, código de saída 2 quando o programa não monta e 3 num erro do simulador, as mensagens dele
na saída de erro, e no máximo vinte milhões de instruções. `tatuc check` roda um programa no RARS
compilado de quatro jeitos, com e sem o otimizador, com todos os registradores, dois e nenhum, e o código
de três endereços antes e depois do otimizador, e compara cada um com o interpretador da análise
semântica:

```text
$ tatuc check examples/winter.tatu
examples/winter.tatu — the interpreter of the semantic analysis: exit status 0
  way                                what it shows  same
  ──────────────────────────────────────────────────────
  three-address code, as generated   exit status 0  ✔
  three-address code, optimised      exit status 0  ✔
  RARS, optimised                    exit status 0  ✔
  RARS, not optimised                exit status 0  ✔
  RARS, optimised, 2 registers       exit status 0  ✔
  RARS, not optimised, no registers  exit status 0  ✔
what each printed:
1 0 -20
2 5
3 0 -20
4 5
18
```

### No Ripes

O [Ripes](https://github.com/mortbopet/Ripes) é um simulador gráfico de RISC-V que desenha o caminho de
dados de um processador; ele tem janela e não roda no contêiner. Para abrir um programa nele:

1. Grave o assembly num arquivo: `./run compilers/back-end run asm -o build/pantry.s examples/pantry.tatu`
   o põe em `compilers/back-end/build/pantry.s`.
2. No Ripes, escolha um processador com a extensão M: *Select Processor*, e marque `M` em *ISA Exts.*,
   já que o código usa `mul`, `div` e `rem`.
3. Cole o arquivo no editor de assembly da aba *Editor*, que o monta conforme ele muda, e rode-o pela
   aba *Processor*.

O código usa as chamadas de sistema 1 (imprime um int), 11 (imprime um caractere) e 93 (sai com um
código), que a [lista do Ripes 2.0](https://github.com/mortbopet/Ripes/blob/master/docs/ecalls.md) tem,
e, só depois de uma divisão por zero, a 64 (escreve na saída de erro), que essa lista não tem; da versão
2.1 em diante, o Ripes lista as suas chamadas em *Help → System calls*. Os programas rodaram só no RARS:
nenhum foi aberto no Ripes para este trabalho, então estes passos foram escritos a partir da
documentação do Ripes e ficam para conferir à mão.

### Traços de memória e o simulador de cache

`tatuc trace` roda o programa com o `rars-trace`, que escreve uma linha por acesso à memória no formato
do [simulador de cache](../../computer-organization/cache-simulator/traces/README.pt-BR.md): `I` para uma
busca de instrução, `R` para uma leitura de dado, `W` para uma escrita de dado, o endereço e o tamanho.
`--cache` reproduz o traço no simulador, com a cache padrão dele, de 1 KiB, quatro vias e blocos de 16
bytes:

```text
$ tatuc trace --cache examples/pantry.tatu
12 0
✔ build/traces/pantry.trace: 519 accesses: 425 instruction fetches, 54 data reads (28 on the stack), 40 data writes (28 on the stack)
$ python3 -m cachesim run build/traces/pantry.trace
Cache: 1 KiB, 16-byte blocks, 4-way set-associative: 16 sets of 4 lines
Policies: LRU replacement, write-back with write-allocate
…
Accesses
  access       count  hits  misses  hit rate  miss rate
  fetches (I)    425   408      17   96.00 %     4.00 %
  reads (R)       54    53       1   98.15 %     1.85 %
  writes (W)      40    38       2   95.00 %     5.00 %
  total          519   499      20   96.15 %     3.85 %

Misses by cause
  cause       misses     share
  compulsory      20  100.00 %
  …
```

Sem `--cache`, `tatuc trace` diz como reproduzir o arquivo a partir da raiz do repositório:
`./run computer-organization/cache-simulator run run ../../compilers/back-end/build/traces/pantry.trace`.
Os traços são gravados em `build/` e não ficam no repositório.

## Conceitos

- **Código de três endereços.** Um código linear em que cada instrução tem no máximo um operador e três
  endereços; ele dá nome a cada valor intermediário, que é do que um otimizador e um alocador de
  registradores precisam.
- **Código de desvio.** Uma condição é traduzida em saltos para o código que ela escolhe, então `&&` e
  `||` pulam o operando da direita sem calcular um bool.
- **Blocos básicos e vivacidade.** Um bloco básico roda da primeira à última instrução; a análise de
  vivacidade, uma análise de fluxo de dados para trás, diz quais valores ainda podem ser lidos em cada
  ponto.
- **Otimização local.** Dobramento de constantes, propagação de constantes e de cópias e numeração de
  valores dentro de um bloco; eliminação de código morto na função inteira.
- **Seleção de instruções.** Cada operação vira as instruções RISC-V que a calculam, com imediatos onde a
  constante cabe.
- **Alocação de registradores por varredura linear.** Intervalos de vida visitados em ordem, com o que
  termina mais longe derramado quando faltam registradores; cada intervalo é visitado uma vez, contra no
  máximo tantos intervalos ativos quantos são os registradores.
- **Convenção de chamada e quadros.** Quem salva qual registrador, por onde passam argumentos e
  resultados, e como cada chamada monta e desfaz o seu quadro.

A explicação completa está em [Geração de código: código de três endereços, otimização e RISC-V](../notes/code-generation.pt-BR.md).

## Testes

- **Código de três endereços** ([tac/tac_test.go](tac/tac_test.go)): o código de cada construção,
  calculado à mão: temporários, globais, `&&` e `||` como valor e como condição, laços, `else if`, duas
  locais de mesmo nome, chamadas como comando, `while (true)`; os blocos básicos e as variáveis vivas de
  um laço; as funções auxiliares das instruções. Cada exemplo rodado como código de três endereços
  imprime o que o interpretador da análise semântica imprime.
- **O otimizador** ([opt/opt_test.go](opt/opt_test.go)): cada passe sozinho, sobre código em que o seu
  efeito é conhecido, entre eles uma divisão por 0 que precisa ficar e um valor que não pode atravessar um
  bloco. **Uma comparação com uma referência**: 400 programas aleatórios, rodados como código de três
  endereços antes do otimizador, depois de cada passe sozinho e depois de todos, imprimem o que o
  interpretador imprime e param com o mesmo erro de execução. Uma segunda rodada dos passes não muda nada.
- **O back end** ([riscv/riscv_test.go](riscv/riscv_test.go)): a varredura linear numa função calculada
  à mão; os registradores das variáveis vivas através de uma chamada; **uma propriedade** de toda
  alocação de 80 programas aleatórios com 0, 1, 2, 3, 5 e 14 registradores: duas variáveis vivas ao mesmo
  tempo nunca dividem um registrador, nenhuma viva através de uma chamada fica em `t0`–`t2`, e todo
  registrador salvo usado é salvo; as instruções escolhidas para cada operação e desvio; a convenção de
  chamada com nove argumentos; nomes que parecem registradores; um quadro grande demais.
- **De ponta a ponta** ([check/check_test.go](check/check_test.go)): os nove programas de exemplo do
  compilador, compilados com e sem o otimizador e com 14, 2 e 0 registradores, rodam no RARS e imprimem o
  que o interpretador imprime, com o mesmo erro de execução e o mesmo código de saída; o mesmo vale para
  16 programas aleatórios; o traço de uma execução tem o formato do simulador de cache, que o reproduz e
  conta o mesmo número de acessos; o otimizador faz `leftovers.tatu` executar menos instruções.
- **Traços** ([sim/sim_test.go](sim/sim_test.go)): o formato, os comentários, endereços em decimal e
  erros; as contagens de um traço.
- **Programas aleatórios** ([internal/randprog](internal/randprog/randprog.go)): 300 deles passam pela
  análise semântica, e uma semente sempre dá o mesmo programa.
- **Comando** ([internal/cli/cli_test.go](internal/cli/cli_test.go)): cada comando, cores e `NO_COLOR`,
  as mensagens e o código de saída dos erros. `TestDemo` toca a demonstração, cujos catorze passos falham
  quando a saída não é o que descrevem.

```sh
./run compilers/back-end test
```

O `test.sh` define `TATUC_REQUIRE_RARS`, para que, na imagem, a falta do RARS faça os testes falharem em
vez de serem pulados.

## Limitações

- `fold` e `cse` olham dentro de um bloco básico: uma constante atribuída antes de um laço, como
  `greedy` na despensa, não é levada para dentro dele. Não há propagação global de constantes,
  otimização de laços nem expansão de funções em linha.
- `cse` não reaproveita o carregamento de uma global: uma chamada pode mudar qualquer global, e o passe
  não acompanha quais.
- O alocador derrama um intervalo inteiro: uma variável derramada é carregada antes de cada uso mesmo
  onde haveria um registrador livre em parte do intervalo. Os intervalos não têm buracos, e não há
  coalescência de cópias, então `x = y` é um `mv` mesmo onde `x` e `y` poderiam dividir um registrador.
- Toda função salva `ra` e `s0`, mesmo uma folha que não chama ninguém.
- Um quadro tem no máximo 2032 bytes, o máximo que os imediatos de 12 bits do prólogo alcançam; um maior
  é um erro. Um desvio alcança 4 KiB, então uma função de mais de umas mil instruções pode não montar.
- O código é escrito para o RARS: as chamadas de sistema dele e o início no topo de `.text`. Ele não foi
  rodado no Ripes, e uma divisão por zero usa uma chamada de sistema que o Ripes 2.0 não lista.
- `print` escreve cada número com uma chamada de sistema própria; a saída não tem buffer.
- Os comandos nativos não foram rodados; os testes e a demonstração rodaram na imagem.

## Além do trabalho

- **Quatro passes em vez de um.** Além do dobramento de constantes, a eliminação de subexpressões
  comuns, a eliminação de código morto pela vivacidade e a limpeza dos saltos; `--passes` liga ou
  desliga cada um.
- **Uma comparação com o interpretador.** `tatuc check` roda um programa de seis jeitos e compara cada um
  com o interpretador da análise semântica, e os testes fazem isso para cada exemplo e para programas
  aleatórios, que [internal/randprog](internal/randprog/randprog.go) escreve.
- **Contagem de instruções com e sem o otimizador.** `tatuc stats` conta as instruções escritas;
  `tatuc counts` conta as instruções executadas, a partir do traço:

  ```text
  $ tatuc counts examples/leftovers.tatu examples/pantry.tatu
    program                  optimiser  instructions run  data reads  data writes  stack accesses  stack bytes
    ──────────────────────────────────────────────────────────────────────────────────────────────────────────
    examples/leftovers.tatu  off                     188          18           15              30           32
                             on            155 (−17.6 %)          18           15              30           32
    examples/pantry.tatu     off                     428          54           40              56           24
                             on             425 (−0.7 %)          54           40              56           24
  ```

- **Spills sob encomenda.** `--registers N` encolhe o banco de registradores, e `tatuc alloc --steps`
  conta cada decisão da varredura linear.
- **O grafo de fluxo de controle para o Graphviz.** `tatuc cfg --dot examples/pantry.tatu | dot -Tsvg`
  desenha os blocos básicos, com o caminho que cai de cada desvio tracejado.
- **Erros de execução.** Uma divisão por zero para o programa compilado com a mensagem e a posição que o
  interpretador dá.
- **O traço na cache.** `tatuc trace --cache` reproduz a execução no simulador de cache da área de
  organização de computadores.
- **Uma demonstração.** `./run compilers/back-end demo` toca catorze passos, do código de três endereços
  até a cache, sem entrada.

## Referências

- AHO, A. V.; LAM, M. S.; SETHI, R.; ULLMAN, J. D. Compiladores: princípios, técnicas e ferramentas. 2. ed.
  Pearson Addison Wesley, 2008. Veja as [referências de compiladores](../../docs/references/compilers.md).
- POLETTO, M.; SARKAR, V. Linear scan register allocation. ACM Transactions on Programming Languages and
  Systems, 21(5), 1999.
- PATTERSON, D. A.; HENNESSY, J. L. Computer organization and design RISC-V edition. 2. ed. Morgan
  Kaufmann/Elsevier, 2021. Veja as [referências de organização de computadores](../../docs/references/computer-organization.md).
