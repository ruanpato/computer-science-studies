[English](ngram-language-models.md) · **Português**

# Modelos de linguagem de n-gramas

Um modelo de linguagem dá uma probabilidade a cada frase: "o pato nada na lagoa" deve sair muito mais
provável do que "lagoa na nada pato o". A resposta mais antiga que funciona conta sequências curtas de
palavras, os n-gramas, num texto grande e lê as probabilidades nas contagens. Este texto monta um modelo
assim, mostra por que as contagens cruas falham em texto novo, corrige-as com as suavizações de Laplace e de
Kneser-Ney, e mede o resultado com a perplexidade.

**Antes de ler:** probabilidade condicional, $P(A \mid B) = P(A \cap B)/P(B)$, e logaritmos.
**Neste repositório:** os [modelos de linguagem de n-gramas](../nlp/ngram-models/README.pt-BR.md), cujos
testes conferem cada número deste texto.

## De uma frase a um produto de previsões

Pela regra da cadeia, a probabilidade de uma frase $w_1 w_2 \dots w_m$ é um produto de previsões, cada
palavra dada tudo o que veio antes dela:

$$
P(w_1 \dots w_m) = \prod_{i=1}^{m} P(w_i \mid w_1 \dots w_{i-1}).
$$

Históricos longos quase nunca aparecem duas vezes, então um **modelo de n-gramas** guarda só as últimas
$n - 1$ palavras, a **hipótese de Markov**:

$$
P(w_i \mid w_1 \dots w_{i-1}) \approx P(w_i \mid w_{i-n+1} \dots w_{i-1}).
$$

Um modelo de unigramas ($n = 1$) ignora o histórico; um de bigramas olha uma palavra para trás; um de
trigramas, duas.

### Marcadores de frase

A primeira palavra de uma frase não tem histórico, e nada até aqui diz onde uma frase termina. As duas coisas
se resolvem preenchendo cada frase com $n - 1$ marcadores de início `<s>` e um marcador de fim `</s>`:

```text
modelo de trigramas:  <s> <s> o pato nada </s>
previsões:            P(o | <s> <s>)  P(pato | <s> o)  P(nada | o pato)  P(</s> | pato nada)
```

`</s>` é previsto como qualquer palavra, então as probabilidades de todas as frases, de todos os
comprimentos, somam um. `<s>` nunca é previsto: só é dado.

### O vocabulário

Os **alvos** são as palavras que um modelo pode prever. As palavras vistas menos que um número mínimo de
vezes no treino são trocadas por um token, `<unk>`, que também representa toda palavra de texto novo que o
treino não mostrou. O vocabulário é então as palavras mantidas, `</s>` e `<unk>`, e o tamanho dele se escreve
$|V|$.

## Contar: máxima verossimilhança

A estimativa que torna o texto de treino o mais provável é a frequência relativa, com $h$ o histórico de
$n - 1$ palavras e $c(\cdot)$ uma contagem no texto de treino preenchido:

```math
P_{\mathrm{MLE}}(w \mid h) = \frac{c(h\,w)}{c(h)}, \qquad c(h) = \sum_{w} c(h\,w).
```

### Exemplo resolvido

O corpus tem três frases: *o gato come*, *o pato come*, *o gato dorme*. Com bigramas, o vocabulário é
fechado (toda palavra é conhecida) e tem $|V| = 6$ alvos: come, dorme, gato, o, pato e `</s>`.

| Contexto $h$ | Seguidores e contagens $`c(h\,w)`$ | $c(h)$ |
|---|---|---|
| `<s>` | o 3 | 3 |
| o | gato 2, pato 1 | 3 |
| gato | come 1, dorme 1 | 2 |
| pato | come 1 | 1 |
| come | `</s>` 2 | 2 |
| dorme | `</s>` 1 | 1 |

Então $P(\text{pato} \mid \text{o}) = 1/3$ e $P(\text{gato} \mid \text{o}) = 2/3$. A frase nova *o pato
dorme* recebe

$$
P = \underbrace{\tfrac{3}{3}}_{o \mid \langle s\rangle}\cdot\underbrace{\tfrac{1}{3}}_{pato \mid o}\cdot
\underbrace{\tfrac{0}{1}}_{dorme \mid pato}\cdot\underbrace{\tfrac{1}{1}}_{\langle/s\rangle \mid dorme} = 0,
$$

porque o gato dorme, mas o pato nunca foi visto dormindo. Um único bigrama não visto torna a frase inteira
impossível. Num corpus de verdade a maioria dos bigramas de um texto novo nunca foi vista, então a máxima
verossimilhança é inútil nele: a probabilidade precisa ser **suavizada**, movida do que foi visto para o que
não foi.

