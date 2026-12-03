[English](README.md) · **Português**

# A parada de ônibus

Uma cena 3D no navegador, feita com three.js: uma parada de ônibus no deserto, onde uma pedra, um cacto, um boneco de neve de férias e
um barril esperam o ônibus. Tudo nela é feito de esferas, cilindros e caixas, e a areia é calculada, então a página não carrega nenhum
modelo e nenhuma imagem. Mostra as peças de uma cena em tempo real: um grafo de cena, uma câmera perspectiva, luzes e sombras,
animações e um laço de desenho.

| | |
|---|---|
| Área | [Computação gráfica](../README.pt-BR.md) |
| Linguagem e ferramentas | JavaScript (módulos ES), three.js 0.187.0 (versão r187) com os seus módulos OrbitControls, lil-gui e stats; `node:test`, Chromium, prettier, eslint e html-validate |
| Roda em | `node`, com o serviço `web`; um navegador com WebGL 2 para mostrá-la |

## O que pede

O trabalho monta uma cena em que uma pessoa pode andar e mexer, a partir de um checkout limpo:

- uma cena com um céu, um chão com textura, um cenário e quatro personagens, cada um posicionado, escalado e girado;
- uma luz do céu e uma luz do sol;
- uma câmera que orbita um alvo com o mouse e nunca desce abaixo dele, e teclas que movem o alvo;
- um painel que toca as animações de um personagem e rola outro;
- uma imagem que acompanha o tamanho da janela;
- nenhum arquivo de terceiros além do three.js, numa versão fixa que não vem da internet quando a página abre.

## Conteúdo

| Arquivo | O que contém |
|---|---|
| [index.html](index.html), [style.css](style.css) | a página, com o import map que diz onde está o three.js |
| [script.js](script.js) | a cena: `init()` a monta, `createGUI()` faz o painel, `walk()` move o alvo com as teclas, `onWindowResize()` acompanha a janela e `animate()` desenha cada quadro |
| [objects.js](objects.js) | os objetos e os movimentos do cacto, como dados |
| [build-objects.js](build-objects.js) | transforma esses dados em grupos, malhas e clipes de animação do three.js |
| [sand.js](sand.js) | calcula a textura do chão |
| [export-obj.mjs](export-obj.mjs) | grava os objetos como triângulos, num arquivo OBJ |
| [export-scene.mjs](export-scene.mjs) | grava os objetos como o [rasterizador em software](../software-rasteriser/README.pt-BR.md) os lê |
| [package.json](package.json), [package-lock.json](package-lock.json), [copy-three.sh](copy-three.sh) | a versão e a soma de verificação do three.js, e a cópia dos seus arquivos para `build/three/` |
| [three-in-node.mjs](three-in-node.mjs), [tests/](tests/) | o three.js para o Node.js, os testes e a demonstração |

### Os objetos

| Objeto | Do que é feito | O que faz |
|---|---|---|
| parada de ônibus | caixas e cilindros: um piso, quatro postes, um teto, um vidro, um banco e uma placa com um relógio sem ponteiros | nada, como o ônibus |
| pedra | duas esferas com poucas faces, e olhos | chegou primeiro |
| cacto | cilindros com pontas redondas, dois braços, olhos e uma flor | acena, pula e procura o ônibus |
| boneco de neve | três esferas, um cone para o nariz, óculos escuros, um chapéu de palha e uma poça | derrete, devagar demais para se ver |
| barril | dois cilindros mais largos no meio, quatro aros e uma rolha | rola em torno de x, y e z |
| dunas | quatro esferas esticadas, meio enterradas | escondem o fim do mundo, com a ajuda da névoa |
| chão | um plano de 200 por 200 metros, com a areia calculada 80 vezes em cada direção | |

