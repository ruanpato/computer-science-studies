[English](decidability.md) · **Português**

# Máquinas de Turing, decidibilidade e o problema da parada

Uma máquina de Turing é um autômato finito que pode voltar na fita e escrever nela. Essa pequena mudança é a
última: nenhuma máquina que alguém tenha construído computa mais. Este texto define as máquinas, mostra uma
que roda todas as outras, e depois a usa para demonstrar que algumas perguntas sobre programas não têm
programa que as responda, a começar por "este aqui para algum dia?".

**Antes de ler:** [Gramáticas livres de contexto e autômatos com pilha](context-free-grammars.pt-BR.md),
para as linguagens que uma pilha reconhece, e o que é uma demonstração por contradição.
**Neste repositório:** o [simulador de máquinas de Turing](../turing-machines/README.pt-BR.md), cujo comando
`tm` roda todos os exemplos abaixo; os nomes de arquivo em `examples/` são os do simulador.

## Máquinas de Turing

Uma *máquina de Turing* é $M = (Q, \Sigma, \Gamma, \delta, q_0, q_{\text{accept}}, q_{\text{reject}})$:
estados $Q$, um alfabeto de entrada $\Sigma$, um alfabeto da fita $\Gamma \supset \Sigma$ com um símbolo
branco $\sqcup \in \Gamma \setminus \Sigma$, um estado inicial e dois estados que param a máquina, e

```math
\delta : Q \times \Gamma \to Q \times \Gamma \times \{ L, S, R \}
```

A fita não tem fim. No início, ela tem a palavra, com brancos em todo o resto, e a cabeça está no primeiro
símbolo. $\delta(q, a) = (p, b, d)$ diz: no estado $q$ com $a$ sob a cabeça, escreva $b$, mova a cabeça para
a esquerda, para a direita ou não a mova, e vá para o estado $p$.

Uma *configuração* é o estado, a fita e o lugar da cabeça. Escreva $`u\,q\,v`$ para a fita $uv$ no estado $q$
com a cabeça no primeiro símbolo de $v$. Um passo é uma relação entre configurações:
$`u\,q\,a\,v \vdash u\,b\,p\,v`$ quando $\delta(q, a) = (p, b, R)$, e assim por diante. A máquina aceita uma
palavra quando chega a $q_{\text{accept}}$, rejeita quando chega a $q_{\text{reject}}$, e há um terceiro
desfecho, que os autômatos finitos não têm: **ela nunca para**.

### Exemplo resolvido

`examples/anbncn.tm` aceita $`\{ a^n b^n c^n \mid n \geq 0 \}`$, que nenhuma gramática livre de contexto gera.
Cada rodada risca uma letra de cada tipo:

```text
next:    em a, escreva X e vá para find-b
find-b:  ande para a direita sobre a e Y; em b, escreva Y e vá para find-c
find-c:  ande para a direita sobre b e Z; em c, escreva Z e vá para back
back:    ande para a esquerda até o último X, um passo para a direita, e next
next:    em Y não sobrou nenhum a: confira que só vêm Y e Z, e aceite
```

Um estado e um símbolo sem regra param a máquina, e ela rejeita. Em `aabbcc`:

```math
\text{next}\,aabbcc \vdash X\,\text{find-b}\,abbcc \vdash Xa\,\text{find-b}\,bbcc \vdash XaY\,\text{find-c}\,bcc \vdash \cdots
\vdash X\,\text{next}\,aYbZc \vdash \cdots \vdash XXYYZZ\,\text{dry}\,\sqcup
```

`tm run --trace examples/anbncn.tm aabbcc` imprime as 24 configurações.

### Custo

Cada uma das $n$ rodadas anda por uma parte da fita de tamanho $O(n)$: $O(n^2)$ passos. Os autômatos finitos
do primeiro texto leem cada símbolo uma vez.

### No código

