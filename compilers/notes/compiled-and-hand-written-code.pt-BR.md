[English](compiled-and-hand-written-code.md) · **Português**

# Código compilado e código escrito à mão, medidos

A mesma rotina, uma vez escrita por uma pessoa e outra por um compilador simples, faz o mesmo trabalho com números
diferentes de instruções, quadros e acessos à memória. Contá-los mostra o que cada decisão do compilador custa, e como
ler números que parecem discordar, como uma taxa de acerto maior ao lado de mais faltas.

**Antes de ler:** [Geração de código](code-generation.pt-BR.md), para quadros, a convenção de chamada e a alocação de
registradores; [RISC-V: acesso à memória, recursão e a pilha](../../computer-organization/notes/riscv-memory-and-recursion.pt-BR.md);
[Memória cache](../../computer-organization/notes/cache-memory.pt-BR.md), para acertos e faltas.
**Neste repositório:** [Tatu: referência da linguagem e programas de exemplo](../tatu-language/README.pt-BR.md) mede o
fatorial e os números de Stirling; as rotinas à mão estão nos
[triângulos de Stirling](../../computer-organization/stirling-triangles/README.pt-BR.md) e nos
[exercícios de RISC-V](../../computer-organization/riscv/README.pt-BR.md).

## O que contar

| Medida | O que diz | Como é tirada |
|---|---|---|
| instruções escritas | o tamanho do código, e quanto ele ocupa da cache de instruções | as instruções de máquina entre dois rótulos |
| instruções executadas | o trabalho; com uma instrução por ciclo, o tempo | as buscas de instrução de um traço |
| leituras e escritas | a pressão sobre a memória | os acessos a dados de um traço |
| quadro e pilha | a memória de cada chamada, e o ponto mais fundo | o que o prólogo subtrai de `sp`, e o seu menor valor |
| acertos e faltas | quantos acessos passam da cache | o traço reproduzido num simulador |

A primeira é **estática**, uma propriedade do texto. As outras são **dinâmicas**, propriedades de uma execução com uma
entrada. Uma rotina pode ser mais longa e executar menos: o fatorial que o compilador escreve é mais curto que o feito à
mão com o seu `multiply`, 21 instruções contra 26, e executa pouco mais da metade.

Para comparar duas versões, todo o resto tem que ser igual: o mesmo algoritmo, a mesma entrada e a mesma saída. Os laços
que chamam a rotina e imprimem nunca são bem iguais, então ajuda contar a rotina à parte. Um traço permite isso: uma busca
é da rotina quando o endereço está entre o rótulo dela e o seguinte, e um acesso a dados é da instrução buscada antes
dele.

## Contar uma recursão pelos tipos de chamada

Numa recursão, as instruções executadas são uma soma sobre as chamadas, e as chamadas são de poucos tipos. Cada tipo
segue um caminho pelo código, cujo comprimento pode ser contado numa listagem.

### Exemplo resolvido

$`S(n, k) = k\,S(n-1, k) + S(n-1, k-1)`$, com 1 quando $k = n$ e 0 quando $k = 0$. A rotina à mão tem três caminhos:

| Tipo de chamada | O caminho à mão | Comprimento |
|---|---|---:|
| $k = n$ | `beq`, `li`, `ret` | 3 |
| $k = 0$ | `beq`, `blez`, `li`, `ret` | 4 |
| $0 < k < n$ | 3 testes, 5 para montar o quadro, 9 no meio, 5 para desmontar, `ret` | 23 |

A rotina compilada começa com 9 instruções, o prólogo e duas cópias de parâmetros, e termina com 7, o epílogo, em
qualquer caminho:

| Tipo de chamada | O caminho compilado | Comprimento |
|---|---|---:|
| $k = n$ | 9, depois `bne`, `li`, `j`, depois 7 | 19 |
| $k = 0$ | 9, depois `bne`, `bge`, `li`, `j`, depois 7 | 20 |
| $0 < k < n$ | 9, depois 3 testes e 13 no meio, depois 7 | 32 |

Quantas chamadas há de cada tipo não depende do código. O cálculo de $S(n, k)$ termina em $\binom{n-1}{k-1}$ chamadas com
$k = n$ e $\binom{n-1}{k}$ com $k = 0$, que são $\binom{n}{k}$ chamadas que voltam na hora, e uma árvore binária com tantas
folhas tem $\binom{n}{k} - 1$ nós internos. Somando sobre o triângulo de $N$ linhas:

