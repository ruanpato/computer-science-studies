[English](responsive-and-accessible-pages.md) · **Português**

# Páginas responsivas e acessíveis

Uma página é lida num celular e numa tela grande, por pessoas que a veem, que a ouvem ou que andam por ela com o
teclado. O HTML e o CSS já servem a todas quando os elementos dizem o que cada parte é e a disposição não depende de uma
largura só. Este texto acompanha como as telas de um site fazem isso, e como cada promessa pode ser conferida.

**Antes de ler:** elementos, classes, o modelo de caixa e formulários, em
[HTML, CSS e formulários](html-css-and-forms.pt-BR.md).
**Neste repositório:** o [projeto de front-end](../front-end-project/README.pt-BR.md), cujas quatro páginas são os
exemplos.

## Elementos que dizem o que são

Um `div` é uma caixa e mais nada. `header`, `nav`, `main`, `section` com nome, `search` e `footer` também são caixas, mas
o navegador dá a eles um papel na *árvore de acessibilidade*, a versão da página que um leitor de tela lê. Com os papéis,
uma pessoa vai direto ao conteúdo ou ao menu, como faz com os olhos quem vê a página.

```mermaid
flowchart TD
    body --> skip["a: Ir para o conteúdo"]
    body --> header["header (banner)"]
    body --> main["main"]
    body --> footer["footer (contentinfo)"]
    header --> brand["a: M8"]
    header --> search["search"]
    header --> nav["nav: Páginas (navigation)"]
    main --> h1
    main --> section["section: Por onde começar (region)"]
    section --> h2
    section --> cards["ul com um h3 em cada item"]
```

Os títulos são o sumário da página. Eles descem um nível por vez, `h1`, `h2`, `h3`, e o tamanho deles é assunto da folha
de estilo. O primeiro link de cada página, "Ir para o conteúdo", fica escondido até receber o foco, e poupa quem usa o
teclado de atravessar o cabeçalho em toda página.

Todo controle tem um *nome*, que é o que se lê para ele. O nome de um campo é o texto do seu `label`, e o nome de um link
é o seu texto. O logotipo tem `alt=""` porque a palavra M8 está ao lado dele no mesmo link: com `alt="M8"`, o link seria
lido como "M8 M8".

## A disposição estreita primeiro

Sem folha de estilo, uma página já cabe em toda largura: o texto quebra. A disposição falha quando uma regra diz uma
largura que alguma tela não tem, como `margin-left: 500px`. Por isso, as regras que valem para toda tela fazem uma
coluna, e uma *consulta de mídia* acrescenta colunas onde há espaço para elas.

```css
.columns {
  display: grid;
  gap: 1.5rem;
}

@media (min-width: 52rem) {
  .columns {
    grid-template-columns: 1fr 1fr;
  }
}
```

`1fr` é uma parte do espaço que sobra, então duas colunas de `1fr` são duas metades em qualquer largura. `rem` é o
tamanho do texto da página, e numa consulta de mídia é o tamanho que o visitante escolheu no navegador: quem lê com
letras maiores recebe a coluna única mais cedo. O *flexbox* serve para uma fila de coisas que pode quebrar, como o
cabeçalho, em que o logotipo, a busca e o menu vão para a linha de baixo quando não cabem.

### Exemplo resolvido: quantas colunas em 360 e em 1280 pixels

Com o texto comum, de 16 pixels, 52 `rem` são $52 \times 16 = 832$ pixels.

| Largura | `min-width: 52rem` | Colunas | Largura de cada formulário |
|---:|---|---|---|
| 360 | não | 1 | $360 - 2 \times 16 = 328$ |
| 768 | não | 1 | 512, a `max-width` de um formulário, no centro |
| 1280 | sim | 2 | $(960 - 24) / 2 = 468$ |

Em 1280 pixels o conteúdo para em 60 `rem`, que são 960 pixels, porque uma linha comprida é difícil de ler, e 24 pixels
são o espaço entre as colunas. Em 360 pixels, os 32 que faltam são as margens de 16; onde a barra de rolagem ocupa
espaço, como na maioria dos computadores, saem também os seus 15 pixels, mais ou menos.

A linha `<meta name="viewport" content="width=device-width, initial-scale=1" />` vai junto com isso. Sem ela, um celular
desenha a página como se tivesse uns 980 pixels de largura e a diminui, e nenhuma consulta de mídia para telas estreitas
vale.

## Contraste

