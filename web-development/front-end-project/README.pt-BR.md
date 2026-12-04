[English](README.md) · **Português**

# Projeto de front-end

As telas de um site chamado M8, em HTML e CSS: uma página inicial com um campo de busca, as páginas de login e de
cadastro, e uma página com os dois formulários. Elas acompanham a largura da tela, do celular ao computador, funcionam
só com o teclado, têm um esquema escuro e saem no papel como um formulário para preencher à caneta. Não há script nem
servidor: o navegador confere os campos, e nada do que se digita sai da página.

| | |
|---|---|
| Área | [Desenvolvimento web](../README.pt-BR.md) |
| Linguagem e ferramentas | HTML e CSS; prettier, html-validate e csstree-validator; Node.js e Chromium nos testes |
| Roda em | `node`, com o serviço `web` |

## O que pede

- Mostrar em páginas o caminho inteiro de um site: onde o visitante chega, busca, cria uma conta e entra.
- Estilizar as páginas com CSS escrito à mão, sem framework.
- Dar a cada página os seus elementos semânticos, uma disposição para cada largura e formulários que todos consigam
  preencher.

## Conteúdo

| Arquivo | O que mostra |
|---|---|
| [home.html](home.html) | o cabeçalho com a busca por CEP, e os caminhos para criar uma conta e para entrar |
| [log-in.html](log-in.html) | o formulário de login: e-mail e senha |
| [sign-up.html](sign-up.html) | o formulário de cadastro: nome, CPF, e-mail e senha |
| [sign-up-log-in.html](sign-up-log-in.html) | os dois formulários, lado a lado numa tela larga |
| [style.css](style.css) | a folha de estilo das quatro páginas, com o esquema escuro e a folha de impressão no fim |
| [tests/](tests/) | os testes no Chromium, e o [site.js](tests/site.js), com as perguntas que eles fazem a uma página |
| [scripts/demo.js](scripts/demo.js) | a demonstração |

O texto das páginas é em português, como nas outras páginas da área.

## Como rodar

### Em container

Na raiz do repositório (veja o [guia de execução](../../docs/running.pt-BR.md) para a primeira configuração):

```sh
./run web-development/front-end-project test     # sobe o serviço web e confere as quatro páginas
./run web-development/front-end-project run      # confere que elas carregam e imprime os endereços
./run web-development/front-end-project demo     # faz uma visita só com o teclado
./run --stop-services                            # para o serviço no fim
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos. Comece pelo `home.html`: o menu e os links levam às
outras três páginas.

### Nativo

As páginas não precisam de servidor: abra `home.html` num navegador, a partir do arquivo.

| Sistema | Requisitos | Abrir as páginas |
|---|---|---|
| Linux | um navegador | abrir `home.html` pelo gerenciador de arquivos ou pelo navegador |
| macOS | um navegador | o mesmo |
| Windows | um navegador | o mesmo |

Os testes e a demonstração precisam do Node.js 26 e do Chromium, e de nenhum pacote. Nesta pasta, com a variável
`CHROMIUM` dizendo qual é o programa quando ele não é o `chromium-headless-shell`:
`CHROMIUM=chromium node --test tests/pages.test.js` e `CHROMIUM=chromium node scripts/demo.js`. Esses dois comandos
foram conferidos só dentro da imagem de container. Para as conferências que a área compartilha, veja
[o README dela](../README.pt-BR.md#nativo).

Para ver o esquema escuro, escolha cores escuras no sistema ou no navegador. Para ver a folha de impressão, abra a
prévia de impressão do navegador. Para ver as disposições, mude a largura da janela.

### Exemplo

```text
$ ./run web-development/front-end-project demo
...
== Step 4. A wrong form: the browser stops it, and each error is tied to its field.
   Tab    Ir para o conteúdo
   Tab    M8
   Tab    Início
   Tab    Entrar
   Tab    Criar conta
   Tab    E-mail
   types  capivara
   Enter  E-mail: Corrija: O endereço da sua conta, com o sinal @.
   Enter  Senha: Corrija: A senha da sua conta.
...
== Step 6. The four pages at four widths: how many columns, and nothing wider than the screen.
   home.html            320 px: 1   360 px: 1   768 px: 3   1280 px: 3
   log-in.html          320 px: 1   360 px: 1   768 px: 1   1280 px: 1
   sign-up.html         320 px: 1   360 px: 1   768 px: 1   1280 px: 1
   sign-up-log-in.html  320 px: 1   360 px: 1   768 px: 1   1280 px: 2