$$
E = 2^N - 1, \qquad Z = 2^N - 1 - N, \qquad R = 2^{N+1} - 2 - N - \frac{N(N+1)}{2}
$$

chamadas com $k = n$, com $k = 0$ e que continuam. Para $N = 8$: 255, 247 e 466, ao todo 968. Então

$$
3 \cdot 255 + 4 \cdot 247 + 23 \cdot 466 = 12471, \qquad 19 \cdot 255 + 20 \cdot 247 + 32 \cdot 466 = 24697,
$$

os dois números que `tatu compare stirling-second` tira dos traços. Para $N$ grande, $E$ e $Z$ ficam perto de $2^N$ e $R$
perto de $2 \cdot 2^N$, então a razão tende a

$$
\frac{19 + 20 + 2 \cdot 32}{3 + 4 + 2 \cdot 23} = \frac{103}{53} \approx 1{,}94.
$$

### No código

`TestCountByHand`, em [measure_test.go](../tatu-language/measure/measure_test.go), confere essas somas para 3, 7 e 11
linhas, e as do fatorial para 12. `tatu beside stirling-second` imprime as duas listagens lado a lado.

## De onde vêm as instruções a mais

**Um quadro montado cedo demais.** A rotina compilada monta o quadro na entrada. À mão, os testes vêm antes, nos
registradores dos argumentos, e o quadro só quando a rotina vai chamar a si mesma. Mais da metade das chamadas volta na
hora, então esta é a maior diferença: 16 das 19 instruções de uma chamada dessas montam e desmontam um quadro que ninguém
usa, ou copiam parâmetros. Os compiladores que fazem melhor chamam isso de *shrink-wrapping*: descem o prólogo até o
primeiro lugar que precisa dele.

```mermaid
flowchart LR
    subgraph à mão
        T1["testar"] -->|"k = n ou k = 0"| R1["voltar"]
        T1 -->|"senão"| P1["montar o quadro"] --> C1["duas chamadas"] --> U1["desmontar o quadro"] --> R1
    end
    subgraph compilado
        P2["montar o quadro"] --> T2["testar"]
        T2 -->|"k = n ou k = 0"| U2["desmontar o quadro"]
        T2 -->|"senão"| C2["duas chamadas"] --> U2 --> R2["voltar"]
    end
```

**Um registrador a mais.** À mão, o primeiro resultado espera em `s2`, e `n - 1` fica no lugar de `n` em `s0`. O compilador
mantém `k`, `n - 1` e o produto em três registradores salvos, e usa `s0` como ponteiro de quadro. Com `ra`, são cinco
palavras para salvar, e não quatro. Quadros são múltiplos de 16 bytes, então uma palavra a mais leva o quadro de 16 para
32.

**Cópias.** `mv a0, s2`, `jal`, `mv t0, a0`: cada argumento e cada resultado passa por um registrador próprio e é copiado para
o da convenção. A soma é calculada em `t0` e depois movida para `a0`. Um alocador que *une* (*coalesces*) dá aos dois lados
de uma cópia o mesmo registrador, e a cópia some.

Nenhuma dessas é uma decisão errada para um compilador simples: cada uma vem de uma regra que está sempre certa, para
qualquer função. Uma pessoa, ou um compilador mais cuidadoso, olha para esta função e vê que a regra pode ser afrouxada.

## O conjunto de instruções faz parte da comparação

O fatorial dos exercícios de RISC-V multiplica com deslocamentos e somas, porque o conjunto base não tem multiplicação.
Ele executa 2611 instruções de $0!$ a $12!$. O compilado, com o `mul` da extensão M, executa 1449. Seria errado dizer que o
compilador ganhou da pessoa: os dois tinham máquinas diferentes. Com `mul`, a versão à mão executa 910:

$$
\underbrace{4 \cdot 13 + 13 \cdot 66}_{\text{à mão}} = 910, \qquad \underbrace{15 \cdot 13 + 19 \cdot 66}_{\text{compilado}} = 1449,
$$

