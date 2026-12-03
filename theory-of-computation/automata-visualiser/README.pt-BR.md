[English](README.md) · **Português**

# Visualizador de autômatos finitos

Uma página que desenha um autômato finito e lê uma palavra nele, um símbolo por vez: depois de cada símbolo ela marca os
estados em que o autômato pode estar, que num autômato não determinístico são um conjunto. Ela lê o formato de texto do
[kit de autômatos finitos](../automata/README.pt-BR.md), tem os autômatos de exemplo dele numa lista e dá as respostas
que o kit dá.

| | |
|---|---|
| Área | [Teoria da computação](../README.pt-BR.md) |
| Linguagem e ferramentas | TypeScript 6 em modo estrito, HTML, CSS e SVG, sem framework; tsc, o executor de testes do Node.js e o Chromium; prettier, eslint com typescript-eslint, html-validate e csstree-validator para as verificações |
| Roda em | `node` |

A página é em TypeScript porque roda no navegador, onde estão o desenho e a animação. Ela não precisa de rede nem de
biblioteca, e os tipos dela são conferidos pelo mesmo compilador que a constrói.

## O que pede

Mostrar numa página o que um autômato finito faz enquanto lê uma palavra.

- ler autômatos no formato de texto do kit;
- desenhar os estados e as transições em SVG, com uma disposição que o programa escolhe;
- animar a leitura de uma palavra passo a passo, com os estados ativos marcados: um conjunto deles num AFN;
- um campo para a palavra, e botões para tocar, pausar, dar um passo e voltar ao início;
- autômatos de exemplo numa lista;
- uma página que funciona em hospedagem estática, sem código num servidor.

## Como rodar

### Em container

Da raiz do repositório (veja o [guia de execução](../../docs/running.pt-BR.md) para a primeira configuração):

```sh
./run theory-of-computation/automata-visualiser build    # escreve a página em build/page/
./run theory-of-computation/automata-visualiser test     # constrói, verifica os fontes e roda todos os testes, também no Chromium
./run theory-of-computation/automata-visualiser demo     # toca uma sessão no Chromium e imprime o que a página mostra
./run theory-of-computation/automata-visualiser shell    # abre um shell na imagem node
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos.

### Abrindo a página

A construção escreve três arquivos: `index.html`, `style.css` e `visualiser.js`, com os exemplos dentro do script. Eles
são a página inteira.

- **Do disco:** abra `theory-of-computation/automata-visualiser/build/page/index.html` num navegador. Não é preciso
  servidor.
- **De uma hospedagem estática:** copie os três arquivos para qualquer pasta dela. Os endereços dentro da página são
  relativos, então a pasta pode ter qualquer nome.

Os testes abrem a página dos dois jeitos.

### Nativo

| Sistema | Requisitos | Construir, testar e rodar |
|---|---|---|
| Linux | Node.js 24 ou mais novo; TypeScript 6.0.3, por exemplo pelo `npx`; para os testes da página e a demonstração, o `chromium-headless-shell` no `PATH`, ou o caminho dele na variável `CHROMIUM` | `npx -p typescript@6.0.3 tsc -p tsconfig.json`, `node scripts/build-page.js`, e então abra `build/page/index.html`; `node --test "tests/*.test.js"`; `node scripts/demo.js` |
| macOS | os mesmos | os mesmos |
| Windows | os mesmos, no PowerShell | os mesmos |

Os comandos rodam desta pasta. A construção inteira, os testes e a demonstração foram rodados no container (Node.js
26.13, TypeScript 6.0.3, Chromium 156). No Windows, com o Node.js 24.20 e a construção feita no container,
`node --test tests/toolkit.test.js tests/layout.test.js tests/parts.test.js` passa; o tsc e os testes que precisam do
Chromium não foram rodados nativamente, e nada foi rodado em Linux nem em macOS fora do container.

### Exemplo

O passo 3 da demonstração lê uma palavra no AFN-ε dos números do planeta Zorg. `▸` é o lugar na palavra, e os estados
entre parênteses são os marcados:

```text
$ ./run theory-of-computation/automata-visualiser demo
...
== Step 3. A word, step by step, in an ε-NFA: the marked states are a set
   ▸-10.1   (begin) (sign)  int   point   frac 
            Before the first symbol: the start state, begin. By ε-moves, also sign.
   -▸10.1    begin  (sign)  int   point   frac 
            Symbol 1 of 5, -: from begin, sign to sign.
   -1▸0.1    begin   sign  (int)  point   frac 
            Symbol 2 of 5, 1: from sign to int.
   -10▸.1    begin   sign  (int)  point   frac 
            Symbol 3 of 5, 0: from int to int.
   -10.▸1    begin   sign   int  (point)  frac 
            Symbol 4 of 5, .: from int to point.
   -10.1▸    begin   sign   int   point  (frac)
            Symbol 5 of 5, 1: from point to frac. The word “-10.1” is accepted: it can end in frac, which accepts.
   Accepted: the last set has an accepting state.
