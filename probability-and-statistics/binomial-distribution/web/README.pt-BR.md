[English](README.md) · **Português**

# Calculadora binomial para a web

A [calculadora binomial](../cli/README.pt-BR.md) como uma página no navegador: um formulário para o número de
tentativas $n$, o número de sucessos $x$ e a probabilidade de sucesso $p$ que mostra, enquanto se digita, as
cinco probabilidades em torno de $x$, a média, a variância e um gráfico da distribuição. Ela calcula com
logaritmos, então $n$ vai até 1000.

| | |
|---|---|
| Área | [Probabilidade e estatística](../../README.pt-BR.md) |
| Linguagem e ferramentas | TypeScript 6 em modo estrito, HTML e CSS, sem framework; tsc, o executor de testes do Node.js; prettier, eslint com typescript-eslint, html-validate e csstree-validator para as conferências |
| Roda em | `node` |

A página é TypeScript sem framework: mantém a linguagem do trabalho, e o tsc, que a imagem `node` tem,
compila sem a rede.

## O que pede

As funções dos programas em C e Fortran, no navegador.

- campos para $n$, um número inteiro de 1 a 1000, para $x$, de 0 a $n$, e para $p$, de 0 a 1, escrito como
  `0.42`, `0,42` ou `42%`; a página mostra $q = 1 - p$;
- uma escolha dos sucessos contados: exatamente $x$, no máximo $x$, menos de $x$, no mínimo $x$ ou mais de $x$;
- a resposta numa frase, e uma tabela das cinco probabilidades $P(X = x)$, $P(X \le x)$, $P(X < x)$,
  $P(X \ge x)$ e $P(X > x)$, com seis casas decimais, como os programas do terminal imprimem, e em porcentagem;
- uma mensagem embaixo de cada campo que não pode ser usado, dizendo o que digitar.

## Como rodar

### Em contêiner

Da raiz do repositório (veja o [guia de execução](../../../docs/running.pt-BR.md) para a primeira configuração):

```sh
./run probability-and-statistics/binomial-distribution/web test     # compila, confere os fontes e roda os testes e os casos comuns
./run probability-and-statistics/binomial-distribution/web build    # gera o build/page/index.html
./run probability-and-statistics/binomial-distribution/web demo     # passa os exemplos da página no terminal
./run probability-and-statistics/binomial-distribution/web shell    # abre um shell na imagem node
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. Depois da compilação, abra
`probability-and-statistics/binomial-distribution/web/build/page/index.html` num navegador, direto do disco: a
página não precisa de servidor web nem de rede.

### Nativamente

| Sistema | Requisitos | Compilar, testar e rodar |
|---|---|---|
| Linux | Node.js 22 ou mais novo; TypeScript 6.0.3, por exemplo pelo `npx`; Python 3 para os casos comuns | `npx -p typescript@6.0.3 tsc -p tsconfig.json`, `node scripts/bundle.js`, depois abra o `build/page/index.html`; `node --test "tests/*.test.js"`; `node scripts/demo.js`; `python3 ../tests/compare.py --versions web` |
| macOS | o mesmo | o mesmo |
| Windows | o mesmo, no PowerShell | o mesmo, com `uv run --no-project python ../tests/compare.py --versions web` ou `py` no lugar de `python3` |

A compilação e os testes completos rodaram no contêiner (Node.js 26.13, TypeScript 6.0.3). No Windows, com o
Node.js 24.20 e a compilação do contêiner, `node --test "tests/*.test.js"`, `node scripts/demo.js` e os casos
comuns passam; o tsc não rodou nativamente, e nada rodou no Linux nem no macOS fora do contêiner. A página foi
aberta à mão num navegador.

### Exemplo

O passo 2 do demo:

```text
$ ./run probability-and-statistics/binomial-distribution/web demo
...
== Step 2. The Sleepy Sloths' goalkeeper
   The goalkeeper of the Sleepy Sloths Football Club stops one penalty in ten. In a shoot-out of five penalties, how likely is it that she stops at least two?
   n = 5, x = 2, p = 0.1, q = 0.900000

   P(X = 2)     exactly 2 successes            0.072900    7.29%
   P(X ≤ 2)     at most 2 successes            0.991440   99.14%
   P(X < 2)     fewer than 2 successes         0.918540   91.85%
-> P(X ≥ 2)     at least 2 successes           0.081460    8.15%
   P(X > 2)     more than 2 successes          0.008560    0.86%
   mean 0.5000, variance 0.4500, standard deviation 0.6708

   0 | ---------------------------------------- 0.590490
   1 | ----------------------                   0.328050
   2 | #####                                    0.072900
   3 | #                                        0.008100

   P(X ≥ 2) matches its exact value to ten significant digits; # marks the bars it adds up.
