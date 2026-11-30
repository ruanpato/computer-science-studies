[English](README.md) · **Português**

# Calculadora binomial para a web

O começo da [calculadora binomial](../cli/README.pt-BR.md) como uma página no navegador, escrita em
TypeScript com React e a biblioteca de formulários mobx-easy-form. Hoje a página mostra só o título: o
formulário que lê $n$, $x$ e $p$ não está pronto, e é terminado na
[#68](https://github.com/ruanpato/computer-science-studies/issues/68).

| | |
|---|---|
| Área | [Probabilidade e estatística](../../README.pt-BR.md) |
| Linguagem e ferramentas | TypeScript, React 18, mobx-easy-form, react-scripts 5; prettier, eslint e typescript-eslint para as conferências |
| Roda em | `node` |

## O que pede

A mesma calculadora do programa em C, num formulário numa página web.

- campos para o número de tentativas $n$, para o número de sucessos, como um mínimo $x_1$ e um máximo
  $x_2$, e para a probabilidade de sucesso $p$, com $q = 1 - p$ calculado a partir dela;
- uma mensagem para cada campo vazio;
- a probabilidade binomial dos valores do formulário.

O que existe hoje, no `src/App.tsx`: os campos $n$, $x_1$ e $x_2$ estão declarados com o mobx-easy-form, cada
um com uma verificação de que não está vazio, mas a página não os mostra, o campo $p$ é citado e nunca
declarado, e nada calcula uma probabilidade ainda.

## Como rodar

### Em contêiner

Da raiz do repositório (veja o [guia de execução](../../../docs/running.pt-BR.md) para a primeira configuração):

```sh
./run probability-and-statistics/binomial-distribution/web test     # confere o formato, o lint e os imports
./run probability-and-statistics/binomial-distribution/web shell    # abre um shell na imagem node
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. O contêiner não tem rede, então o `test`
confere os fontes sem instalar as dependências, e o trabalho não declara um comando `run`.

### Nativamente

As dependências estão fixadas no `yarn.lock`, para o Yarn 1. Com o Node.js e o npm instalados:

| Sistema | Requisitos | Comandos |
|---|---|---|
| Linux | Node.js e npm, e a rede para baixar as dependências | `npx yarn@1.22.22 install --frozen-lockfile`, depois `CI=true npx yarn@1.22.22 test --watchAll=false` e `npx yarn@1.22.22 build` |
| macOS | os mesmos | os mesmos |
| Windows | os mesmos, no PowerShell ou no WSL | os mesmos; no PowerShell, `$env:CI = "true"` antes do teste |

Esses comandos foram rodados no Linux, numa cópia da pasta dentro da imagem `node` com a rede ligada
(Node.js 26.13): a instalação termina com "Done", mas o teste e o build falham hoje, como dizem as limitações
abaixo. O `npx yarn@1.22.22 start`, que serve a página em <http://localhost:3000>, não foi rodado. Eles não
foram conferidos no macOS nem no Windows.

### Exemplo

```text
$ ./run probability-and-statistics/binomial-distribution/web test
== probability-and-statistics/binomial-distribution/web: test
ok      format: the sources follow prettier, with the indentation of the .editorconfig of the repository
ok      lint: what eslint finds with the rules of eslint.config.mjs
ok      imports: the imports of src/ that are found without installing the dependencies

3 checks passed, 0 failed.
```

## Conceitos

- **Distribuição binomial.** A página deve calcular $P(X = x) = \binom{n}{x} p^x (1-p)^{n-x}$, como faz o
  programa em C, e somá-la para os sucessos de $x_1$ a $x_2$.
- **Um formulário com uma verificação por campo.** No mobx-easy-form, cada campo tem um valor inicial e uma
  função `validate` que transforma o texto digitado num valor, ou numa mensagem de erro quando o texto está
  vazio.

A explicação completa da distribuição está em [distribuição binomial](../../notes/binomial-distribution.pt-BR.md).

## Testes

O `tests/run-tests.sh` roda três conferências e compara o que cada uma imprime com o arquivo de mesmo nome
em `tests/expected/`:

- `format`: o `package.json`, o `tsconfig.json`, o `eslint.config.mjs`, o `public/index.html` e o `src/`
  seguem o prettier, com a indentação do `.editorconfig` do repositório;
- `lint`: o que o eslint encontra com o `eslint.config.mjs`, as regras recomendadas do typescript-eslint mais
  `no-undef` e `eqeqeq`. O arquivo esperado guarda os cinco erros do formulário inacabado de hoje: quatro
  nomes que nunca são usados e o campo $p$, que não está declarado;
- `imports`: cada import do `src/` e se ele é encontrado: os relativos no `src/`, os pacotes no
  `node_modules/`, que o contêiner não instala.

```sh
./run probability-and-statistics/binomial-distribution/web test
```

Uma conferência que falha imprime a diferença entre o arquivo esperado e o que ela imprimiu.
`sh tests/run-tests.sh --record` escreve de novo os arquivos esperados. O teste da própria página, o
`src/App.test.tsx`, que procura o título "Binomial distribution", só roda nativamente, com as dependências
instaladas, e hoje falha.

## Limitações

- A página mostra só o título; o formulário e o cálculo são terminados na
  [#68](https://github.com/ruanpato/computer-science-studies/issues/68).
- O `src/App.tsx` cita um campo `probabilityOfGettingSuccessInOneTrial` que nunca declara, então o
  `npx yarn@1.22.22 test` falha com "ReferenceError: probabilityOfGettingSuccessInOneTrial is not defined".
- O `npx yarn@1.22.22 build` para com o erro TS2322 do TypeScript: a função `validate` do campo $x_2$ recebe
  dois argumentos e não combina com o tipo que o mobx-easy-form espera.
- O eslint encontra cinco erros no `src/App.tsx`, que o teste `lint` registra como estão.
- As conferências no contêiner não instalam as dependências, então não compilam nem renderizam a página.

## Referências

- MAGALHÃES, M. N.; LIMA, A. C. P. Noções de probabilidade e estatística. 7. ed. Edusp, 2011.
- BUSSAB, W. O.; MORETTIN, P. A. Estatística básica. 5. ed. Saraiva, 2002.

Onde e quando cada entrada foi conferida está nas
[referências de probabilidade e estatística](../../../docs/references/probability-and-statistics.md).