```

## Conceitos

- **Elementos que dizem o que são.** `header`, `nav`, `main`, `section`, `search` e `footer` são lugares aonde um
  leitor de tela pode ir, e os títulos descem um nível por vez.
- **A disposição estreita primeiro.** As regras fora de toda consulta de mídia fazem uma coluna. O flexbox quebra o
  cabeçalho em linhas, e uma malha de CSS acrescenta colunas a partir de 40 e de 52 `rem`, que são 640 e 832 pixels
  com o tamanho de texto comum.
- **Um formulário sem servidor.** `method="dialog"` fora de um elemento `dialog` faz o navegador conferir os campos e
  depois não fazer nada, então uma senha nunca aparece numa URL nem numa requisição.
- **Uma frase que é a ajuda e o erro.** O texto embaixo de um campo diz o que ele aceita e está ligado a ele por
  `aria-describedby`. Quando o campo está errado, `:user-invalid` muda a aparência da frase e põe "Corrija: " na
  frente, e um leitor de tela recebe a frase com esse começo.
- **Cores como variáveis.** As regras usam nomes, como `--panel`; o esquema escuro e a folha de impressão trocam os
  valores deles.

A explicação completa está em
[Páginas responsivas e acessíveis](../notes/responsive-and-accessible-pages.pt-BR.md), e o básico está em
[HTML, CSS e formulários](../notes/html-css-and-forms.pt-BR.md).

## Testes

```sh
./run web-development/front-end-project test
```

O [tests/run-tests.sh](tests/run-tests.sh) roda primeiro as
[conferências que a área compartilha](../README.pt-BR.md#testes-compartilhados): a formatação, a validação das páginas
e da folha de estilo, e as páginas carregadas do serviço `web` e comparadas com os retratos em
[../tests/expected/front-end-project](../tests/expected/front-end-project/). Depois, o
[tests/pages.test.js](tests/pages.test.js) abre as páginas do disco no Chromium, sem janela. Uma falha diz a página, a
largura, o esquema de cores e o elemento.

### O que foi conferido sobre acessibilidade

Os critérios são os da WCAG 2.2, níveis A e AA.

| Conferência | Critério | Como |
|---|---|---|
| títulos em ordem, um `main`, um título para cada página, o idioma | 1.3.1, 2.4.2, 2.4.6, 3.1.1 | o html-validate com as regras `standard` e `a11y`, e um teste |
| a imagem do logotipo é decorativa, com `alt` vazio, e o nome do site está ao lado dela como texto | 1.1.1 | o html-validate, e um teste do nome de cada link |
| cada campo tem um rótulo, uma finalidade e um texto de ajuda | 1.3.5, 3.3.2, 4.1.2 | a árvore de acessibilidade do Chromium, e uma tabela dos atributos |
| cada erro está em palavras, no seu campo, e o primeiro recebe o foco | 3.3.1, 3.3.3 | o formulário é enviado vazio e errado |
| texto com contraste de pelo menos 4,5; bordas dos campos e contornos, de pelo menos 3 | 1.4.3, 1.4.11 | calculado com as cores que o navegador usa, nos dois esquemas, com os campos vazios, errados e certos; o menor de um texto é 6,14 no claro e 9,88 no escuro |
| nenhuma rolagem para o lado em 320, 360, 768 e 1280 pixels, e nada cortado | 1.4.10 | a caixa de cada elemento |
| tudo com o teclado, na ordem da página, com um foco visível que fica na tela | 2.1.1, 2.4.1, 2.4.3, 2.4.7, 2.4.11 | Tab, Enter e digitação, num celular e num computador |
| campos e botões com pelo menos 44 pixels de altura, links do menu com pelo menos 24 | 2.5.8 | a caixa de cada um |

**O que não foi usado:** os validadores da W3C, uma ferramenta como o axe-core, um leitor de tela com uma pessoa
ouvindo, e um celular. As conferências acima são regras do html-validate e testes deste trabalho, e nenhuma
conferência automática acha todas as barreiras.

## Limitações

- Não há servidor nem script: nenhuma conta é criada, e a busca não procura nada. As páginas dizem isso.
- Um navegador que não conhece `method="dialog"` enviaria o formulário por GET para o próprio endereço.
  `:user-invalid`, `:has()` e o elemento `search` também pedem um navegador recente. Só o Chromium 156 foi usado nos
  testes.
- Sem script, o estado `aria-invalid` de um campo não muda. Um leitor de tela recebe o erro na descrição do campo e na
  mensagem do navegador.
- O CPF e o CEP são conferidos pelo formato: nem os dígitos verificadores nem a existência do número.
- A mensagem de que um formulário está certo aparece assim que ele fica certo, antes de se apertar o botão.
- O cabeçalho e o rodapé se repetem nos quatro arquivos; um teste confere que os textos deles são iguais.
- O logotipo é [o retângulo cinza](../placeholder.svg) da área.

## Além do enunciado

- Um esquema escuro por `prefers-color-scheme`: escolha cores escuras no sistema.
- Uma folha de impressão: a página de cadastro vira um formulário de papel.
- Uma demonstração que visita o site só com o teclado: `./run web-development/front-end-project demo`.

## Referências

As edições e onde cada entrada foi conferida estão nas
[referências de desenvolvimento web](../../docs/references/web-development.md).

- W3C. Web Content Accessibility Guidelines (WCAG) 2.2. 12 de dezembro de 2024.
- WHATWG. HTML Living Standard. Seções 4.10.21.2, Constraint validation, e 4.10.22, Form submission.
- SILVA, M. S. Criando sites com HTML: sites de alta qualidade com HTML e CSS. 1. ed. Novatec, 2008.