Duas cores que parecem diferentes numa tela podem ser o mesmo cinza para outra pessoa. A WCAG mede o contraste de duas
cores por quanta luz cada uma dá, a sua *luminância relativa* $L$, de 0 para o preto a 1 para o branco.

Primeiro, cada uma das três partes da cor, de 0 a 255, vira um número $c$ de 0 a 1 e perde a curva que as telas aplicam
a ela:

```math
C = \begin{cases} \dfrac{c}{12.92} & \text{se } c \le 0.04045 \cr \left(\dfrac{c + 0.055}{1.055}\right)^{2.4} & \text{se não} \end{cases}
```

Depois as três são somadas com os pesos do olho, que vê o verde muito mais claro do que o azul, e o contraste compara a
cor mais clara, $L_1$, com a mais escura, $L_2$:

$$L = 0.2126 R + 0.7152 G + 0.0722 B$$

$$\text{contraste} = \frac{L_1 + 0.05}{L_2 + 0.05}$$

Ele vai de 1, para uma cor sobre ela mesma, a 21, para preto sobre branco. Um texto precisa de 4,5, ou de 3 quando é
grande, e o que mostra onde um controle está, como a borda de um campo ou o contorno do foco, precisa de 3.

### Exemplo resolvido: o texto de um painel

O texto `#1b1b1b` sobre o azul `#1ca2f1` dos formulários:

| Cor | $R$ | $G$ | $B$ | $L$ |
|---|---:|---:|---:|---:|
| `#1ca2f1` | 0,0116 | 0,3613 | 0,8796 | 0,3244 |
| `#1b1b1b` | 0,0110 | 0,0110 | 0,0110 | 0,0110 |

O contraste é $0.3744 / 0.0610 \approx 6.14$, o bastante para qualquer texto. Branco sobre o azul-claro `#87ceeb` do
cabeçalho, que tem $L = 0.5529$, teria $1.05 / 0.6029 \approx 1.74$, menos da metade do que um texto precisa.

A cor nunca trabalha sozinha. Um campo errado também tem uma borda tracejada e uma frase, e a página em que o visitante
está tem uma linha grossa embaixo do seu link no menu.

## Formulários que todos conseguem preencher

### O que o navegador faz sozinho

| Atributo | O que dá |
|---|---|
| `type="email"`, `inputmode="numeric"` | o teclado certo num celular |
| `autocomplete="name"`, `"new-password"` | os dados que o navegador ou um gerenciador de senhas guarda |
| `required`, `pattern`, `minlength`, `type` | a conferência antes de o formulário ser enviado |
| `aria-describedby` | o texto que se lê depois do nome do campo |

Um `input` que só aceita números nem sempre é `type="number"`: esse tipo é para quantidades, e tira os zeros do começo de
um CEP. `pattern` dá o formato como uma expressão regular, que precisa casar com o valor inteiro: `\d{5}-?\d{3}` aceita
`00000-000` e `00000000`.

### Da ajuda ao erro

Um formulário deve dizer o que um campo aceita antes do engano, e dizer o que está errado depois dele, em palavras e ao
lado do campo. Aqui as duas coisas são a mesma frase:

```html
<label for="sign-up-password">Senha</label>
<input id="sign-up-password" type="password" name="password" autocomplete="new-password"
       minlength="8" required aria-describedby="sign-up-password-help" />
<p id="sign-up-password-help">Pelo menos 8 caracteres.</p>
```

`:invalid` vale para um campo obrigatório desde que a página abre, e pintar de vermelho um formulário vazio acusa quem
ainda não fez nada. `:user-invalid` espera até o visitante mudar o campo e sair dele, ou tentar enviar o formulário.

```mermaid
stateDiagram-v2
    state "Pelo menos 8 caracteres." as Ajuda
    state "Corrija: Pelo menos 8 caracteres." as Errado
    [*] --> Ajuda
    Ajuda --> Errado: sai do campo com um valor errado, ou aperta o botão
    Errado --> Ajuda: o valor fica certo
```

A palavra "Corrija: " vem da folha de estilo, com `content` em `::before`. Ela também faz parte da descrição do campo,
porque o navegador inclui o texto gerado quando a calcula.

### O que o botão faz

Quando um formulário é enviado, o navegador confere os campos primeiro, mostra a sua mensagem no primeiro que está errado
e dá o foco a ele. Só depois ele olha o `method`:

| `method` | O que acontece | Para |
|---|---|---|
| `get` | os campos vão na URL, que fica no histórico e nos registros do servidor | uma busca, nunca uma senha |
| `post` | os campos vão no corpo da requisição | o que muda alguma coisa, ou é privado |
| `dialog` | o elemento `dialog` em volta do formulário se fecha; sem ele, nada acontece | um formulário que fica na página |

As telas do projeto de front-end não têm servidor, então usam `dialog` sem um elemento `dialog`: a conferência é de
verdade, e nada é enviado.

## O teclado

Links, campos e botões já recebem o foco com Tab, na ordem em que estão no arquivo. Duas coisas estragam isso: um `div`
feito para parecer um botão, que não recebe o foco, e uma disposição que mostra as coisas em outra ordem, como faz a
propriedade `order` do CSS.

O foco precisa ser visto. O contorno aqui é escuro com um halo claro em volta do controle, para que um dos dois apareça
em qualquer fundo. Ele também precisa ficar na tela: `scroll-margin-block: 4rem` faz o navegador rolar um pouco mais
quando o foco chega a um campo na beirada, e a ajuda do campo vem junto.

## Um conjunto de cores, três paletas

As regras da folha de estilo chamam as cores pelo uso delas, como em `background-color: var(--panel)`. Uma consulta de
mídia então troca os valores e nenhuma regra:

```css
@media (prefers-color-scheme: dark) {
  :root {
    --panel: #17405c;
  }
}
```

`prefers-color-scheme` é o que o visitante escolheu no sistema. `color-scheme: light dark` diz ao navegador que a página
tem os dois, para que as barras de rolagem e o que o navegador desenha dentro de um campo acompanhem. `@media print` faz o
mesmo para o papel, onde um botão não serve para nada e um campo é uma linha em que se escreve.

## Como conferir

| O quê | Com o quê |
|---|---|
| marcação, `alt`, rótulos, ordem dos títulos | um validador, como o html-validate |
| contraste, tamanhos, o que é mais largo do que a tela | os valores que o navegador calculou, lidos por um script |
| nomes e descrições | a árvore de acessibilidade, nas ferramentas do navegador |
| a ordem e a visibilidade do foco | a tecla Tab |
| se a página pode ser entendida | pessoas, com as ferramentas que elas usam |

Um programa acha um campo sem rótulo. Ele não acha um rótulo que diz a coisa errada. Os testes do projeto de front-end
fazem as quatro primeiras linhas; a última precisa de uma pessoa.

## Erros comuns

- **Um `placeholder` no lugar de um `label`.** Ele some quando se começa a digitar, e muitas vezes é claro demais. Use um
  `label`, e um texto embaixo do campo para a ajuda.
- **`outline: none`.** Esconde onde o foco está. Mude a aparência do contorno, não o tire.
- **Uma largura fixa em pixels.** Use `max-width`, e deixe a caixa ser menor.
- **`user-scalable=no` no `viewport`.** Impede as pessoas de aumentar a página.
- **Um erro só em vermelho.** Diga em palavras o que está errado.
- **`alt` com o nome do arquivo ou com "imagem".** Diga o que a imagem diz ali, ou deixe `alt=""` quando o texto ao lado
  já o diz.

## Teste-se

1. Calcule o contraste entre `#767676` e o branco. É o bastante para um texto pequeno? E `#777777`?
2. No `sign-up-log-in.html`, qual é a janela mais larga que ainda mostra um formulário em cima do outro, com o tamanho de
   texto comum? E quando o visitante escolheu letras de 20 pixels?
3. Por que a senha do login é `autocomplete="current-password"`, e a do cadastro, `new-password`?
4. Abra o `log-in.html` com o mouse longe. Quantas vezes você aperta Tab até o campo de e-mail? E depois de usar o link
   que pula o cabeçalho?
5. Tire o `minlength` da senha do cadastro e rode os testes. Qual falha, e o que ele diz?

## Referências

As edições e onde cada entrada foi conferida estão nas
[referências de desenvolvimento web](../../docs/references/web-development.md).

- W3C. Web Content Accessibility Guidelines (WCAG) 2.2. Os critérios, e as definições de luminância relativa e de razão
  de contraste.
- WHATWG. HTML Living Standard. Seções 4.10.21.2, Constraint validation, e 4.10.22, Form submission.
- W3C. CSS Grid Layout Module Level 1, e CSS Flexible Box Layout Module Level 1.
- W3C. Media Queries Level 5, seção 12.5, sobre `prefers-color-scheme`.
- W3C. Selectors Level 4, seção 12.3.4, sobre `:user-invalid`.
