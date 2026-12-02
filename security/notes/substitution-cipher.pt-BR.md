[English](substitution-cipher.md) · **Português**

# A cifra de substituição

Uma cifra de substituição monoalfabética troca cada letra de uma mensagem por outra, sempre a mesma. É um dos
jeitos mais antigos de escrever um segredo, tem mais chaves do que alguém conseguiria experimentar, e ainda
assim é fraca. Este texto explica a chave como uma permutação, a cifração e a decifração como uma permutação e
a sua inversa, quantas chaves existem, e o que a cifra não esconde.

**Antes de ler:** funções e as suas inversas; fatoriais.
**Neste repositório:** [codificação de Huffman e cifra de
substituição](../huffman-and-substitution/README.pt-BR.md), e [o ataque a
ela](../breaking-substitution/README.pt-BR.md).

## A chave é uma permutação

Seja $A$ o alfabeto, aqui as 26 letras de a a z. Uma **chave** é uma permutação $\pi$ de $A$: uma função que
dá a cada letra outra letra de $A$ (ou ela mesma), sem dar a mesma duas vezes. Ela é escrita como uma segunda
linha embaixo do alfabeto:

```text
plain   a b c d e f g h i j k l m n o p q r s t u v w x y z
cipher  p a m o n h b c d e f g i j k l q r s t u v w x y z
```

A segunda linha sozinha é a chave: `pamonhbcdefgijklqrstuvwxyz`. Ela é válida quando tem cada letra do
alfabeto exatamente uma vez. Se uma letra aparecesse duas vezes, duas letras da mensagem virariam a mesma, e
ninguém conseguiria separá-las ao decifrar.

### Como funciona

Para cifrar, aplique $\pi$ a cada letra; para decifrar, aplique a inversa $\pi^{-1}$, que lê a tabela da
segunda linha para a primeira:

$$
c_i = \pi(m_i), \qquad m_i = \pi^{-1}(c_i) = \pi^{-1}(\pi(m_i)).
$$

### Exemplo resolvido

Com a chave acima, a mensagem "Esconda a pamonha":

| Clara | E | s | c | o | n | d | a | a | p | a | m | o | n | h | a |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Cifrada | N | s | m | k | j | o | p | p | l | p | i | k | j | c | p |

O resultado é "Nsmkjop p lpikjcp". Para decifrar, procure cada letra na segunda linha: N está embaixo de e, s
está embaixo de s, m está embaixo de c.

### Chaves a partir de uma palavra

Um alfabeto embaralhado é difícil de lembrar. A saída clássica é uma palavra-chave: primeiro as letras dela,
cada uma uma vez, e depois o resto do alfabeto em ordem. A chave acima vem de *pamonha*. Ela é fácil de
lembrar, e mais fraca: de q a z cada letra vira ela mesma. O s do exemplo continuou um s.

### Sortear uma chave

Para sortear uma entre todas as permutações com a mesma chance, o embaralhamento de Fisher-Yates vai da última
posição até a primeira, e troca cada uma com uma posição sorteada entre as que ainda não foram fixadas,
incluindo ela mesma. Os números de uma chave de verdade têm de vir da fonte de aleatoriedade do sistema
operacional. Um gerador com semente repete a mesma chave, o que é bom para testes e ruim para segredos.

## O número de chaves

Há 26 escolhas para a letra que troca o a, 25 para o b, e assim por diante:

$$
26! \approx 4{,}03 \cdot 10^{26} \approx 2^{88{,}4}.
$$

Experimentando um bilhão de chaves por segundo, todas elas levariam mais de 12 bilhões de anos. Só por esse
número, a cifra estaria bem. Mas ninguém precisa experimentar todas as chaves: um palpite para uma letra pode
ser conferido sem conhecer as outras 25, e o próprio texto sugere os palpites. **Muitas chaves são
necessárias, e não bastam.**

Cifrar duas vezes também não ajuda. Com as chaves $\pi_1$ e $\pi_2$, o resultado é $\pi_2(\pi_1(m))$, e a
composição de duas permutações é outra permutação: uma chave só faria o mesmo.

## O que a cifra não esconde

Todo e da mensagem vira a mesma letra. Então o número de vezes que $\pi(x)$ aparece no texto cifrado é o
número de vezes que $x$ aparece na mensagem:

$$
\mathrm{count}_c(\pi(x)) = \mathrm{count}_m(x).
$$

Os nomes das letras mudam, e a lista das contagens não. O mesmo vale para os pares de letras, para as palavras
repetidas, para as letras dobradas, como em *carro*, e para o comprimento de cada palavra quando os espaços
ficam.

Uma consequência que dá para medir: o tamanho de um código de Huffman depende só da lista das contagens (veja
[codificação de Huffman](huffman-coding.pt-BR.md)), então um texto e o seu cifrado são comprimidos para o
mesmo número de bytes. A última cena da demo do trabalho mostra isso. Como usar essas contagens para achar a
chave está em [Análise de frequência](frequency-analysis.pt-BR.md).

### Caracteres fora do alfabeto

Uma cifra sobre 26 letras tem de decidir o que fazer com o resto, e cada escolha entrega ou perde alguma
coisa:

| Escolha | "Não há pão às 7h." | O que acontece |
|---|---|---|
| manter | `Jãk cá lãk às 7c.` | o original volta, e ã, á e à mostram as suas letras |
| tirar os acentos | `Jpk cp lpk ps 7c.` | não sobra acento para ajudar, e decifrar dá "Nao ha pao as 7h." |
| só letras, em grupos de cinco | `JPKCP LPKPS C` | as palavras também somem; quem lê tem de achar os espaços de novo |
| um alfabeto maior, com as letras acentuadas | depende da chave | o original volta, e os acentos ficam escondidos como qualquer letra |

### No código

`Key`, em [`substitution.py`](../huffman-and-substitution/coding/substitution.py), confere a permutação quando
é criada e monta as duas tabelas, uma para $\pi$ e outra para $\pi^{-1}$, com as maiúsculas ao lado das
minúsculas:

```python
def _table(source: str, target: str) -> dict[int, str]:
    return {
        ord(case(a)): case(b)
        for a, b in zip(source, target, strict=True)
        for case in (str.lower, str.upper)
    }
```

A cifração é `text.translate(table)`: uma consulta por caractere, linear no tamanho do texto.

## Erros comuns

- **Contar só as chaves.** Um espaço de $2^{88}$ chaves não diz nada sobre ataques que não experimentam todas.
- **Aceitar uma chave com letra repetida.** Ela cifra sem erro nenhum, e a mensagem se perde. Confira que a
  chave é uma permutação antes de usá-la.
- **Inverter cifrando de novo.** Só funciona quando $\pi$ é a própria inversa, como quando as letras são
  trocadas aos pares.
- **Cifrar as letras e esquecer o resto.** Espaços, acentos, maiúsculas e sinais que ficam no lugar são
  pistas.
- **Usá-la para um segredo de verdade.** É uma cifra para aprender; as de verdade vêm de uma biblioteca, e não
  de código próprio.

## Teste-se

1. Com a chave de *pamonha*, decifre `Mpldvprp` à mão, e confira com
   `./run security/huffman-and-substitution run decrypt --text Mpldvprp --key pamonhbcdefgijklqrstuvwxyz`.
   (Resposta: Capivara.)
2. Escreva a inversa da permutação $a \to b$, $b \to c$, $c \to a$ de um alfabeto de três letras. Quantas
   vezes é preciso cifrar para a mensagem voltar?
3. Quantas chaves existem para um alfabeto de 3 letras? Em quantas delas nenhuma letra fica no lugar?
4. Por que duas letras do texto cifrado nunca estão no lugar da mesma letra da mensagem?
5. Um texto de 2.000 letras, com os espaços, foi cifrado. Que letra você procuraria nas palavras de uma letra,
   em português?

## Referências

- SHANNON, C. E. Communication Theory of Secrecy Systems. Bell System Technical Journal, 28(4), 656–715, 1949.
  A substituição simples como sistema de sigilo, o produto de duas cifras, e quanto texto uma solução precisa.
- STALLINGS, W. Criptografia e segurança de redes: princípios e práticas. 4. ed. Pearson Prentice Hall, 2008.
  Um livro-texto de criptografia em português.

Onde e quando cada item foi conferido está nas [referências de segurança](../../docs/references/security.md).