Os objetos, as suas cores e a textura são deste trabalho, sob a licença do repositório. O three.js está sob a MIT License. Ele não está no
repositório: vem do [npm](https://www.npmjs.com/package/three/v/0.187.0), conferido pelo SHA-512 do arquivo de trava, e a licença dele é
copiada ao lado.

### Luzes e câmera

| | |
|---|---|
| `HemisphereLight` | branca de cima e da cor da areia de baixo, força 1,6 |
| `DirectionalLight` | o sol, `0xfff4dd`, força 2,6, no lugar da hora escolhida no painel, com sombras |
| `PerspectiveCamera` | ângulo de visão de 45°, de 0,1 a 200 metros, em (7,3; 4; 10,5), olhando para (0,9; 1,1; 0) |
| `Fog` | de 30 a 95 metros, na cor do céu |

### Controles

| Entrada | O que faz |
|---|---|
| arrastar com o mouse, roda | orbita a câmera em volta do alvo, e aproxima |
| W, S, A, D | anda para a frente, para trás, para a esquerda e para a direita, 4 metros por segundo |
| E, Q | sobe e desce |
| "Cactus" | toca um dos movimentos dele; "Static Pose" o para |
| "Barrel roll" | gira o barril em torno de x, y ou z, 3 radianos por segundo |
| "Lights" | a hora do dia, a força do sol e do céu, e as sombras |
| "Materials" | wireframe, e sombreamento por face |
| "Back to the first view" | põe a câmera onde ela estava |

No console do navegador, `busStop` tem a cena, a câmera e o resto: experimente
`busStop.scene.getObjectByName("snowman").scale.y = 0.4`.

## Como rodar

### Em container

Na raiz do repositório (veja o [guia de execução](../../docs/running.pt-BR.md) para a primeira configuração):

```sh
./run computer-graphics/threejs-scene run      # confere que a página carrega e imprime o endereço
./run computer-graphics/threejs-scene test     # confere os arquivos, os objetos, e a página num navegador
./run computer-graphics/threejs-scene demo     # toca uma sessão roteirizada, com as imagens em texto
./run computer-graphics/threejs-scene shell    # abre um shell na mesma imagem
./run --stop-services                          # para o serviço no fim
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos. A página não precisa de internet: a construção copia o three.js da
imagem para `build/three/`, e o serviço web o serve.

O arquivo OBJ sai do shell do trabalho: `node export-obj.mjs` grava `bus-stop.obj` e `bus-stop.mtl` em `build/`.
`node export-scene.mjs` grava os objetos na cena do [rasterizador em software](../software-rasteriser/README.pt-BR.md); rode-o depois de mudar o
`objects.js`, ou os testes reclamam.

### Nativo

Com o Node.js 22.15 ou mais novo, nesta pasta, `npm ci` baixa o three.js e `sh copy-three.sh` copia o que a página carrega. A página é feita
de módulos ES, que um navegador não carrega de um arquivo, então sirva o repositório por HTTP e abra
<http://127.0.0.1:8000/computer-graphics/threejs-scene/index.html>.

| Sistema | Requisitos | Servir a página, da raiz do repositório |
|---|---|---|
| Linux | Node.js, Python 3 e um navegador | `python3 -m http.server 8000` |
| macOS | Node.js, Python 3 (`brew install node python`) e um navegador | `python3 -m http.server 8000` |
| Windows | Node.js e Python 3 dos seus sites, um navegador, e o Git Bash para o script | `py -m http.server 8000` |

Com o Chromium instalado, os testes rodam contra esse servidor, nesta pasta:

```sh
CHROMIUM=chromium SCENE_URL=http://127.0.0.1:8000/computer-graphics/threejs-scene/index.html node --test tests/*.test.mjs
```

Os scripts foram conferidos dentro do container, com Node.js 26 e Chromium 156, e não numa instalação nativa.

### Exemplo

A primeira imagem da demonstração:

```text
                                                                                        %.........
                                                                          ........................
                                  .....................            ...............................
  .                       %.......................................................................
  ........:::::::::::::%%%........................................................................
  ...........%.%%%%...................================.........OOO................................
  .........................................:::%.............|..OOO................................
  .................................&&......:::::::::::::::::%::||.................................
  ..............................&.&&&&.&...::::..===.:::::::::%=|O................................
  ..........................%%%%&%&|&&.&......::=%O%::::::::::OOOO................................
  .........................%%%%%%%&&&&..%%%%%||.OOOO%#####...%:|..................................
  ..........................#%|%%||&&&&%%%%%%%%%%%%%%%%%%%|%.%..|..................................
  ................................&&&&.........OOOOOOO%%%#####%%..................................
  ............................................:%%OOO%....#####....................................
  ............................................          .#####....................................
  .......................................................|####....................................

  ' ' sky   . sand   & cactus   O snow   % stone   # wood   = red   : glass and water   | iron and coal
```

## Conceitos

- **O grafo de cena.** Cada objeto é uma árvore de grupos e malhas. O braço do cacto gira no referencial do ombro, e vai junto quando o
  corpo pula.
- **A câmera perspectiva.** Um ângulo de visão vertical de 45°, o aspecto da janela, e um plano perto e um longe; uma mudança da janela
  atualiza o aspecto e a matriz de projeção.
- **Sombreamento de Lambert.** Uma superfície devolve a sua cor vezes a luz que chega, pelo cosseno entre a sua normal e a luz. Um teste
  compara essa fórmula com um pixel da tela.
- **Texturas.** A areia é uma imagem de 128 por 128 pixels que se repete sem emenda, com cópias menores para o que está longe.
- **O laço de desenho.** `animate()` roda antes de cada repintura, e tudo se move pelos segundos que passaram, então a velocidade é a mesma
  em qualquer tela.
- **Quadros-chave e controles de órbita.** Os movimentos do cacto são posições e rotações em alguns instantes, interpoladas entre eles. A
  câmera se move sobre uma esfera em volta do alvo.

A explicação completa está em [Cenas em three.js](../notes/three-js-scenes.pt-BR.md), com os números desta cena resolvidos.

## Testes

```sh
./run computer-graphics/threejs-scene test
```

- **Os arquivos.** prettier, eslint, html-validate e csstree-validator, comparados com
  [../tests/expected/threejs-scene](../tests/expected/threejs-scene/).
- **Os objetos**, sem navegador ([tests/objects.test.mjs](tests/objects.test.mjs)): a versão do three.js é a do arquivo de trava, os objetos estão no
  chão, cada movimento termina como começou, a areia não tem emenda, e o arquivo OBJ tem formas fechadas viradas para fora, com os volumes
  das fórmulas.
- **A página num navegador** ([tests/page.test.mjs](tests/page.test.mjs)): o Chromium a abre do serviço web. Toda requisição é respondida por esse
  servidor, e o console fica vazio. O canvas não está em branco: tem o céu, a areia e mais de 5.000 cores, e a imagem muda quando cada
  objeto é escondido. Uma placa cinza tem a cor que a fórmula de Lambert dá. O painel, as teclas, o mouse e a janela fazem o que as tabelas
  acima dizem.
- **A demonstração** toca até o fim, e para com um erro quando um passo não faz o que diz.

O Chromium roda sem janela e desenha no processador. O [tests/browser.mjs](tests/browser.mjs) conversa com ele com o que o Node.js já tem. Uma falha
imprime o teste e o que foi achado.

## Limitações

- Os testes no navegador rodaram no Chromium com o desenho por software. Eles não dizem como a cena fica, nem com que velocidade, numa placa
  de vídeo, no Firefox ou no Safari.
- No Chromium sem placa de vídeo, o canvas não é desenhado na imagem espelhada de um painel opaco que está sobre ele. O painel é um pouco
  transparente, e então é.
- A areia tem ondas pintadas, e a superfície dela é plana.
- Só o sol faz sombras, e só até 9 metros do meio da cena.
- Uma tecla que desce e sobe entre dois quadros não faz nada.
- Não há controles de toque para andar.

## Além do enunciado

- **Um painel para as luzes e os materiais**: a hora move o sol, e o wireframe mostra os triângulos.
- **Um contador de quadros por segundo**, no canto; um clique nele mostra os milissegundos de um quadro, e depois a memória.
- **Sombras**, que o painel desliga.
- **A cena como dados e como arquivo OBJ**: o [objects.js](objects.js) não conhece o three.js, e o arquivo OBJ tem os triângulos, as normais e as cores,
  para um programa que os desenhe sozinho, como o [rasterizador em software](../software-rasteriser/README.pt-BR.md).
- **Uma demonstração em texto**: cada imagem do navegador vira 96 por 27 caracteres, ou blocos de cor num terminal que as tenha.

## Créditos

- O painel que toca animações segue o exemplo `webgl_animation_skinning_morph` do three.js r110, e o chão repetido e o limite da órbita seguem o
  exemplo `webgl_animation_cloth`; os dois exemplos são dos autores do three.js, sob a
  [MIT License](https://github.com/mrdoob/three.js/blob/r110/LICENSE).

## Referências

- Documentação e exemplos do three.js; SHIRLEY, P.; MARSCHNER, S. Fundamentals of computer graphics. 3. ed. A K Peters, 2009; ANGEL, E.;
  SHREINER, D. Interactive computer graphics. 6. ed. Addison-Wesley, 2012. Veja as
  [referências de computação gráfica](../../docs/references/computer-graphics.md).
