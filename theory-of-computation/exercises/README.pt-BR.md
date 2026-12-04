[English](README.md) · **Português**

# Exercícios resolvidos de teoria da computação

Vinte e dois exercícios sobre linguagens regulares, linguagens livres de contexto e computabilidade, cada um resolvido
passo a passo. Os exercícios foram escritos para este repositório, com capivaras, araras e o Café Quântico. Todo
autômato, gramática e máquina de uma solução é um arquivo que as ferramentas desta área leem, os textos mostram os
comandos e o que eles imprimem, e os testes conferem que tudo isso continua verdadeiro.

| | |
|---|---|
| Área | [Teoria da computação](../README.pt-BR.md) |
| Linguagem e ferramentas | Markdown com LaTeX e Mermaid; Go 1.27 nos testes, com os pacotes desta área e a biblioteca padrão |
| Roda em | `go` |

Os testes são em Go porque os pacotes com que eles conferem as soluções também são.

## O que pede

Resolver um conjunto pequeno de exercícios, de modo que cada um mostre uma ideia diferente e quem estuda por conta
própria consiga acompanhar.

- três grupos, linguagens regulares, linguagens livres de contexto e computabilidade, do simples ao interessante;
- o enunciado de cada exercício e depois a solução, passo a passo, com fórmulas e desenhos;
- os autômatos, as gramáticas e as máquinas das soluções como arquivos para as ferramentas da área;
- testes que comparam o que as soluções dizem com o que esses arquivos fazem;
- um índice por assunto, e links para os textos que explicam as ideias.

## Os exercícios

Cada enunciado vem antes da sua solução. Para tentar um antes, pare no título "Solução".

### Linguagens regulares

