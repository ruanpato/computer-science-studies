[English](text-preprocessing.md) · **Português**

# Pré-processamento de texto

Antes que um programa possa contar, comparar ou agrupar textos, ele precisa decidir quais são as unidades de
um texto e quais delas importam. O pré-processamento transforma um texto numa lista de termos: corta o texto
em tokens, junta as formas que querem dizer a mesma coisa, descarta as palavras que carregam gramática e não
conteúdo e leva cada palavra de volta à sua forma de dicionário. Cada passo seguinte, de um saco de palavras a
um modelo de tópicos, só enxerga o que esta etapa guarda.

**Antes de ler:** expressões regulares, e o que é um saco de palavras (veja
[classificação de texto](../../self-study/notes/text-classification.pt-BR.md)).
**Neste repositório:** [pré-processamento de uma coleção de notícias sobre COVID-19](../covid-news-preprocessing/README.pt-BR.md),
de cujo pipeline vem cada exemplo abaixo.

## Tokens

Um **token** é uma ocorrência de uma unidade de texto: uma palavra, um número, um sinal de pontuação. Um
**tipo** é um token distinto: em "the duck saw the pond" há cinco tokens e quatro tipos. Com $N$ o número de
tokens de uma coleção e $V$ o seu número de tipos, cada passo do pipeline diminui $N$, $V$ ou os dois.

Cortar nos espaços não basta. "pond." fica com o ponto, "don't" são duas palavras de gramática numa só,
"COVID-19" e "care-worker" são palavras únicas com um hífen dentro, "U.S." é uma palavra com dois pontos e
"1,250" é um número. Um tokenizador é uma lista de padrões tentados em ordem em cada posição do texto; o
primeiro que casa dá o token e o seu **tipo de token** (o *kind* do código).

### Como funciona

1. **Normalizar** os caracteres que só mudam a aparência de um texto. A forma NFKC do Unicode troca o
   espaço não separável por um espaço e as reticências por três pontos; caracteres de largura zero e hifens
   condicionais são removidos; aspas curvas viram retas, para que "Canada’s" e "Canada's" deem os mesmos
   tokens.
2. **Casar** em cada posição, nesta ordem: um endereço (`https://…`, `www.…`), um endereço de e-mail, um
   identificador (`@nome`), iniciais maiúsculas com pontos ("U.S."), um número com pontos ou vírgulas
   internos, uma palavra (letras e dígitos unidos por hifens ou apóstrofos internos, com ao menos uma letra) e
   qualquer outro caractere como pontuação.
3. **Separar clíticos**: uma palavra que termina numa contração ou num possessivo do inglês vira dois
   tokens, "don't" → "do" + "n't", "Canada's" → "Canada" + "'s". Três negativas recuperam o seu verbo:
   "can't" → "can", "won't" → "will", "shan't" → "shall".
4. **Marcar siglas**: uma palavra cujas letras são todas maiúsculas, com pelo menos duas ("WHO", "PPE",
   "COVID-19"), ou iniciais maiúsculas, que perdem os pontos ("U.S." → "US").

### Exemplo resolvido

A frase abaixo passa pelos cinco passos do pipeline. Os lemas são os mesmos com o WordNet 3.0 e com o léxico
de exemplo do trabalho.

```text
original      The WHO said U.S. cases weren't rising… but the hospitals’ nurses were testing 1,250 masks!
tokens        The WHO said US cases were n't rising . . . but the hospitals ' nurses were testing 1,250 masks !
lower case    the who said us cases were n't rising . . . but the hospitals ' nurses were testing 1,250 masks !
words         the who said us cases were n't rising but the hospitals nurses were testing masks
no stopwords  who said us cases rising hospitals nurses testing masks
lemmas        who say us case rise hospital nurse testing mask
```

Vinte e um tokens viram nove lemas. As reticências viraram três pontos, "weren't" dois tokens, e o apóstrofo
depois de "hospitals" é pontuação porque nenhuma letra vem depois dele. "WHO" e "US" sobrevivem às stopwords
porque são siglas; "who" e "us" como pronomes não sobreviveriam.

### Custo

Uma passada pelo texto: cada posição tenta um número fixo de padrões, então tokenizar um texto de $n$
caracteres leva tempo $O(n)$. Os 5.142 artigos da coleção da CBC, 4,7 milhões de tokens, são tokenizados,
filtrados e lematizados em cerca de 16 segundos no contêiner.

### No código

`newsprep/text.py`: `normalize`, o padrão `PIECE`, `split_clitic` e `tokenize`.

## Caixa baixa

Passar cada token para minúsculas faz de "Health", "health" e "HEALTH" um tipo só. É a redução mais barata
do vocabulário e a que perde informação mais calada: "Wales" vira "wales", que o lematizador depois lê como
plural de "wale", e "US" viraria o pronome "us". O pipeline passa as siglas para minúsculas também, mas
guarda o tipo delas, e os passos seguintes as deixam em paz.

