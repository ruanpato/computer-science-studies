[English](frequency-analysis.md) · **Português**

# Análise de frequência

A análise de frequência lê um texto cifrado sem a chave, comparando quantas vezes as suas letras e os seus
pares de letras aparecem com quantas vezes eles aparecem na língua da mensagem. Contra a cifra de
substituição, cujas $2^{88}$ chaves ninguém conseguiria experimentar, bastam uma página de texto e uma fração
de segundo. Este texto vai da contagem de letras até uma busca que acha a chave sozinha, e diz de quanto texto
ela precisa.

**Antes de ler:** [a cifra de substituição](substitution-cipher.pt-BR.md); logaritmos e probabilidade
condicional; o produto de matrizes.
**Neste repositório:** [quebrar a cifra de substituição](../breaking-substitution/README.pt-BR.md), que ataca
[a cifra da área](../huffman-and-substitution/README.pt-BR.md).

## Contar letras

Toda língua usa algumas letras muito mais do que outras. No corpus do trabalho, texto de jornal em português
sem os acentos:

| Letra | a | e | o | s | r | i | d | n | t | c |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Parte | 13,8% | 12,1% | 10,9% | 7,8% | 7,0% | 6,9% | 5,4% | 5,3% | 4,9% | 4,4% |

A cifra muda os nomes das letras e conserva as contagens. Então a letra mais frequente do texto cifrado
provavelmente está no lugar de a, e ou o.

### Como funciona

Ordene as letras do texto cifrado da mais para a menos frequente, ordene as da língua do mesmo jeito, e case
as duas listas em ordem. Esse é o **primeiro palpite** da chave.

Ele acerta poucas letras. A ordem de um texto curto não é a da língua: s, r e i têm quase a mesma frequência,
assim como n, t e c, e uma diferença pequena as troca. Nas medições do trabalho, o primeiro palpite acerta 23%
das letras com 100 letras de texto, e 54% com 1.600. É um lugar de onde começar.

## Contar pares

Uma letra sozinha diz quantas vezes aparece, e nada sobre as vizinhas. Um **par** diz mais. Em português, o q
é seguido de u quase sempre, duas vogais como *ao* são comuns, e um par como *tp* quase nunca acontece. Uma
chave errada produz muitos pares que a língua não tem, e eles a denunciam.

### A pontuação de uma chave

Em um corpus, conte quantas vezes cada letra $b$ vem depois de cada $a$, e estime

```math
P(b \mid a) = \frac{c(ab) + k}{c(a) + k\,|A|},
```

em que $|A|$ é o número de símbolos, 27 com o separador de palavras, e $k = 0{,}5$ evita uma probabilidade
zero para um par que o corpus nunca teve. Esse é um modelo de bigramas cujas unidades são letras, o caso mais
simples dos [modelos de linguagem de n-gramas](../../self-study/notes/ngram-language-models.pt-BR.md).

Seja $p(x)$ a letra clara que uma chave dá à letra cifrada $x$, e $N_{xy}$ o número de vezes que o par $xy$
aparece no texto cifrado. A **pontuação** da chave é o logaritmo da probabilidade do texto que ela decifra:

$$
S(p) = \sum_{x, y} N_{xy} \log_2 P\big(p(y) \mid p(x)\big).
$$

A melhor chave é a de maior pontuação. O texto cifrado entra só pela tabela $N$, então cada chave custa uma
soma sobre uma tabela de $27 \times 27$, e não outra leitura do texto.

### Exemplo resolvido

Uma língua com duas letras, a e m, tem $P(a \mid a) = \tfrac14$, $P(m \mid a) = \tfrac34$,
$P(a \mid m) = \tfrac78$ e $P(m \mid m) = \tfrac18$. O texto cifrado é XYXYXX, com os pares XY duas vezes, YX
duas vezes e XX uma vez.

| Chave | Texto | XY, duas vezes | YX, duas vezes | XX, uma vez | Pontuação |
|---|---|---|---|---|---:|
| X = a, Y = m | amamaa | $2 \log_2 \tfrac34 = -0{,}83$ | $2 \log_2 \tfrac78 = -0{,}39$ | $\log_2 \tfrac14 = -2$ | $-3{,}22$ |
| X = m, Y = a | mamamm | $2 \log_2 \tfrac78 = -0{,}39$ | $2 \log_2 \tfrac34 = -0{,}83$ | $\log_2 \tfrac18 = -3$ | $-4{,}22$ |

A primeira chave ganha por 1 bit: o texto dela é duas vezes mais provável. Com mais texto, a diferença cresce.