| Exercício | Assunto | A pergunta |
|---|---|---|
| [R1. O portão entre o lago e o gramado](regular-languages.pt-BR.md#r1-o-portão-entre-o-lago-e-o-gramado) | um AFD, a demonstração por indução, o menor número de estados | que registros o portão pode ter, quando cabem duas capivaras no gramado? |
| [R2. O alarme das araras](regular-languages.pt-BR.md#r2-o-alarme-das-araras) | de um AFN ao AFD mínimo | quem diz a mesma coisa duas vezes seguidas? |
| [R3. Cafés com e sem leite](regular-languages.pt-BR.md#r3-cafés-com-e-sem-leite) | de uma expressão ao AFD mínimo, e de volta com equações | que outra expressão tem os mesmos pedidos? |
| [R4. A batida secreta](regular-languages.pt-BR.md#r4-a-batida-secreta) | complemento e interseção | como o tatu da porta confere duas regras ao mesmo tempo? |
| [R5. Os números de Zorg, lidos de trás para a frente](regular-languages.pt-BR.md#r5-os-números-de-zorg-lidos-de-trás-para-a-frente) | o reverso de uma linguagem, restos | por que há paz em uma fila e não na outra? |
| [R6. O bilhete manchado](regular-languages.pt-BR.md#r6-o-bilhete-manchado) | uma propriedade de fechamento nova | o que um bilhete pode mostrar, quando o café esconde um símbolo? |
| [R7. Um portão sem limite](regular-languages.pt-BR.md#r7-um-portão-sem-limite) | o lema do bombeamento, e prefixos para distinguir | por que nenhum autômato finito confere esse portão? |
| [R8. Tantas saídas quantas voltas, ou não](regular-languages.pt-BR.md#r8-tantas-saídas-quantas-voltas-ou-não) | propriedades de fechamento contra o lema sozinho | e se os números têm de ser diferentes? |

### Linguagens livres de contexto

| Exercício | Assunto | A pergunta |
|---|---|---|
| [C1. A conta do Café Quântico](context-free-languages.pt-BR.md#c1-a-conta-do-café-quântico) | uma gramática, as suas duas demonstrações, e um autômato com pilha | a conta está certa? |
| [C2. Quem ficou no gramado?](context-free-languages.pt-BR.md#c2-quem-ficou-no-gramado) | ambiguidade, e uma gramática sem ela | qual capivara está faltando? |
| [C3. A canção na forma normal](context-free-languages.pt-BR.md#c3-a-canção-na-forma-normal) | a forma normal de Chomsky, etapa por etapa | por que as etapas vêm nessa ordem? |
| [C4. Falta uma moeda](context-free-languages.pt-BR.md#c4-falta-uma-moeda) | a tabela de CYK à mão | que parte de uma conta errada está certa? |
| [C5. O empate](context-free-languages.pt-BR.md#c5-o-empate) | um autômato com pilha determinístico, uma gramática com uma árvore | que partidas terminam empatadas? |
| [C6. O combo](context-free-languages.pt-BR.md#c6-o-combo) | o lema do bombeamento | por que nenhuma gramática sabe multiplicar? |
| [C7. Três sabores](context-free-languages.pt-BR.md#c7-três-sabores) | fechamento, complementos, e palpites necessários | por que é mais fácil ver que uma festa é injusta? |

### Computabilidade

| Exercício | Assunto | A pergunta |
|---|---|---|
| [T1. O preço de um combo](computability.pt-BR.md#t1-o-preço-de-um-combo) | uma máquina de Turing que decide, e os seus passos | como uma máquina com uma fita multiplica? |
| [T2. O pote de grãos](computability.pt-BR.md#t2-o-pote-de-grãos) | reconhecer e decidir, uma questão em aberto | o café sempre fecha? |
| [T3. Alguém acordou?](computability.pt-BR.md#t3-alguém-acordou) | uma busca que alterna | como se procura uma palavra sem ficar preso? |
| [T4. Uma leitora que perdoa](computability.pt-BR.md#t4-uma-leitora-que-perdoa) | uma pergunta decidível sobre autômatos | a leitora aceita todo bilhete manchado? |
| [T5. A máquina que pode derramar tinta](computability.pt-BR.md#t5-a-máquina-que-pode-derramar-tinta) | uma redução | a impressora do Robô Zé vai precisar de um esfregão? |
| [T6. A ronda da noite](computability.pt-BR.md#t6-a-ronda-da-noite) | uma pergunta decidível sobre execuções | a ronda alguma vez sai do corredor? |
| [T7. Quais perguntas um programa responde?](computability.pt-BR.md#t7-quais-perguntas-um-programa-responde) | o teorema de Rice, e onde ele não se aplica | quais destas seis perguntas são decidíveis? |

## Como rodar

### Em container

Na raiz do repositório (o [guia de execução](../../docs/running.pt-BR.md) explica a preparação da primeira vez):

```sh
./run theory-of-computation/exercises test                                             # gofmt, go vet e todos os testes
./run theory-of-computation/exercises run fa run regular/lake-gate.fa oi ooo           # uma palavra certa e uma errada
./run theory-of-computation/exercises run cfg words --max 8 context-free/bill.grammar  # as contas mais curtas
./run theory-of-computation/exercises run tm play computability/night-watch.tm '(00)'  # a ronda, passo a passo
./run theory-of-computation/exercises shell                                            # um terminal na imagem go
```

Para rodar um comando de um texto, ponha depois de `run` o que vem depois do `$`: a primeira palavra é a ferramenta,
`fa`, `cfg` ou `tm`, e os caminhos são relativos a esta pasta. No PowerShell do Windows, use `.\run.ps1` com os mesmos
argumentos.

Nos textos, uma linha com `⋮` representa linhas da saída que não são mostradas.

### Nativo

Com Go 1.27 ou mais novo, a partir desta pasta:

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | Go de [go.dev/dl](https://go.dev/dl/) ou do gerenciador de pacotes | `go test .`; as ferramentas com `go run github.com/ruanpato/computer-science-studies/theory-of-computation/automata/cmd/fa`, e do mesmo jeito `context-free-grammars/cmd/cfg` e `turing-machines/cmd/tm` |
| macOS | Go de go.dev/dl ou do Homebrew (`brew install go`) | os comandos do Linux |
| Windows | Go de go.dev/dl ou `winget install GoLang.Go` | os comandos do Linux |

Os comandos foram conferidos dentro do container, e não nativamente em nenhum sistema.

### Exemplo

```text
$ fa equiv regular/multiples-of-5.fa regular/multiples-of-5-backwards.fa
✘ different: 10011 is accepted by regular/multiples-of-5-backwards.fa only

$ cfg ambiguous context-free/lawn.grammar
✘ ambiguous: ooi has 2 parse trees

one tree
  lawn
  ├── "o"
  └── lawn
      ├── "o"
      ├── lawn ─ ε
      ├── "i"
      └── lawn ─ ε

another
  lawn
  ├── "o"
  ├── lawn
  │   ├── "o"
  │   └── lawn ─ ε
  ├── "i"
  └── lawn ─ ε

$ tm run computability/night-watch.tm '(000)' '|000)'
  (000)  ✔ accepted after 31 steps, with (000) on the tape
  |000)  ↻ never halts: the configuration of step 32 comes back at step 62
```

## Conceitos

Os exercícios praticam as ideias e não as explicam desde o começo. Três textos explicam, com outros exemplos:

- [Autômatos finitos](../notes/finite-automata.pt-BR.md), para o primeiro grupo: AFD, AFN e AFN-ε, as construções entre
  eles, expressões regulares, propriedades de fechamento, e os dois jeitos de mostrar que uma linguagem não é regular;
- [Gramáticas livres de contexto e autômatos com pilha](../notes/context-free-grammars.pt-BR.md), para o segundo:
  derivações e árvores, ambiguidade, a forma normal de Chomsky, o algoritmo CYK, pilhas e o lema do bombeamento;
- [Máquinas de Turing, decidibilidade e o problema da parada](../notes/decidability.pt-BR.md), para o terceiro: o que é
  reconhecer e o que é decidir, o problema da parada, reduções e o teorema de Rice.

Três resultados estão nas soluções onde são necessários: a regra de Arden para equações entre linguagens, no R3, a
construção que pula um símbolo, no R6, e o produto de um autômato com pilha por um AFD, no C7.

## Testes

```sh
./run theory-of-computation/exercises test
```

- **Os textos** (`texts_test.go`): cada comando de um texto roda de novo e tem de imprimir o que o texto mostra. Cada
  desenho é feito de novo a partir do arquivo que o comentário antes dele indica, e cada arquivo mostrado é lido de
  novo. As duas línguas têm de ter as mesmas seções, comandos, desenhos e tabelas. Cada link tem de levar a um arquivo e
  a uma seção, e cada exercício e cada arquivo tem de ter um link.
- **As linguagens** (`regular_test.go`, `context_free_test.go` e `computability_test.go`): cada autômato, gramática e
  máquina é comparado, em toda palavra até um comprimento, com uma definição da sua linguagem escrita à parte. A maioria
  das definições conta letras.
- **As outras afirmações**, nos mesmos arquivos: números de estados, de passos e de árvores, as etapas da busca do T3,
  as tabelas que os textos preenchem à mão, e as construções do R5, do R6, do T5 e do T7, que são aplicadas de novo e
  comparadas com os arquivos.
- **As demonstrações** são sobre infinitas palavras ou máquinas, e um teste só tem algumas. Para o R7, o R8 e o C6 os
  testes tomam todos os cortes que o lema do bombeamento permite, para números pequenos.

Um teste que falha em um texto imprime o bloco como ele deveria ser. Quando a mudança é intencional, `go test . -update`
escreve de novo os blocos dos textos, e `git diff` mostra o que mudou.

## Limitações

- Nenhum programa confere as demonstrações. Os testes são sobre palavras até um comprimento e números até um limite, que
  os textos dizem; um erro em um argumento que esteja certo nesses casos não seria encontrado.
- "Nunca para" só é conferido onde uma configuração volta. Onde a fita cresce para sempre, a ferramenta para depois de
  um milhão de passos, e o argumento está no texto.
- É uma seleção, e não um curso. Máquinas de Moore e de Mealy, a forma normal de Greibach, analisadores determinísticos,
  complexidade e outros modelos de computação não estão aqui.
- Os desenhos têm os movimentos que os arquivos têm. Um AFD sem todos os movimentos tem um estado morto que não aparece.
- Os estados e os símbolos têm nomes em inglês nos textos das duas línguas, já que os arquivos são os mesmos.
- As ferramentas imprimem no terminal, e o trabalho não tem uma interface própria, então não há `demo`. O `run` dá
  acesso a `fa`, `cfg` e `tm` para os arquivos dos exercícios.

## Além do enunciado

- **Um segundo jeito, onde ele ensina alguma coisa:** equações e eliminação de estados no R3, duas demonstrações no R7 e
  no R8, e um lema e um fechamento no C7.
- **Do caso ao resultado geral:** os estados de um gramado para qualquer número de capivaras no R1, todos os números
  ímpares no R5, e qualquer linguagem regular no R6.
- **Textos que os testes leem:** a saída dos comandos, os desenhos e os links são conferidos, e não copiados à mão.
- **Desenhos a partir dos arquivos:** `mermaid.go` escreve autômatos, autômatos com pilha, máquinas de Turing e árvores
  de derivação em Mermaid, que o GitHub desenha.

## Referências

- MENEZES, P. B. Linguagens formais e autômatos. 5. ed. Bookman, 2008.
- SIPSER, M. Introduction to the Theory of Computation. 3. ed. Cengage Learning, 2012.
- ARDEN, D. N. Delayed-logic and finite-state machines. 2nd Annual Symposium on Switching Circuit Theory and Logical
  Design (SWCT 1961), 1961. DOI 10.1109/FOCS.1961.13.
- LAGARIAS, J. C. The 3x + 1 Problem and its Generalizations. The American Mathematical Monthly, 92(1), 1985. DOI
  10.1080/00029890.1985.11971528.
- RICE, H. G. Classes of recursively enumerable sets and their decision problems. Transactions of the American
  Mathematical Society, 74(2), 1953. DOI 10.1090/S0002-9947-1953-0053041-6.

Veja as [referências de teoria da computação](../../docs/references/theory-of-computation.md).