Na coleção da CBC, a caixa baixa leva o vocabulário de 68.487 para 60.267 tipos, 12,0% a menos.

## Stopwords

**Stopwords** são as palavras que seguram a frase sem dizer do que ela trata: artigos, pronomes,
preposições, verbos auxiliares. São as palavras mais frequentes de qualquer coleção, então tirá-las reduz
muito o número de tokens e muito pouco o número de tipos. Com $N_\text{words}$ os tokens antes de aplicar a
lista e $N_\text{content}$ depois, a fração removida é

$$
s = 1 - \frac{N_\text{content}}{N_\text{words}} = 1 - \frac{2\,143\,647}{4\,102\,297} \approx 0.477
$$

na coleção da CBC: quase metade das palavras sai, enquanto o vocabulário perde 265 dos seus 53.526 tipos.

Uma lista de stopwords é uma escolha, não um fato da língua. O pipeline usa as 318 palavras em inglês do
scikit-learn, que vêm com a biblioteca, mais os sete clíticos que o tokenizador separa. A própria
documentação do scikit-learn avisa que a lista tem problemas conhecidos; Nothman, Qin e Yurchak compararam as
listas de pacotes de software livre e viram que elas divergem muito e têm entradas inesperadas. Esta lista
remove "fire", "bill", "system" e "interest", e verbos comuns como "call", "give", "go", "keep", "move" e
"take". Letras isoladas também saem.

A lista é aplicada duas vezes: às palavras, e de novo aos lemas, porque a lematização pode transformar uma
palavra que não está na lista numa que está ("went" → "go", "been" → "be").

## Radicalização e lematização

As duas juntam as formas de uma palavra. Um **radicalizador** (*stemmer*) corta sufixos por regras e não
precisa que o resultado seja uma palavra; o algoritmo de Porter, o mais conhecido, tira sufixos em etapas que
olham a forma do que sobra. Um **lematizador** devolve o **lema**, a forma que um dicionário lista, e precisa
de um dicionário para isso. O radicalizador de Porter do NLTK e o lematizador deste trabalho, nas mesmas
palavras:

| Palavra | Radical de Porter | Lema |
|---|---|---|
| studies | studi | study |
| universities | univers | university |
| was | wa | be |
| hospitalized | hospit | hospitalize |
| better | better | good |

Um radical basta para contar, mas um lema pode ser lido, e os tópicos de um passo seguinte são listas de
palavras que alguém vai ter de rotular.

### morphy

O WordNet é uma base de dados lexical do inglês que lista os lemas de substantivos, verbos, adjetivos e
advérbios num arquivo de índice por classe gramatical, e as formas irregulares numa **lista de exceções** por
classe gramatical ("mice mouse", "went go"). O seu algoritmo **morphy** acha os lemas de uma palavra $w$
para uma classe gramatical $p$. Com $L_p$ os lemas de $p$, $E_p$ a sua lista de exceções e $R_p$ as suas
**regras de destacamento**, cada uma um sufixo e o que entra no lugar dele:

| Classe gramatical | Regras (sufixo → terminação) |
|---|---|
| substantivo | s → ∅, ses → s, ves → f, xes → x, zes → z, ches → ch, shes → sh, men → man, ies → y |
| verbo | s → ∅, ies → y, es → e, es → ∅, ed → e, ed → ∅, ing → e, ing → ∅ |
| adjetivo | er → ∅, est → ∅, er → e, est → e |
| advérbio | nenhuma |

os candidatos são

$$
C_p(w) =
\begin{cases}
\{w\} \cup E_p(w) & \text{se } w \text{ está em } E_p,\\
\{w\} \cup \{\, u r : w = u s,\ (s \to r) \in R_p \,\} & \text{caso contrário,}
\end{cases}
$$

e os lemas são os candidatos que o WordNet lista para aquela classe gramatical, $C_p(w) \cap L_p$, na ordem
em que foram feitos. As regras são aplicadas uma vez: "knives" dá "knif" por ves → f, que não é substantivo,
e o morphy para aí; "knives" é encontrado porque a lista de exceções de substantivos tem "knives knife".

```text
morphy(w, p):
    se w está em exceções[p]: formas = [w] + exceções[p][w]
    senão:                    formas = [w] + [w sem s, mais r  para (s, r) em regras[p] se w termina em s]
    devolve as formas, sem repetição, que índice[p] lista
```

Esta é a parte do morphy do WordNet para palavras isoladas, como o NLTK 3.10 a implementa; a biblioteca do
próprio WordNet também trata colocações, hifens e substantivos em "-ful". O trabalho compara o seu morphy com
o do NLTK em mais de 300.000 pares de uma palavra e uma classe gramatical, e não acha diferença.

### Escolher a classe gramatical

O morphy precisa da classe gramatical, e uma palavra sozinha não tem uma: "leaves" é substantivo em "the
leaves fell" e verbo em "she leaves at noon". Um etiquetador morfossintático decidiria pela frase; sem um, o
lematizador olha as quatro classes gramaticais e escolhe o lema cuja palavra tem mais **sentidos
etiquetados**, o número dos seus sentidos que foram encontrados nas concordâncias semânticas quando o WordNet
foi construído (o campo `tagsense_cnt` do índice):