O [machine.go](../turing-machines/machine.go) tem `Machine` e o formato de texto, e `(*Machine).Run`, em
[run.go](../turing-machines/run.go), o laço dos passos.

## Mais fitas, o mesmo poder

Uma máquina com $k$ fitas tem uma cabeça em cada uma, e
$`\delta : Q \times \Gamma^k \to Q \times \Gamma^k \times \{L, S, R\}^k`$. Ela é mais fácil de programar, às
vezes é mais rápida, e não reconhece nada de novo.

**Por quê.** Uma fita pode guardar $k$ delas, uma depois da outra, com uma marca entre elas e com o símbolo
sob cada cabeça marcado. Para fazer um passo, a máquina de uma fita passa por tudo para recolher os $k$
símbolos marcados, e passa de novo para mudá-los. Se a máquina de $k$ fitas faz $t$ passos, com $t$ pelo
menos igual ao tamanho da palavra, ela usa no máximo $O(t)$ células, e a outra faz $O(t)$ passos para cada
um deles:

$$
t \text{ passos com } k \text{ fitas} \quad\longrightarrow\quad O(t^2) \text{ passos com uma}
$$

### Exemplo resolvido

Duas máquinas transformam $w$ em $`w\#w`$. `examples/copy.tm` tem uma fita e leva as letras uma a uma, com uma
ida até o fim e uma volta para cada. `examples/copy-two-tapes.tm` escreve a palavra na segunda fita enquanto
a lê, volta, e a escreve na primeira. `tm steps` conta:

| tamanho da palavra | uma fita | duas fitas |
|---|---|---|
| 2 | 21 | 9 |
| 4 | 55 | 15 |
| 8 | 171 | 27 |
| 16 | 595 | 51 |
| $n$ | $2n^2 + 5n + 3$ | $3n + 3$ |

O mesmo vale para outros acréscimos: fitas com fim de um lado, fitas de duas dimensões, escolhas como nos
autômatos não determinísticos, ou a memória de um computador. Para cada um se mostrou que reconhece as
mesmas linguagens. A **tese de Church–Turing** diz que isso não é coincidência: tudo o que se pode computar
seguindo uma lista finita de regras exatas pode ser computado por uma máquina de Turing. Ela não é um
teorema, porque "seguir regras exatas" não tem outra definição. Daqui em diante, um algoritmo em palavras
basta para dizer que uma máquina existe.

## Uma máquina é uma palavra

Uma máquina é um texto finito, e um texto pode ser escrito em uma fita. `tm encode` numera os estados, os
símbolos e os movimentos, e escreve cada regra como cinco números:

```math
\delta(q_i, a_j) = (q_k, a_l, d_m) \qquad\leadsto\qquad 0^i\, 1\, 0^j\, 1\, 0^k\, 1\, 0^l\, 1\, 0^m
```

com $11$ entre duas regras e $111$ no fim. Escreva $\langle M \rangle$ para o código de $M$, e
$\langle M, w \rangle$ para esse código seguido do código de uma palavra.

A **máquina universal** $U$ lê $\langle M, w \rangle$ e faz o que $M$ faz em $w$. Turing construiu uma no
artigo que definiu as máquinas. O programa e os seus dados estão na mesma fita, como estão na memória de um
computador.

### Como funciona

A de `examples/universal.tm` tem cinco fitas e 34 estados:

| Fita | O que guarda |
|---|---|
| 1 | o código, que não muda |
| 2 | as células à esquerda da cabeça de $M$, como uma pilha com a mais próxima no topo |
| 3 | as células à direita dela, do mesmo jeito |
| 4 | o estado de $M$, como $0^i$ |
| 5 | o símbolo sob a cabeça de $M$, como $0^j$ |

