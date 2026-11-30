[English](html-css-and-forms.md) · **Português**

# HTML, CSS e formulários

Uma página web é um arquivo de texto em HTML, que diz o que cada parte da página é, estilizado pelo CSS,
que diz como cada parte aparece, e ela pode enviar o que uma pessoa digita para um programa num servidor por
meio de um formulário. Este texto acompanha os três pelas páginas desta área.

**Antes de ler:** o que são um arquivo, uma pasta e uma URL, e como um navegador abre uma página.
**Neste repositório:** os trabalhos de [desenvolvimento web](../README.pt-BR.md): as primeiras páginas, a
página pessoal, o formulário de contato e as telas do projeto de front-end.

## A estrutura de uma página

Uma página começa declarando que é HTML e depois tem um elemento `html` com dois filhos: `head`, com o que
descreve a página, e `body`, com o que a página mostra.

```html
<!doctype html>
<html lang="pt-BR">
  <head>
    <meta charset="utf-8" />
    <title>Meu Form</title>
    <link rel="stylesheet" type="text/css" href="form.css" />
  </head>
  <body>
    ...
  </body>
</html>
```

`lang` indica o idioma do texto, que leitores de tela e tradutores usam; `meta charset` diz como os bytes
do arquivo viram caracteres; `title` é o nome da aba; e `link` carrega uma folha de estilo, aqui
[forms-and-php/form.html](../forms-and-php/form.html) carregando a `form.css`. Só o que está dentro de
`body` é desenhado: um texto escrito no `head`, como o `html-basics/index.html` tinha, é levado pelo
navegador para o corpo.

```mermaid
flowchart TD
    html --> head
    html --> body
    head --> meta[meta charset]
    head --> title
    head --> link[link: form.css]
    body --> form
    form --> div[div.box]
    div --> h1
    div --> label1[label: Nome]
    div --> label2[label: Mensagem]
    div --> button[input: submit]
```

## Marcação válida

Cada elemento aceita certos conteúdos e certos atributos, e o padrão do HTML os lista. Um navegador desenha
quase qualquer coisa, então uma página pode parecer certa e ainda assim quebrar essas regras; um validador
as confere.

### O que cada elemento pode conter

Títulos, parágrafos e `strong` contêm texto e elementos de linha, como `span`, `b` e `a`. Listas contêm
itens de lista. `div`, `figure` e `table` são blocos, e um título não pode contê-los.

### Exemplo resolvido: a página pessoal

A página pessoal usava títulos para deixar o texto grande e em negrito:

```html
<h2>
  <div align="right">
    <figure>...</figure>
  </div>
</h2>
```

Isso quebra duas regras: um título não pode conter um `div`, e `align` é um atributo obsoleto. A aparência
vem do título, então a correção mantém a aparência e tira o título:

```html
<div class="size-2 right">
  <figure>...</figure>
</div>
```

com `.size-2 { font-size: 1.5em; font-weight: bold; }` e `.right { text-align: right; }` na folha de
estilo da página, o tamanho e o peso que um navegador dá a um `h2`. O texto não muda, o que o teste de
retrato da página confere.

### Outras regras que estas páginas quebravam

| Marcação | Regra | Correção |
|---|---|---|
| `<big>`, `<center>`, `<strike>`, `<blink>` | elementos obsoletos | uma classe estilizada em CSS, ou `<s>` para texto riscado |
| `<img width="50%">` | `width` e `height` são números de pixels | `width: 50%` no CSS |
| `Wake<2` | `<` começa uma tag | `Wake&lt;2` |
| texto direto dentro de `<ul>` | uma lista contém itens de lista | o texto num `li` |
| `<tfoot>` antes de `<tbody>` | o rodapé vem depois do corpo | mover o rodapé |
| um `<form>` nunca fechado | cada elemento termina | `</form>` depois do seu conteúdo |

## Apresentação em CSS

Uma folha de estilo é uma lista de regras: um seletor diz a quais elementos uma regra se aplica, e as suas
declarações dizem como eles aparecem.

```css
div.box label span {
  display: block;
  float: left;
  width: 100px;
  padding: 5px 20px 0px 5px;
  text-align: right;
}
```

`div.box label span` escolhe cada `span` dentro de um `label` dentro de um `div` da classe `box`: os nomes
dos campos do formulário de contato. Uma classe, escrita `.box`, vale para cada elemento com `class="box"`;
um seletor com mais partes é mais específico e ganha de um mais simples quando os dois definem a mesma
propriedade.