## Subida de encosta

Ninguém consegue calcular a pontuação de $26!$ chaves, mas uma chave boa pode ser melhorada aos poucos. As
vizinhas de uma chave são aquelas em que duas letras foram trocadas: são $\binom{26}{2} = 325$.

### Como funciona

```text
SUBIR(p)
    repita
        calcule o ganho de cada uma das 325 trocas
        se nenhum ganho é positivo, devolva p
        p = p com a melhor troca

ATACAR(N)
    suba a partir do primeiro palpite
    suba a partir de muitas chaves sorteadas
    devolva o fim com a maior pontuação
```

Uma subida termina em uma chave que nenhuma troca melhora. Esse é um máximo **local**, e pode haver um mais
alto em outro lugar, atrás de chaves piores. Os **reinícios** sorteados são a resposta: cada um pode cair em
outra encosta, e só um precisa cair na certa. A semente do sorteio é fixa, então o ataque pode ser repetido.

### Exemplo resolvido

A mensagem "Atenção, agente Dolores: a pamonha foi vista no forno da cozinha velha…" tem 143 letras. Alguns
passos da subida que ganhou, com a pontuação dividida pelo número de pares:

| Passo | Troca | Pontuação | Começo do texto |
|---:|---|---:|---|
| 0 | início | $-7{,}28$ | `Fivowfr, favoiv Crtrnvg: a jfhrosf mrq uqgif` |
| 5 | g, x | $-4{,}51$ | `Avirwao, afirvi Cotonig: a jahorsa moe uegva` |
| 11 | b, w | $-3{,}75$ | `Atendao, afente Couores: a jahonga moi vista` |
| 16 | e, n | $-3{,}50$ | `Atendao, afente Couores: a pamonha goi vista` |
| 21 | l, n | $-3{,}27$ | `Atencao, agente Dolores: a pamonha foi vista` |

Ela começou em uma chave sorteada, e passa por palavras que não existem e são quase palavras. As letras que
aparecem muito acham o seu lugar primeiro.

### O ganho de uma troca

Calcular $S$ de novo para cada uma das 325 vizinhas repetiria quase toda a soma. Trocar as letras $i$ e $j$
muda só as linhas e as colunas $i$ e $j$ da tabela. Com $M_{xy} = \log_2 P(p(y) \mid p(x))$, a parte das
linhas, fora das quatro células em que $i$ e $j$ se encontram, é

$$
\sum_{y \ne i, j} (N_{iy} - N_{jy})(M_{jy} - M_{iy}),
$$

e a parte das colunas é a mesma com os índices trocados. As somas sobre todo $y$ vêm do produto de matrizes
$N M^{\mathsf T}$, e as das colunas, de $N^{\mathsf T} M$. Então dois produtos de matrizes de $27 \times 27$
dão os 325 ganhos de uma vez. Essa é a estrutura de um **problema quadrático de alocação**: dar lugares a
coisas quando o custo depende dos pares delas.

### No código

`pair_gains`, em [`attack.py`](../breaking-substitution/breaker/attack.py), calcula a matriz dos ganhos, e a
subida é curta:

```python
path = [Move(p, "", 0.0)]
while True:
    gain = gains(p)
    best = int(np.argmax(gain))
    if gain[best] <= EPSILON:
        return path
    i, j = int(FIRST[best]), int(SECOND[best])
    p = p.copy()
    p[[i, j]] = p[[j, i]]
    path.append(Move(p, LATIN[i] + LATIN[j], float(gain[best])))
```

Os testes comparam cada ganho com a diferença de duas pontuações completas.

## Trios

A mesma pontuação com $P(c \mid ab)$, a probabilidade de uma letra dadas as **duas** anteriores, enxerga mais:
*nha* e *que* são pedaços inteiros de português. Há $27^3 = 19.683$ trios, muitos deles raros, então a
estimativa se apoia nos pares onde o corpus tem pouco a dizer:

```math
P(c \mid ab) = \frac{c(abc) + \mu\, P(c \mid b)}{c(ab) + \mu}, \qquad \mu = 4 .
```

Cada passo custa agora uma soma sobre os trios diferentes do texto cifrado para cada uma das 325 vizinhas. Por
isso o trabalho sobe nos pares a partir de muitas chaves, e só os cinco melhores fins sobem de novo nos trios.
No exemplo acima, os pares sozinhos terminam em *coxinha velha* e os trios em *cobinha velha*, e a mensagem
diz *cozinha velha*. Em um texto de 143 letras, z, b e j aparecem uma ou duas vezes, e há pouco para dizer
qual é qual. Uma pessoa as conserta lendo.