```text
ponha a palavra na fita 3, leve o primeiro símbolo dela para a fita 5, e escreva o estado 1 na fita 4
repita:
    se a fita 4 tem o estado 2, aceite; se tem o estado 3, rejeite
    procure no código uma regra cujos dois primeiros números são os das fitas 4 e 5; sem nenhuma, rejeite
    copie o terceiro número dela para a fita 4 e o quarto para a fita 5
    mova: para a direita, ponha a fita 5 no topo da fita 2 e leve o topo da fita 3 para a fita 5; para a esquerda, o contrário
```

As duas pilhas são a fita de $M$ aberta na cabeça. Uma pilha vazia dá um branco, já que a fita não tem fim.
Isso também diz por que duas pilhas valem tanto quanto uma fita, e uma, a de um autômato com pilha, não
vale.

### Exemplo resolvido

`tm universal examples/unary-addition.tm 11+1`. A máquina soma números escritos em uns; o código dela e o da
palavra ocupam 145 símbolos. Diretamente, ela aceita depois de 10 passos com `111` na fita. A máquina
universal aceita depois de 2.199, com os mesmos três uns nas suas fitas, em código.

### Custo

Para cada passo de $M$, $U$ passa pelo código uma vez e copia dois números: um fator constante, que depende
de $M$ e não de $w$.

### No código

`Encode` e `DecodeUniversal`, em [encode.go](../turing-machines/encode.go). Os testes rodam milhares de
máquinas aleatórias diretamente e pela máquina universal, e comparam o último estado e a última fita.

## Reconhecível e decidível

Uma máquina *reconhece* a linguagem das palavras que aceita. Ela a *decide* quando, além disso, para em toda
palavra. Uma linguagem é

- **reconhecível** quando alguma máquina a reconhece: para uma palavra da linguagem, a resposta sim chega
  algum dia;
- **decidível** quando alguma máquina a decide: para toda palavra, a resposta chega algum dia.

O tatu de `examples/coffee.tm` anda para a direita até achar um `c`. Ele reconhece as palavras que têm um e
não as decide: em um corredor sem café, ele anda para sempre. A linguagem é decidível mesmo assim, por outra
máquina, que para no fim da palavra. *Decidível* fala de uma linguagem, e quer dizer que ao menos uma
máquina faz isso direito.

**Teorema.** Uma linguagem $L$ é decidível se e somente se $L$ e o seu complemento $\overline{L}$ são
reconhecíveis.

**Demonstração.** Uma máquina que decide $L$ também decide $\overline{L}$, com as respostas trocadas, e
decidir é reconhecer. Na outra direção, seja $M$ uma máquina que reconhece $L$ e $M'$ uma que reconhece
$\overline{L}$. Em uma palavra $w$, faça um passo de $M$, um de $M'$, um de $M$, e assim por diante. A
palavra está em uma das duas linguagens, e uma das máquinas aceita algum dia; responda sim se for $M$, e não
se for $M'$. $\blacksquare$

Rodar uma até o fim e depois a outra não serviria: a primeira pode nunca parar.

| Linguagem | |
|---|---|
| $`\{ \langle A, w \rangle \mid A \text{ é um AFD que aceita } w \}`$ | decidível: rode-o |
| $`\{ \langle A, B \rangle \mid A, B \text{ são AFD com as mesmas palavras} \}`$ | decidível: minimize os dois |
| $`\{ \langle G, w \rangle \mid G \text{ é uma gramática que gera } w \}`$ | decidível: CYK |
| $`A_{TM} = \{ \langle M, w \rangle \mid M \text{ aceita } w \}`$ | reconhecível, não decidível |
| $\overline{A_{TM}}$ | nem reconhecível |

$A_{TM}$ é reconhecida pela máquina universal. A próxima seção demonstra que nada a decide.

## O argumento da diagonal

**Teorema.** $A_{TM}$ não é decidível.

**Demonstração.** Suponha que uma máquina $H$ a decide. Em $\langle M, w \rangle$, $H$ sempre para, e aceita
exatamente quando $M$ aceita $w$. Com $H$ como peça, construa uma máquina $D$:

```text
D, em ⟨M⟩:
    rode H em ⟨M, ⟨M⟩⟩         # M aceita o próprio código?
    se H aceita, rejeite; se H rejeita, aceite
```

$D$ para em todo código, porque $H$ para. Ela aceita $\langle M \rangle$ exatamente quando $M$ não aceita
$\langle M \rangle$. Agora dê a $D$ o próprio código:

$$
D \text{ aceita } \langle D \rangle \iff D \text{ não aceita } \langle D \rangle
$$

Isso é impossível, e todo passo depois do primeiro estava certo. Logo, $H$ não existe. $\blacksquare$

### Por que é uma diagonal

Liste as máquinas, $M_1, M_2, M_3, \dots$, uma por linha, e os códigos delas, um por coluna. Em cada lugar,
escreva o que a máquina da linha diz sobre o código da coluna. $D$ lê a diagonal e responde o contrário:

$$
\begin{array}{c|cccc}
 & \langle M_1 \rangle & \langle M_2 \rangle & \langle M_3 \rangle & \cdots \\
\hline
M_1 & \textbf{sim} & \text{sim} & \text{não} & \\
M_2 & \text{não} & \textbf{não} & \text{sim} & \\
M_3 & \text{sim} & \text{sim} & \textbf{sim} & \\
\vdots & & & & \ddots \\
\hline
D & \text{não} & \text{sim} & \text{não} & \cdots
\end{array}
$$

$D$ difere de $M_1$ na primeira coluna, de $M_2$ na segunda, e de $M_i$ na coluna $i$. Ela é diferente de
toda máquina de uma lista que tem todas as máquinas, e por isso não é uma máquina. Cantor usou a mesma
tabela para demonstrar que os números reais não podem ser listados.

### Exemplo resolvido

`tm diagonal` preenche a tabela para cinco máquinas pequenas de `examples/diagonal/`, nos códigos reais
delas:

```text
            ⟨anything⟩  ⟨even⟩  ⟨nothing⟩  ⟨seeker⟩  ⟨thirds⟩
  ───────────────────────────────────────────────────────────
  anything  yes         yes     yes        yes       yes
  even      no          no      yes        no        yes
  nothing   no          no      no         no        no
  seeker    ?           ?       ?          ?         ?
  thirds    yes         no      yes        no        no
  D         no          yes     yes        yes       yes
```

A linha de *seeker* é onde um programa deixa de conseguir preencher a tabela. Essa máquina procura `1111`,
que nenhum código tem, e anda para sempre. Depois de um milhão de passos, o `tm` não tem veredito, e escreve
`?`. Para $D$, ele toma o `?` como "nunca aceita", o que aqui está certo, como uma pessoa consegue ver. $H$
seria um programa que acerta todo `?` de toda máquina, e o teorema diz que não há nenhum.

## O problema da parada

```math
HALT = \{ \langle M, w \rangle \mid M \text{ para em } w \}
```

**Teorema.** $HALT$ é reconhecível e não é decidível.

**Demonstração.** Ela é reconhecida pela máquina universal, mudada para aceitar também quando $M$ rejeita.
Suponha que $R$ a decide. Então isto decide $A_{TM}$:

```text
em ⟨M, w⟩:
    rode R em ⟨M, w⟩
    se R diz que M não para, rejeite
    rode M em w até ela parar, e responda o que ela responder
```

A última linha sempre termina, já que $R$ disse que sim. Mas $A_{TM}$ não é decidível, e por isso $R$ não
existe. $\blacksquare$

Isto é uma **redução**: uma solução para $HALT$ daria uma para $A_{TM}$. Para demonstrar que um problema é
indecidível, reduza um problema já sabidamente indecidível *a* ele, e não o contrário.

### O que um simulador pode fazer

O teorema fala de um só programa para todas as máquinas. Partes do problema estão ao alcance de um programa,
e o `tm` responde de três jeitos:

- **Parou.** O veredito é certo.
- **Uma configuração voltou.** A máquina é determinística, e fará para sempre o que fez desde então.
  `examples/pacing.tm` dá um passo para a direita e um para a esquerda; o `tm` diz que a configuração do
  passo 2 volta no passo 4, e que ela nunca para.
- **O limite de passos acabou.** Nada se sabe. O tatu sem café vai para um lugar novo a cada passo, e
  nenhuma configuração volta.

Uma máquina que não usa mais de $s$ células tem um número finito de configurações,
$|Q| \cdot s \cdot |\Gamma|^s$ com uma fita, e depois desse número de passos uma delas tem de ter voltado.
Então, com um limite para a memória, a parada é decidível, em princípio; o número é enorme, e é nesse
sentido que o teorema também importa para computadores de memória finita.

### Quanto tempo uma máquina pode levar?

Entre as máquinas de $n$ estados e dois símbolos que param quando começam em uma fita vazia, seja $S(n)$ o
maior número de passos. Os números crescem depressa: a máquina de `examples/busy-beaver-4.tm` leva 107
passos, e a de `examples/busy-beaver-5.tm`, com um estado a mais, 47.176.870.

**Nenhum programa computa $S$**, nem qualquer função maior do que ela. Com um, a parada em uma fita vazia
seria decidível: rode a máquina por $S(n)$ passos; se ela não parou, não para nunca. E a parada em uma fita
vazia é tão difícil quanto $HALT$, já que uma máquina pode começar escrevendo a sua palavra, e pode se virar
com dois símbolos escrevendo os outros como blocos deles. Essas máquinas são chamadas de *busy beavers*,
castores ocupados.

## Perguntas sobre o que os programas fazem

**Teorema de Rice.** Seja $P$ uma propriedade das linguagens reconhecíveis que algumas têm e outras não.
Então $`\{ \langle M \rangle \mid L(M) \text{ tem } P \}`$ não é decidível.

**Demonstração.** Suponha que a linguagem vazia não tem $P$; se tiver, use a propriedade contrária. Seja $T$
uma máquina cuja linguagem a tem. Dado $\langle M, w \rangle$, escreva o código desta máquina:

```text
M', em x:
    rode M em w
    se M aceita w, rode T em x e responda o que ela responder
```

Se $M$ aceita $w$, a linguagem de $M'$ é a de $T$, e tem $P$. Se não, $M'$ não aceita nada, e não tem. Uma
máquina que decidisse $P$ decidiria $A_{TM}$. $\blacksquare$

Repare no que a demonstração não faz: ela nunca roda $M'$. Ela escreve o código dela, o que qualquer
programa consegue fazer.

Assim, nenhum programa consegue dizer, para todo programa, se ele aceita alguma coisa, se aceita uma dada
palavra, ou se faz o mesmo que outro. As propriedades do *texto* de uma máquina são outra história: se ela
tem mais de dez estados é fácil de dizer. Se ela para em até mil passos também, porque isso fala de uma
parte finita da execução.

As perguntas indecidíveis do texto anterior também vêm daqui. A execução de uma máquina, escrita como uma
sequência de configurações, pode ser vigiada por uma gramática livre de contexto que gera todos os textos
que *não* são uma execução válida que aceita. Essa gramática gera todas as palavras exatamente quando a
máquina não aceita nada, e por isso nada decide se uma gramática gera toda palavra, ou se duas gramáticas
têm a mesma linguagem.

**Além do reconhecível.** $\overline{A_{TM}}$ não é reconhecível: se fosse, $A_{TM}$ e o seu complemento
seriam, e, pelo teorema sobre os dois, $A_{TM}$ seria decidível. Para "este programa nunca aceita esta
palavra" não há um método geral que ao menos diga sim nos casos em que é verdade.