...
All 8 steps passed.
```

## Usando a página

- **Automaton:** escolha um exemplo, ou vá até "Your own automaton" e digite um no
  [formato de texto](../automata/README.pt-BR.md#o-formato-de-texto), abra um arquivo ou escreva uma expressão regular.
  A página lê o texto enquanto ele é digitado. Quando há um erro, ela diz a linha e o que está errado, e mantém na tela
  o último autômato sem erros.
- **Word:** digite a palavra, ou aperte uma das palavras para experimentar. Enter no campo a toca.
- **Botões:** Play anda um símbolo por batida, numa de três velocidades, e vira Pause. Back e Step andam um símbolo, e
  Reset vai para o início.
- **Teclado:** Tab chega a todos os controles. Com o foco num dos botões, `→` e `←` andam um símbolo para a frente e para
  trás, `Home` vai para o início e `End` para a resposta.
- **O que fica marcado:** os estados em que o autômato pode estar são amarelos, os que ele alcançou só por movimentos
  vazios têm contorno tracejado, as setas do último passo são mais grossas, e os estados de aceitação têm contorno
  duplo. A tabela de transições debaixo do desenho marca os mesmos estados, e uma frase conta o passo e, no fim, o motivo
  da resposta.

## Conceitos

- **Uma execução é uma sequência de conjuntos.** `src/run.ts` guarda o conjunto dos estados em que o autômato pode
  estar. Um passo move cada estado do conjunto com o símbolo e depois toma o fecho-ε, e a palavra é aceita quando o
  último conjunto tem um estado de aceitação. Um AFD é o caso em que o conjunto nunca tem mais de um estado. Um passo
  custa $O(|Q|^2)$ para $|Q|$ estados.
- **Um desenho em camadas.** `src/layout.ts` põe os estados em colunas pela distância até o início, e ordena cada coluna
  pelo lugar médio dos vizinhos de cada estado, o que tira cruzamentos. É a ideia dos desenhos em camadas de Sugiyama,
  Tagawa e Toda.
- **A curva mais barata.** Cada seta escolhe entre até 21 curvas, e uma curva custa mais quanto mais se dobra, passa por
  cima de estados ou chega perto de outras setas. Cada rótulo então escolhe entre 36 lugares ao longo da sua seta.
  Quando alguma coisa ainda está em cima de outra, o desenho é feito de novo com mais espaço entre os estados. Nada é
  sorteado, e a largura de um texto é calculada e não perguntada ao navegador, então um autômato dá sempre o mesmo
  desenho.
- **Um relógio que pode ser trocado.** `src/player.ts` guarda só o lugar na palavra e se ela está tocando, e recebe o
  relógio de fora: a página dá a ele os temporizadores do navegador, e os testes, um relógio que eles movem.
- **Um script de vários módulos.** O tsc escreve um módulo ES por arquivo de `src/` em `build/js`, de onde os testes os
  importam. Um navegador não carrega módulos de um endereço `file://`, então `scripts/build-page.js` os junta num script
  clássico, com cada módulo numa função própria.