## Quanto texto é preciso

A estimativa de Shannon compara duas quantidades. A chave tem $\log_2 26! \approx 88{,}4$ bits a descobrir.
Uma letra de texto poderia trazer $\log_2 26 \approx 4{,}70$ bits, e em um texto de verdade traz só a sua
entropia $H$, porque a língua é previsível. A diferença, a **redundância**, é o que cada letra diz sobre a
chave. A **distância de unicidade** é

$$
U = \frac{\log_2 26!}{\log_2 26 - H} .
$$

Com o modelo de pares do corpus, sem espaços, $H \approx 3{,}47$ e $U \approx 88{,}4 / 1{,}23 \approx 72$
letras. Um modelo melhor da língua tem $H$ menor e precisa de menos texto. Abaixo de $U$, várias chaves dão
textos mais ou menos tão prováveis quanto a mensagem, e nenhuma busca consegue escolher entre elas. A demo do
trabalho mostra um caso: para "A pamonha sumiu da cozinha ontem.", com 27 letras, o ataque acha "A paseria
costo ma dentria erqus.", que os pares tomam por um português melhor.

As medições concordam com a estimativa. A tabela tem a parte das passagens lidas, com pelo menos 95% das
letras certas, entre 100 de cada comprimento:

| Letras | 50 | 75 | 100 | 150 | 200 | 400 | 800 |
|---|---:|---:|---:|---:|---:|---:|---:|
| com espaços, pares | 1% | 14% | 32% | 55% | 77% | 99% | 100% |
| com espaços, trios | 22% | 57% | 75% | 88% | 97% | 100% | 100% |
| sem espaços, pares | 0% | 3% | 14% | 33% | 60% | 89% | 98% |
| sem espaços, trios | 2% | 31% | 53% | 77% | 96% | 100% | 100% |

## O que a impede

O ataque funciona porque cada letra vira sempre a mesma. Uma cifra resiste a ele quando letras iguais da
mensagem viram letras diferentes do texto cifrado, de um jeito que depende da posição e de uma chave, e as
contagens do que sai são uniformes. As cifras modernas fazem isso com blocos inteiros de bits, e qualquer
contagem simples da saída delas parece a de dados aleatórios.

## Erros comuns

- **Confiar no primeiro palpite.** Casar as duas listas ordenadas raramente dá um texto legível, mesmo com mil
  letras.
- **Dar probabilidade zero ao que o corpus nunca teve.** Um par raro na mensagem recusaria a chave certa.
  Suavize as contagens.
- **Parar no primeiro cume.** Uma subida pode terminar longe da melhor chave. Reinicie, e veja quantas subidas
  terminam na mesma pontuação: muitas delas é um bom sinal.
- **Tomar a maior pontuação pela verdade.** Em um texto curto, um texto errado pode pontuar mais que a
  mensagem.
- **Medir no texto que foi contado.** Passagens do próprio corpus seriam mais fáceis que qualquer mensagem de
  verdade. O trabalho separa um décimo do corpus para as medições.
- **Contar os espaços de um telegrama.** Em grupos de cinco letras os espaços não separam nada; o modelo tem
  de ignorá-los.

## Teste-se

1. No exemplo resolvido com duas letras, quais são as duas pontuações se o texto cifrado é YXYXYY? (Resposta:
   as mesmas duas, com as chaves trocadas.)
2. Um texto cifrado mantém os espaços, e as palavras de uma letra são só K, J e F. Que letras claras elas
   podem ser, em português sem acentos?
3. Rode `./run security/breaking-substitution run attack --trace` com uma mensagem sua, cifrada por
   `./run security/huffman-and-substitution run encrypt`. Em que passo você consegue lê-la?
4. Por que a pontuação dividida pelo número de pares permite comparar textos de comprimentos diferentes?
5. O que acontece com $U$ se o alfabeto tem 38 letras, com as acentuadas, e $H$ cresce pouco?

## Referências

- JAKOBSEN, T. A fast method for cryptanalysis of substitution ciphers. Cryptologia, 19(3), 265–274, 1995.
  Trocas de duas letras da chave, julgadas pela tabela de pares do texto cifrado, sem decifrá-lo de novo.
- SHANNON, C. E. Communication Theory of Secrecy Systems. Bell System Technical Journal, 28(4), 656–715, 1949.
  A redundância e a distância de unicidade.

Onde e quando cada item foi conferido está nas [referências de segurança](../../docs/references/security.md).