$$
\hat\ell(w) = \operatorname*{arg\,max}_{(p,\ c)\ :\ c \in C_p(w) \cap L_p} t_p(c)
$$

com empates indo para o substantivo, depois verbo, adjetivo e advérbio, e depois para o lema mais curto. Uma
palavra que o WordNet não conhece fica como está; uma palavra com hífen que ele não conhece guarda a cabeça e
tem a última parte lematizada ("care-workers" → "care-worker").

### Exemplo resolvido

Do WordNet 3.0, com os números de sentidos etiquetados:

| Palavra | Candidatos | Lema |
|---|---|---|
| leaves | substantivo *leaf* 1 e *leave* 2 (lista de exceções), verbo *leave* 14 (regra s → ∅) | leave |
| axes | substantivo *ax* 1 e *axis* 1 (lista de exceções), verbo *axe* 0 e *ax* 0 (regras) | ax: empate, o substantivo vem primeiro e "ax" é mais curto |
| better | substantivo, verbo, adjetivo e advérbio *better*; adjetivo *good* 14 e *well* 3, advérbio *well* 8 (listas de exceções) | good |
| testing | substantivo *testing* 3, verbo *test* 3 | testing: empate, o substantivo vem primeiro |

### Custo

O morphy faz no máximo $1 + |R_p|$ candidatos e procura cada um numa tabela de dispersão, então uma palavra
custa algumas consultas ao dicionário. Uma coleção repete as suas palavras, então o lematizador guarda um
cache de palavra para lema: a coleção da CBC tem 2,1 milhões de tokens de conteúdo, mas só 53.261 distintos
para lematizar. Ler os arquivos de índice e de exceções do WordNet direto do arquivo compactado leva cerca de
meio segundo.

### No código

`newsprep/lexicon.py`: `RULES`, `Lexicon.morphy`, `best` e `Lemmatizer.decide`;
`tests/test_wordnet.py` compara o morphy com o do NLTK.

## O pipeline inteiro

```mermaid
flowchart LR
    A[campo de um artigo] --> B[normalizar e tokenizar]
    B --> C[caixa baixa]
    C --> D[guardar palavras, siglas e clíticos]
    D --> E[tirar stopwords, guardar siglas]
    E --> F[lematizar, tirar lemas que são stopwords]
    F --> G[lista de lemas]
```

No título, na descrição e no texto dos 5.142 artigos que ficam da coleção da CBC:

| Passo | Tokens | Tipos | Tipos contra o passo anterior |
|---|---:|---:|---:|
| tokens | 4.733.476 | 68.487 | |
| lower case | 4.733.476 | 60.267 | −12,0% |
| words | 4.102.297 | 53.526 | −11,2% |
| no stopwords | 2.143.647 | 53.261 | −0,5% |
| lemmas | 2.101.542 | 43.349 | −18,6% |

As stopwords levam os tokens; a caixa baixa e a lematização levam os tipos.

## Erros comuns

- **Passar para minúsculas antes de procurar siglas.** "WHO" e "US" viram stopwords. Decida o tipo de um
  token pela caixa original, e só depois passe para minúsculas.
- **Lematizar com a classe gramatical padrão.** O `WordNetLemmatizer.lemmatize` do NLTK usa substantivo por
  padrão, então "running" volta igual e "was" vira "wa", que o WordNet lista como substantivo. Passe uma
  classe gramatical, ou escolha uma como este trabalho faz.
- **Tirar stopwords só antes de lematizar.** "went" não é stopword e "go" é; confira os lemas também.
- **Confiar numa lista de stopwords sem lê-la.** Leia a lista contra a coleção: uma lista feita para uma
  tarefa remove palavras de que outra tarefa precisa.
- **Aplicar as regras de destacamento de novo e de novo.** O morphy as aplica uma vez; repeti-las transforma
  palavras em outras palavras que por acaso estão no dicionário.

## Referências

- Jurafsky e Martin, *Speech and Language Processing*, 2ª ed., sobre palavras, morfologia, tokenização e o
  radicalizador de Porter.
- Manning, Raghavan e Schütze, *Introduction to Information Retrieval*, sobre tokens, stopwords,
  normalização, radicalização e lematização.
- Bird, Klein e Loper, *Natural Language Processing with Python*, capítulos 2 e 3, sobre o WordNet,
  stopwords, tokenização e lematização com o NLTK.
- Fellbaum (org.), *WordNet: An Electronic Lexical Database*, e Miller, "WordNet: a lexical database for
  English".
- Porter, "An algorithm for suffix stripping".
- Nothman, Qin e Yurchak, "Stop Word Lists in Free Open-source Software Packages".

As entradas completas, com ISBN e DOI, estão nas
[referências de aprendizado de máquina](../../docs/references/machine-learning.md).