## Suavização de Laplace e soma $k$

Finja que todo n-grama possível foi visto $k$ vezes a mais do que foi:

```math
P_{\mathrm{add}\text{-}k}(w \mid h) = \frac{c(h\,w) + k}{c(h) + k\,|V|}.
```

$k = 1$ é a **suavização de Laplace**. No exemplo, $`P(\text{dorme} \mid \text{pato}) = (0 + 1)/(1 + 6) =
1/7`$, e *o pato dorme* recebe

$$
P = \frac{4}{9}\cdot\frac{2}{9}\cdot\frac{1}{7}\cdot\frac{2}{7} = \frac{16}{3969}.
$$

A parte de um contexto que vai para palavras não vistas é $`k\,(|V| - N_{1+}(h\,\cdot))/(c(h) + k|V|)`$, em que
$`N_{1+}(h\,\cdot)`$ é o número de palavras diferentes vistas depois de $h$. Com $|V| = 8000$ e um contexto visto
5 vezes, Laplace dá mais de 99,8% da probabilidade a palavras que nunca vieram depois dele. Por isso, na
comparação do trabalho, Laplace *piora* quando a ordem cresce; um $k$ menor, escolhido no texto de
validação, diminui o estrago, mas não o tira.

## Suavização de Kneser-Ney

### Desconto absoluto