### O modelo de caixa

Todo elemento é uma caixa: o seu conteúdo, o preenchimento (padding) em volta, a borda, e a margem que
afasta as outras caixas. Os quatro valores de `padding: 5px 20px 0px 5px` vão no sentido horário a partir de
cima: em cima, à direita, embaixo e à esquerda, como dizem os comentários da `form.css`.

```mermaid
flowchart TB
    subgraph margin [margem]
        subgraph border [borda]
            subgraph padding [padding: 5px 20px 0px 5px]
                content[conteúdo: Nome :]
            end
        end
    end
```

### Valores precisam de unidade

Um comprimento precisa de unidade: `font-size: 12` não é CSS válido, e o navegador ignora a declaração
inteira, então o elemento mantém o tamanho que herda. `12px` é o comprimento que as folhas de estilo do
front-end queriam. Do mesmo jeito, `border-bottom: : 1px double #333333`, com dois-pontos sobrando, era
ignorado, e a caixa da mensagem do formulário ficava sem borda embaixo.

## Formulários

Um formulário reúne campos e os envia ao script indicado no seu `action`, com o método do seu `method`. Cada
campo vai com o seu `name`; um campo sem nome não é enviado.

```html
<form name="my-form" method="post" action="program.php">
  <input type="text" class="input-text" name="name" />
  ...
  <input type="submit" class="button" value="Enviar" />
</form>
```

Com `method="post"`, o navegador põe os campos no corpo da requisição, codificados como
`name=...&email=...&subject=...&message=...`; com `get`, eles iriam na URL. O servidor roda o
`program.php` e devolve o que ele imprime.

```mermaid
sequenceDiagram
    participant B as Navegador
    participant S as Apache com PHP
    B->>S: GET /web-development/forms-and-php/form.html
    S-->>B: a página e a form.css
    B->>S: POST program.php (name, email, subject, message)
    S->>S: roda o program.php
    S-->>B: Hello World em letras de #, 123 vezes
```

O `program.php` nunca lê o `$_POST`, então responde o mesmo, seja o que for digitado. Um `label` nomeia um
controle: o formulário de contato chegou a ter a caixa da mensagem e o botão de envio no mesmo label, o que
deixa o label nomeando dois controles.

## Erros comuns

- **Escolher um elemento pela aparência.** Um título deixa o texto grande, mas também diz que o texto é um
  título; use uma classe e CSS para a aparência.
- **Escrever `<` no texto.** Escreva `&lt;`, ou o navegador pode ler o começo de uma tag.
- **Um número sem unidade no CSS.** A declaração é descartada sem aviso no navegador; um validador a
  aponta.
- **Esquecer de fechar um elemento.** O navegador o fecha em algum ponto, nem sempre onde se queria.
- **Um campo sem `name`.** O formulário não envia nada para ele.

## Teste-se

1. Por que o `html-basics/index.html` mostra "Lorem Ipsum" no alto da página, se o texto foi escrito no seu
   `head`?
2. Quais elementos do `html-basics/basic.html` podem conter o título da sua lista de navegação, e por que um
   item de lista sem marcador é a escolha?
3. Escreva o `padding` de `div.box h1` da `form.css` em quatro declarações separadas.
4. Envie o formulário de contato com um campo renomeado na página: com que nome a requisição vai? Confira no
   painel de rede de um navegador, com o serviço `web` rodando.

## Referências

Os ISBNs e onde cada entrada foi conferida estão nas
[referências de desenvolvimento web](../../docs/references/web-development.md).

- SILVA, M. S. Criando sites com HTML: sites de alta qualidade com HTML e CSS. 1. ed. Novatec, 2008. Para a
  estrutura de uma página, a marcação válida e o CSS, num livro escrito em português.
- DEITEL, H. M.; DEITEL, P. J.; NIETO, T. R. Internet & World Wide Web: como programar. 2. ed. Bookman,
  2003. HTML, CSS, formulários e os scripts que os recebem.
- NIEDERAUER, J. Desenvolvendo websites com PHP. 1. ed. Novatec, 2004. Para o PHP por trás de um
  formulário.
- WHATWG. HTML Living Standard. As seções sobre modelos de conteúdo, o elemento `label` e o envio de
  formulários.
- W3C. CSS Box Model Module Level 3, e CSS Values and Units Module Level 3, seção 5, sobre comprimentos.
- THE PHP DOCUMENTATION GROUP. PHP Manual. As páginas sobre `$_POST` e sobre o servidor web embutido.