com 13 chamadas que terminam a recursão e $0 + 1 + \dots + 11 = 66$ que continuam. E um `mul` é uma instrução nestas contagens, mas
um multiplicador real costuma levar mais ciclos que um somador, o que uma contagem de instruções não vê.

## Ler taxas de acerto

A taxa de acerto é $h = \text{acertos} / \text{acessos}$. Ela compara caches para um programa. Entre dois programas, o número que
custa tempo é outro:

$$
\text{faltas} = \text{acessos} \cdot (1 - h)
$$

### Exemplo resolvido

Oito linhas do segundo tipo, numa cache com blocos de 16 bytes e quatro linhas por conjunto, com substituição LRU:

| Cache | Versão | Acessos | Taxa de acerto | Faltas |
|---|---|---:|---:|---:|
| 1024 bytes | à mão | 16667 | 99,84 % | 26 |
| 1024 bytes | compilado | 34916 | 99,89 % | 37 |
| 256 bytes | à mão | 16667 | 99,04 % | 160 |
| 256 bytes | compilado | 34916 | 96,25 % | 1308 |

- Em 1024 bytes tudo cabe, e as únicas faltas são o primeiro acesso a cada bloco: 26 blocos de código e pilha contra 37.
  O programa compilado tem a taxa maior porque divide algumas faltas a mais pelo dobro de acessos.
- Em 256 bytes há 16 blocos. As instruções da rotina ocupam 7 ou 8 blocos à mão e 9 ou 10 compiladas, e cada chamada viva
  ocupa cerca de um bloco de pilha à mão e dois compilada. Os blocos em uso num momento, o **conjunto de trabalho**,
  cabem num caso e não no outro, e as faltas diferem por um fator de 8.

Então uma cache menor mostra o que uma maior esconde: o tamanho do código e dos quadros importa quando o conjunto de
trabalho está perto da capacidade.

### Custo

Com um tempo de acerto $t_h$ e uma penalidade $t_m$ por falta, os acessos levam
$\text{acessos} \cdot t_h + \text{faltas} \cdot t_m$. Na cache grande o segundo termo é pequeno, e o programa compilado é umas duas
vezes mais lento só pelos acessos. Na de 256 bytes, com $t_h = 1$ e $t_m = 20$, as somas são $16667 + 3200 = 19867$ e
$34916 + 26160 = 61076$, três vezes.

## Erros comuns

- Comparar programas inteiros e culpar a rotina pelo que os laços e a impressão fazem.
- Comparar taxas de acerto de programas com números diferentes de acessos.
- Contar pseudoinstruções como instruções: `la` são duas instruções de máquina, e `li`, uma ou duas.
- Concluir a partir de uma entrada só. Com 4 linhas a razão é 2,23, porque as chamadas curtas pesam mais; com 12, é 1,95.
- Chamar uma diferença de conjuntos de instruções de diferença de compiladores.

## Confira

1. Quantas instruções cada versão executa só para $S(3, 2)$? São 5 chamadas: de quais tipos?
2. Se o compilador montasse o quadro depois dos testes, com o resto igual, quais seriam os comprimentos dos três
   caminhos? E a razão para $N$ grande?
3. Por que a pilha do triângulo compilado de 8 linhas vai a 288 bytes? Conte os quadros: qual é a chamada mais funda?
4. Mude o exemplo com `tatu compare --size 12 stirling-second` e confira as instruções com as fórmulas.
5. Com uma penalidade de 100 ciclos, o que custa mais ao programa compilado na cache de 256 bytes, os acertos ou as
   faltas?

## Referências

- AHO, A. V.; LAM, M. S.; SETHI, R.; ULLMAN, J. D. *Compiladores: princípios, técnicas e ferramentas*. 2. ed. Pearson
  Addison Wesley, 2008. Capítulo 7, sobre registros de ativação e sequências de chamada; capítulo 8, sobre o custo do
  código gerado e a alocação de registradores.
- PATTERSON, D. A.; HENNESSY, J. L. *Computer organization and design RISC-V edition*. 2nd ed. Morgan Kaufmann/Elsevier,
  2021. Procedimentos e a pilha; desempenho como contagem de instruções, ciclos e tempo; caches e o custo das faltas.

A lista completa está nas [referências de compiladores](../../docs/references/compilers.md).