...
All 6 steps passed.
```

## Conceitos

- **A distribuição a partir de logaritmos.** O `src/binomial.ts` calcula cada termo como
  $\exp\big(\ln n! - \ln k! - \ln (n-k)! + k \ln p + (n-k) \ln (1-p)\big)$, com os $\ln k!$ somados uma vez numa
  tabela. Nem $\binom{n}{k}$, que passa de $10^{299}$ para $n = 1000$, nem $p^k$, que fica abaixo do menor
  double, chegam a ser formados sozinhos. $p = 0$ e $p = 1$ são tratados à parte, porque o logaritmo deles é
  $-\infty$. Uma distribuição custa $O(n)$.
- **As cinco probabilidades** são somas desses termos nos sucessos que cada uma conta, como nos programas em
  C e Fortran; $P(X \ge x)$ soma os termos de $x$ a $n$ em vez de calcular $1 - P(X < x)$, então uma cauda
  pequena guarda os seus dígitos.
- **Um gráfico do que importa.** O `src/chart.ts` desenha os termos do primeiro ao último que chegam a um
  décimo de milésimo do maior, e sempre $x$; para $n = 1000$ e $p = 0.5$ são 135 barras das 1001. As barras
  que a probabilidade escolhida soma ficam marcadas.
- **Um script a partir de vários módulos.** O tsc escreve um módulo ES por arquivo de `src/` em `build/js`,
  de onde os testes e o demo os importam. Um navegador não carrega módulos de um endereço `file://`, então o
  `scripts/bundle.js` os junta num script clássico, o `build/page/binomial.js`: tira os imports entre os
  módulos e a palavra `export`, e para em qualquer outro import ou export.

A explicação completa da distribuição, com o cálculo a partir de logaritmos, está em
[distribuição binomial](../../notes/binomial-distribution.pt-BR.md).

## Testes

O `tests/run-tests.sh` roda depois da compilação e tem 7 conferências; cada uma passa quando o seu comando sai
com 0, e mostra o que o comando imprimiu quando falha:

- `format`, `lint`, `types`, `html` e `css`: prettier, eslint, `tsc --noEmit` em modo estrito, html-validate
  com `html-validate:standard` e csstree-validator não acham nada;
- `unit`: os 19 testes de `tests/`, com o executor de testes do Node.js:
  - `binomial.test.js`: cada termo para $n \le 20$ e sete valores de $p$ contra aritmética exata com
    `BigInt`, dentro de $10^{-12}$ relativo; os termos para $n = 1000$ dentro de $10^{-10}$; a soma dos termos,
    a média e a variância; a simetria entre $p$ e $1 - p$; os pares de probabilidades que somam 1; e
    $p = 0$ e $p = 1$;
  - `inputs.test.js`: o que os três campos aceitam e a mensagem de cada um que recusam;
  - `chart.test.js`: o formato dos números, as barras marcadas, o intervalo desenhado e o gráfico de texto;
  - `page.test.js`: de ponta a ponta, o `build/page/binomial.js` roda numa caixa de areia com um substituto
    do documento montado a partir do `public/index.html`, e o teste digita nos campos, troca a condição e
    clica nos exemplos;
- `shared-cases`: o [`../tests/compare.py`](../README.pt-BR.md#casos-comuns) confere o módulo com aritmética
  racional exata nos 13 casos comuns das três versões e em mais 690 entradas.

```sh
./run probability-and-statistics/binomial-distribution/web test
```

O `./run probability-and-statistics/binomial-distribution/web demo` também é um teste: para com código de
saída 1 quando uma resposta difere do seu valor exato ou quando o formulário aceita um valor errado.

## Limitações

- $n$ vai só até 1000. As somas de logaritmos perdem alguns dígitos quando $n$ cresce: até $n = 20$ cada
  termo fica dentro de $10^{-12}$ relativo do seu valor exato, e para $n = 1000$ dentro de $10^{-10}$.
- Termos abaixo de cerca de $10^{-308}$, como $P(X = 0)$ para $n = 1000$ e $p = 0.97$, saem como 0.
- O gráfico deixa de fora os números de sucessos com probabilidade abaixo de um décimo de milésimo da maior,
  então uma cauda que a probabilidade escolhida soma pode ficar fina demais para se ver.
- Não há a probabilidade de um intervalo $x_1 \le X \le x_2$.
- A página é só em inglês.
- As conferências do contêiner rodam a página num substituto do documento, e não num navegador; ela foi
  aberta à mão num navegador, e não em outros nem num celular.
- O `scripts/bundle.js` junta só módulos escritos com imports nomeados de `./<nome>.js` e exports de funções
  e constantes; para com uma mensagem em qualquer outra coisa.

## Além do enunciado

- **$n$ até 1000**, com o cálculo a partir de logaritmos: experimente o exemplo "Uncle Pimpão's lucky coin".
- **Um gráfico da distribuição**, com as barras da probabilidade escolhida marcadas, e a média, a variância e
  o desvio padrão ao lado da tabela.
- **Cinco exemplos inventados** que preenchem o formulário com um clique, cada um com a sua história.
- **$p$ escrito como `0.42`, `0,42` ou `42%`**, e uma mensagem embaixo de cada campo que diz o que digitar.
- **Um demo no terminal** que passa os exemplos com os mesmos módulos da página e os confere com valores
  exatos: `./run probability-and-statistics/binomial-distribution/web demo`.
- **A página testada de ponta a ponta sem navegador**, no `tests/page.test.js`.

## Referências

- MAGALHÃES, M. N.; LIMA, A. C. P. Noções de probabilidade e estatística. 7. ed. Edusp, 2011.
- BUSSAB, W. O.; MORETTIN, P. A. Estatística básica. 5. ed. Saraiva, 2002.

Onde e quando cada entrada foi conferida está nas
[referências de probabilidade e estatística](../../../docs/references/probability-and-statistics.md).