Contagens vistas uma ou duas vezes são infladas pela sorte; contagens de milhares, não. O **desconto
absoluto** subtrai o mesmo número pequeno $d$, entre 0 e 1, de toda contagem que não é zero, e entrega o total
retirado, $`d\,N_{1+}(h\,\cdot)`$, a uma distribuição de ordem mais baixa $P(w \mid h')$, em que $h'$ é $h$ sem a
primeira palavra:

```math
P(w \mid h) = \frac{\max(c(h\,w) - d,\ 0)}{c(h)} + \frac{d\,N_{1+}(h\,\cdot)}{c(h)}\;P(w \mid h').
```

A soma dá um: os primeiros termos somam $`(c(h) - d\,N_{1+}(h\,\cdot))/c(h)`$, e o segundo vale
$`d\,N_{1+}(h\,\cdot)/c(h)`$ vezes uma distribuição que soma um.

### Contagens de continuação

A ordem mais baixa só importa quando a mais alta tem pouco a dizer. Aí a pergunta útil não é quantas vezes
uma palavra aparece, mas **em quantos contextos diferentes** ela aparece. "Paulo" é frequente em jornais
brasileiros, mas quase sempre depois de "São"; como palpite depois de um contexto nunca visto, é fraco. O
Kneser-Ney troca as contagens de toda ordem abaixo da mais alta por **contagens de continuação**:

```math
N_{1+}(\cdot\,h\,w) = \bigl|\{x : c(x\,h\,w) > 0\}\bigr|,
\qquad
P_{\mathrm{cont}}(w \mid h) \text{ usa } N_{1+}(\cdot\,h\,w) \text{ no lugar de } c(h\,w).
```

Para unigramas, $`P_{\mathrm{cont}}(w) \propto N_{1+}(\cdot\,w)`$, o número de palavras diferentes vistas antes de
$w$.

### Kneser-Ney interpolado

Juntando as duas ideias, com $c_{\mathrm{KN}}$ a contagem na ordem mais alta e a contagem de continuação
abaixo dela:

```math
P_{\mathrm{KN}}(w \mid h) = \frac{\max(c_{\mathrm{KN}}(h\,w) - d,\ 0)}{\sum_v c_{\mathrm{KN}}(h\,v)}
+ \frac{d\,\bigl|\{v : c_{\mathrm{KN}}(h\,v) > 0\}\bigr|}{\sum_v c_{\mathrm{KN}}(h\,v)}\;P_{\mathrm{KN}}(w \mid h').
```

A recursão termina na distribuição uniforme $1/|V|$, para que uma palavra nunca vista ainda receba uma parte.
Um contexto nunca visto numa ordem passa tudo para a ordem de baixo.

```mermaid
flowchart LR
    T["nível de trigramas<br/>contagens c(h w)"] -->|"peso d·N1+(h·)/c(h)"| B["nível de bigramas<br/>contagens de continuação N1+(· h w)"]
    B -->|"peso"| U["nível de unigramas<br/>N1+(· w)"]
    U -->|"peso"| Z["uniforme 1/|V|"]
```

### Exemplo resolvido

Bigramas das três frases, $d = 1/2$. As contagens de continuação são $`N_{1+}(\cdot\,w) = 1`$ para o, gato,
pato e dorme, e 2 para come (depois de gato e depois de pato) e `</s>` (depois de come e depois de dorme): 8
no total, sobre 6 palavras diferentes. O nível de unigramas é

```math
P_1(w) = \frac{\max(N_{1+}(\cdot\,w) - \tfrac12,\ 0)}{8} + \frac{\tfrac12 \cdot 6}{8}\cdot\frac{1}{6},
\qquad P_1(\text{pato}) = \tfrac{1}{16} + \tfrac{1}{16} = \tfrac18,\quad P_1(\text{come}) = \tfrac{3}{16} + \tfrac{1}{16} = \tfrac14.
```

Então, para *o pato dorme*:

| Previsão | Contagem descontada | Peso da ordem mais baixa | Resultado |
|---|---|---|---|
| o depois de `<s>` | $(3 - \frac12)/3 = \frac56$ | $\frac12\cdot\frac13\cdot P_1(o) = \frac{1}{48}$ | $\frac{41}{48}$ |
| pato depois de o | $(1 - \frac12)/3 = \frac16$ | $\frac12\cdot\frac23\cdot\frac18 = \frac{1}{24}$ | $\frac{5}{24}$ |
| dorme depois de pato | $0$ | $\frac12\cdot\frac11\cdot\frac18 = \frac{1}{16}$ | $\frac{1}{16}$ |
| `</s>` depois de dorme | $(1 - \frac12)/1 = \frac12$ | $\frac12\cdot\frac11\cdot\frac14 = \frac18$ | $\frac58$ |

$$
P(\text{o pato dorme}) = \frac{41}{48}\cdot\frac{5}{24}\cdot\frac{1}{16}\cdot\frac{5}{8} = \frac{1025}{147456},
$$

mais do que os $16/3969$ de Laplace: o Kneser-Ney tirou menos dos bigramas que viu e deu uma parte razoável
ao cochilo do pato. Com trigramas a recursão tem mais um passo: $P(\text{dorme} \mid \text{o gato})$ é
$\frac14 + \frac12 \cdot P(\text{dorme} \mid \text{gato}) = \frac14 + \frac12\cdot\frac{5}{16} = \frac{13}{32}$.

### Backoff

A forma de **backoff**, a que Kneser e Ney publicaram, mantém a estimativa descontada onde o n-grama foi visto
e usa a ordem mais baixa *só* onde não foi, multiplicada por um peso $\alpha(h)$ escolhido para que o todo
some um:

```math
P_{\mathrm{BO}}(w \mid h) =
\begin{cases}
\dfrac{c(h\,w) - d}{c(h)} & \text{se } c(h\,w) > 0,\\[2ex]
\alpha(h)\,P_{\mathrm{BO}}(w \mid h') & \text{caso contrário,}
\end{cases}
\qquad
\alpha(h) = \frac{d\,N_{1+}(h\,\cdot)/c(h)}{1 - \sum_{w : c(h\,w) > 0} P_{\mathrm{BO}}(w \mid h')}.
```

Depois de *pato* só *come* foi visto: $P(\text{come} \mid \text{pato}) = 1/2$, e
$\alpha = \frac{1/2}{1 - 1/4} = \frac23$, então $P(\text{dorme} \mid \text{pato}) = \frac23\cdot\frac18 = \frac{1}{12}$.
A comparação de Chen e Goodman favorece a forma interpolada, e a comparação do trabalho também, em todas as
ordens.

### Custo

Contar lê cada um dos $N$ tokens uma vez por ordem: tempo $O(nN)$, e memória para cada n-grama distinto de
cada ordem. Uma probabilidade desce os $n$ níveis, $O(n)$ consultas a dicionário. Uma distribuição inteira
sobre o vocabulário, necessária para sortear ou ordenar palavras, custa $`O(n\,|V|)`$.

### No código

`counts.py` preenche as frases e monta, para cada ordem, a tabela de contagens e, abaixo da ordem mais alta,
a tabela de contagens de continuação (`NgramCounts.continuation`). `models.py` tem `MLE`, `AddK` e
`Laplace`, e `KneserNey`, cujo `_level_prob` é a recursão acima e cujo `_alpha_of` é $\alpha(h)$.

## Perplexidade

Um modelo é medido pela probabilidade que dá a um texto que não viu. A **perplexidade** é essa probabilidade,
invertida e normalizada pelo número $N$ de tokens previstos (toda palavra e todo `</s>`):

```math
\mathrm{PP} = P(w_1 \dots w_N)^{-1/N} = \exp\!\Bigl(-\frac{1}{N}\sum_{i=1}^{N} \ln P(w_i \mid h_i)\Bigr) = 2^{H},
```

em que $H$ é a entropia cruzada em bits por token. Um modelo que espalha o palpite igualmente entre $k$
palavras a cada passo tem perplexidade $k$; menor é melhor, e um único zero a torna infinita.

### Exemplo resolvido

*o pato dorme* tem $N = 4$ tokens previstos. Laplace dá $(3969/16)^{1/4} = \sqrt{15{,}75} \approx 3{,}969$,
cerca de 1,99 bit por token; Kneser-Ney dá $(147456/1025)^{1/4} \approx 3{,}463$, cerca de 1,79 bit; a máxima
verossimilhança dá infinito.

### Escolher $k$ e $d$ com justiça

O corpus é embaralhado com uma semente fixa e cortado em **treino** (80%), **validação** (10%) e **teste**
(10%). As contagens vêm do treino; $k$ e $d$ são os valores de uma lista pequena com a menor perplexidade na
validação; a perplexidade relatada é a do teste, que não participou de nenhuma escolha.

## Gerar texto

Um modelo também é uma máquina de escrever: comece do histórico `<s> … <s>`, sorteie a próxima palavra de
$P(\cdot \mid h)$, empurre-a para o histórico e pare em `</s>`.

```text
histórico ← (<s>, …, <s>)          n − 1 marcadores
repita
    p ← P(· | histórico) sobre o vocabulário
    w ← sorteio de p com o gerador da semente
    se w = </s>: pare
    acrescente w à frase e ao histórico
```

Com a mesma semente saem as mesmas frases. Um modelo de máxima verossimilhança só repete n-gramas do texto de
treino; um suavizado também inventa combinações novas, e com trigramas mantém a gramática local, mas perde o
fio depois de poucas palavras.

## Letras em vez de palavras

Nada acima precisa que as unidades sejam palavras. Sobre caracteres, com `_` no lugar do espaço, um modelo de
unigramas é a tabela de frequências de letras e um de bigramas a tabela de pares de letras: a análise de
frequências que quebra uma cifra de substituição, e que um modelo de trigramas de letras pontua melhor ainda. O trabalho
[Quebrar a cifra de substituição](../../security/breaking-substitution/README.pt-BR.md) faz isso.

## Erros comuns

- Esquecer `</s>`: o modelo passa a dar probabilidade a todo prefixo, e as frases de todos os comprimentos
  deixam de somar um.
- Contar `<s>` como alvo, ou em $N$: o início é dado, não previsto.
- Escolher $k$ ou $d$ na parte de teste: a perplexidade relatada fica bonita demais.
- Comparar perplexidades calculadas com vocabulários diferentes: um modelo com vocabulário minúsculo e muito
  `<unk>` marca melhor sem ser melhor.
- Usar contagens cruas nas ordens mais baixas do Kneser-Ney: isso é desconto absoluto, não Kneser-Ney.

## Teste-se

1. No exemplo, quanto vale $P(\text{come} \mid \text{gato})$ com Laplace, e com Kneser-Ney interpolado com
   $d = 1/2$? (Respostas: $2/8 = 1/4$ e $\frac14 + \frac12\cdot\frac14 = \frac38$.)
2. Por que a tabela de comparação mostra Laplace piorando de bigramas para trigramas, enquanto o Kneser-Ney
   melhora?
3. Rode `./run self-study/nlp/ngram-models run compare --orders 1 2 3 4` e explique por que o modelo de
   4-gramas não é melhor que o de trigramas neste corpus.
4. Rode `generate --method mle --order 3 --sample --min-count 1` e ache cada trigrama gerado no texto de
   exemplo.

## Referências

- JURAFSKY, D.; MARTIN, J. H. Speech and Language Processing. 2. ed. Prentice Hall, 2009. Sobre n-gramas,
  suavização, Kneser-Ney e perplexidade.
- MANNING, C. D.; SCHÜTZE, H. Foundations of Statistical Natural Language Processing. MIT Press, 1999.
  Sobre modelos de n-gramas e os estimadores para dados esparsos.
- KNESER, R.; NEY, H. Improved backing-off for M-gram language modeling. ICASSP 1995. As contagens de
  continuação e a forma de backoff.
- CHEN, S. F.; GOODMAN, J. An empirical study of smoothing techniques for language modeling. Computer
  Speech & Language, 13(4), 1999. A forma interpolada e a comparação dos métodos de suavização.

Onde e quando cada entrada foi conferida está nas [referências de estudo por conta própria](../../docs/references/self-study.md).