A explicação completa está em [Autômatos finitos](../notes/finite-automata.pt-BR.md), com uma seção sobre
[desenhar um autômato](../notes/finite-automata.pt-BR.md#desenhar-um-autômato).

## Testes

```sh
./run theory-of-computation/automata-visualiser test
```

`tests/run-tests.sh` roda depois da construção e tem 9 verificações; cada uma passa quando o seu comando sai com 0, e
mostra o que o comando imprimiu quando falha:

- `format`, `lint`, `types`, `html` e `css`: prettier, eslint, `tsc --noEmit` em modo estrito, html-validate com
  `html-validate:standard`, e csstree-validator não encontram nada. As regras do eslint recusam `innerHTML` e os
  parentes dele, então o nome de um estado é sempre só um texto;
- `toolkit`: a página contra as [respostas gravadas](../automata/testdata/answers.json) do kit em Go: 235 arquivos e 116
  expressões, mais da metade com erros. Ela tem de dar o mesmo autômato, o mesmo AFD, o mesmo AFD mínimo e os mesmos
  estados depois de cada símbolo, ou a mesma mensagem de erro. O kit mantém esse arquivo igual ao que responde, e
  `go test . -update`, na pasta `theory-of-computation/automata`, o escreve de novo;
- `layout`: a geometria de mais de 250 desenhos (os exemplos, autômatos aleatórios, expressões, e o AFD e o AFD mínimo
  de cada um), medida à parte do código que desenha. Nenhum estado está sobre outro, nenhum rótulo está sobre um estado
  ou sobre outro rótulo, nenhuma seta passa sobre um estado que não é uma das suas pontas, as setas de um par de estados
  com movimentos nos dois sentidos estão separadas, os laços têm tamanho para serem vistos, e desenhar duas vezes dá os
  mesmos números;
- `parts`: os botões com um relógio que o teste move, as frases de uma execução, a lista de exemplos, o script que junta
  os módulos, e o contraste das cores no tema claro e no escuro: pelo menos 4,5 para 1 nos textos e 3 para 1 nas linhas;
- `page`: 19 testes de ponta a ponta no Chromium, num pequeno servidor dentro do container, com o mouse e com o teclado:
  a página carrega de uma hospedagem estática e do disco, cada palavra gravada dos exemplos marca os estados que o kit
  marca, um nome com cara de HTML é mostrado como nome, e quem prefere menos movimento não tem nenhum. Eles também leem
  o que um leitor de tela encontra.

A demonstração também é um teste: ela para com status de saída 1 no primeiro passo que não mostra o que deveria.

## Limitações

- A página está só em inglês.
- Ela desenha até 40 estados e 100 setas. Um autômato maior ainda roda, na tabela e em palavras, e o comando `fa dot` do
  kit o escreve para o Graphviz. Um AFD é construído até 400 estados.
- As setas podem se cruzar. A ordem das colunas e as curvas vêm de regras que olham poucas opções, e não de uma busca
  pelo melhor desenho, e os estados não podem ser movidos à mão.
- Nomes com mais de 20 caracteres são encurtados no desenho, e uma seta com muitos símbolos mostra intervalos e conta o
  resto. A tabela e o texto têm todos eles.
- Os símbolos de uma palavra são digitados num campo de uma linha, então uma palavra não pode ter quebra de linha, embora
  um autômato possa.
- Numa expressão, uma classe como `[a-z]` tem até 1000 símbolos. O kit não tem esse limite.
- Um arquivo que não é UTF-8 válido é lido com um caractere de substituição onde está errado.
- A página foi aberta só no Chromium. Ela não foi experimentada no Firefox, no Safari, num celular nem com um leitor de
  tela: os testes leem os nomes e os papéis que o Chromium dá a um.
- `scripts/build-page.js` junta só módulos com importações por nome de `./<nome>.js` e exportações de declarações, e para
  com uma mensagem em qualquer outra coisa.

## Além do enunciado

- **O AFD e o AFD mínimo** de qualquer autômato, desenhados e rodados do mesmo jeito: escolha "The third bit from the
  end" e "as a DFA" para ver 4 estados virarem 8.
- **Um autômato de uma expressão regular**, pela construção de Thompson, com a mesma sintaxe e as mesmas mensagens do
  kit: a expressão `(a|b)*abb` dá 14 estados, e o seu AFD mínimo tem 4.
- **A tabela de transições e o formato de texto** do que está desenhado, debaixo do desenho.
- **Cada passo em palavras**, numa região que os leitores de tela anunciam, com o motivo quando uma palavra é rejeitada.
- **Um tema claro e um escuro**, com o contraste calculado por um teste, e nenhuma transição para quem prefere menos
  movimento.
- **Uma demonstração num navegador de verdade**: `./run theory-of-computation/automata-visualiser demo`.

## Referências

- MENEZES, P. B. Linguagens formais e autômatos. 5. ed. Bookman, 2008.
- DAVIS, M. D.; SIGAL, R.; WEYUKER, E. J. Computability, Complexity, and Languages. 2. ed. Academic Press, 1994.
- THOMPSON, K. Programming Techniques: Regular expression search algorithm. Communications of the ACM, 11(6), 1968. DOI
  10.1145/363347.363387.
- SUGIYAMA, K.; TAGAWA, S.; TODA, M. Methods for Visual Understanding of Hierarchical System Structures. IEEE
  Transactions on Systems, Man, and Cybernetics, 11(2), 1981. DOI 10.1109/TSMC.1981.4308636.

Veja as [referências de teoria da computação](../../docs/references/theory-of-computation.md).