```mermaid
flowchart TD
    subgraph all["todas as linguagens"]
        subgraph rec["reconhecíveis: A_TM, HALT"]
            subgraph dec["decidíveis: a^n b^n c^n"]
                subgraph cf["livres de contexto: parênteses balanceados"]
                    reg["regulares: identificadores, números"]
                end
            end
        end
        out["não reconhecíveis: o complemento de A_TM"]
    end
```

Há uma quantidade enumerável de máquinas, já que cada uma é uma palavra finita, e uma não enumerável de
linguagens. Quase toda linguagem está na caixa de fora.

## Erros comuns

- Ler "indecidível" como "ninguém achou um jeito ainda". É uma demonstração de que não há jeito, para
  nenhuma máquina, nunca.
- Ler "indecidível" como "impossível para cada programa". Cada pergunta $\langle M, w \rangle$ sozinha tem
  uma resposta, e para muitas máquinas ela é fácil de demonstrar. O que não existe é um só programa para
  todas.
- Decidir $HALT$ rodando a máquina e esperando: isso a reconhece. Não há um momento para parar de esperar e
  dizer não.
- Tomar um tempo esgotado por um veredito. Um limite de passos diz "ainda não".
- Uma redução na direção errada. Escrever $A_{TM}$ em termos do problema novo demonstra algo; escrever o
  problema novo em termos de $A_{TM}$ não.
- Usar o teorema de Rice em uma propriedade do código, ou do número de passos. Ele fala só da linguagem.

## Verifique se entendeu

1. Siga `examples/unary-addition.tm` em `1+1` à mão, e depois confira com `tm run --trace`. Por que ela
   apaga um 1 no fim?
2. Crie uma máquina que aceita $`\{ ww \mid w \in \{a, b\}^* \}`$, com uma fita ou duas. Como os passos
   crescem com o tamanho?
3. Mude `examples/coffee.tm` para que ela decida a sua linguagem. O que ela precisa perceber?
4. Rode `tm encode --table examples/diagonal/nothing.tm` e leia as regras de volta a partir do código.
5. Demonstre que, se $A$ e $B$ são reconhecíveis, $A \cup B$ também é. Por que não basta rodar uma máquina e
   depois a outra?
6. $`\{ \langle M \rangle \mid M \text{ aceita alguma palavra em até 100 passos} \}`$ é decidível? O teorema
   de Rice se aplica?
7. Na demonstração sobre $A_{TM}$, onde importa que $H$ sempre pare? Repita a construção com a máquina
   universal no lugar de $H$, e diga o que $D$ faz no próprio código.

Outros sete, resolvidos passo a passo, estão em
[Computabilidade: exercícios resolvidos](../exercises/computability.pt-BR.md).

A próxima pergunta é quanto tempo um problema decidível leva:
[NP-completude, SAT e reduções](np-completeness.pt-BR.md).

## Referências

- SIPSER, M. Introduction to the Theory of Computation. 3. ed. Cengage Learning, 2012. Máquinas de Turing,
  decidibilidade, o argumento da diagonal e reduções.
- DAVIS, M. D.; SIGAL, R.; WEYUKER, E. J. Computability, Complexity, and Languages. 2. ed. Academic Press, 1994.
  Os mesmos resultados a partir de programas em vez de máquinas, com um programa universal.
- TURING, A. M. On Computable Numbers, with an Application to the Entscheidungsproblem. *Proceedings of the
  London Mathematical Society*, s2-42(1), 1937. DOI 10.1112/plms/s2-42.1.230. As máquinas, a universal e o
  primeiro problema indecidível.
- RICE, H. G. Classes of recursively enumerable sets and their decision problems. *Transactions of the
  American Mathematical Society*, 74(2), 1953. DOI 10.1090/S0002-9947-1953-0053041-6. O teorema de Rice.
- RADO, T. On Non-Computable Functions. *Bell System Technical Journal*, 41(3), 1962. DOI
  10.1002/j.1538-7305.1962.tb00480.x. Os castores ocupados.
