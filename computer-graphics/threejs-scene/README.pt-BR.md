[English](README.md) · **Português**

# Cena em three.js

Uma cena 3D no navegador, feita com three.js: um céu, um chão grande, um cenário e quatro personagens
(SpongeBob, Pickle Rick, Fat Psyduck e Mew), iluminados por duas luzes e vistos por uma câmera que orbita
um ponto que o teclado move. Uma GUI toca as animações do Mew e gira o Pickle Rick em três eixos. Ela mostra
as peças de uma cena em tempo real: um grafo de cena, uma câmera perspectiva, luzes, modelos glTF
carregados e um laço de desenho.

| | |
|---|---|
| Área | [Computação gráfica](../README.pt-BR.md) |
| Linguagem e ferramentas | JavaScript (um módulo ES), three.js r110 com GLTFLoader, OrbitControls e dat.gui; prettier, eslint e html-validate |
| Roda em | `node`, com o serviço `web`; um navegador com internet para vê-la |

## O que pede

O trabalho monta uma cena em que uma pessoa pode andar e brincar:

- uma cena com cor de fundo, uma luz hemisférica, uma luz direcional e um chão com textura;
- cinco modelos glTF carregados de arquivos, cada um posicionado, escalado e girado;
- uma câmera que orbita um alvo com o mouse e nunca desce abaixo dele, e teclas que movem o alvo;
- uma GUI que toca as animações de um modelo e gira outro;
- uma imagem que acompanha o tamanho da janela.

## Conteúdo

| Arquivo | O que tem |
|---|---|
| [index.html](index.html) | a página: a folha de estilo, quatro scripts clássicos (o three.js duas vezes, tween.js e stats.js) e o módulo `script.js` |
| [script.js](script.js) | a cena: `init()` a monta, `createGUI()` cria a GUI quando o Mew carrega, `onDocumentKeyDown()` move o alvo, `onWindowResize()` acompanha a janela e `animate()` desenha cada quadro |
| [style.css](style.css) | as margens e as cores da página |

### Controles

| Entrada | O que faz |
|---|---|
| arrastar o mouse, roda | orbita a câmera em volta do alvo e aproxima ou afasta |
| W, S | move o alvo 2 unidades em $+z$ e $-z$ |
| A, D | move o alvo 2 unidades em $-x$ e $+x$ |
| Shift, Ctrl | move o alvo 2 unidades para cima e para baixo |
| GUI "mew Actions" | toca uma animação do Mew; "Static Pose" para todas |
| GUI "Pickle Roll" | gira o Pickle Rick 0,1 radiano por quadro em x, y ou z |

## Como rodar

### Em container

Da raiz do repositório (veja o [guia de execução](../../docs/running.pt-BR.md) para a primeira configuração):

```sh
./run computer-graphics/threejs-scene test     # sobe o serviço web e confere a cena
./run computer-graphics/threejs-scene run      # confere que a página carrega e imprime o endereço
./run --stop-services                          # para o serviço no fim
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos. A página carrega o three.js da internet,
então o navegador que abre o endereço precisa de internet; o contêiner não.

### Nativo

A página é um módulo ES, que o navegador não carrega de um arquivo: sirva o repositório por HTTP e abra
<http://127.0.0.1:8000/computer-graphics/threejs-scene/index.html>.

| Sistema | Requisitos | Servir a página, da raiz do repositório |
|---|---|---|
| Linux | Python 3 e um navegador | `python3 -m http.server 8000` |
| macOS | Python 3 (`brew install python`) e um navegador | `python3 -m http.server 8000` |
| Windows | Python 3 de [python.org](https://www.python.org/downloads/) e um navegador | `py -m http.server 8000` |

Para rodar as conferências nativamente, veja [o README da área](../README.pt-BR.md#nativo).

### Exemplo

```text
$ ./run computer-graphics/threejs-scene run
The pages of threejs-scene are served; open them in a browser:
  http://127.0.0.1:8080/computer-graphics/threejs-scene/index.html
./run --stop-services stops the web service.
```

Nesse endereço a página mostra uma imagem preta: a câmera olha para o chão, cuja textura falta. Arrastar o
mouse para cima gira a câmera para o horizonte, e o céu aparece, na cor `0x87ceeb`. Os modelos e a GUI não
aparecem, porque os seus arquivos faltam.

## Conceitos

- **O grafo de cena.** As luzes, o chão e cada modelo são filhos de uma `Scene`; cada um tem posição,
  rotação e escala, compostas numa matriz. O chão é um plano girado $-\pi/2$ em x para ficar de face para
  cima.
- **A câmera perspectiva.** Um ângulo de visão vertical de 45°, o aspecto da janela e os planos near e far
  em 1 e 50000; uma mudança da janela atualiza o aspecto e a matriz de projeção.
- **Sombreamento de Lambert.** O material do chão recebe a luz hemisférica, que mistura uma cor de céu e
  uma de chão, e a direcional, pelo cosseno entre a normal e a luz.
- **O laço de desenho.** `requestAnimationFrame` chama `animate()` antes de cada repintura; as animações
  andam pelos segundos que um `Clock` mede, o Pickle Rick por um ângulo fixo por quadro.
- **Controles de órbita.** A câmera anda sobre uma esfera em volta de um alvo, com o ângulo polar limitado
  a 90°.

A explicação completa está em [Cenas em three.js](../notes/three-js-scenes.pt-BR.md), com as contas desta
cena.

## Testes

```sh
./run computer-graphics/threejs-scene test
```

Sete conferências, cada uma comparada com um arquivo de
[../tests/expected/threejs-scene](../tests/expected/threejs-scene/):

| Conferência | O que demonstra |
|---|---|
| `format` | a página, a folha de estilo e os scripts seguem o prettier |
| `lint` | `script.js` e os scripts de teste passam nas regras de [eslint.config.js](../eslint.config.js) |
| `validate` | a página segue o html-validate:standard e a folha de estilo é CSS válido |
| `references` | o título da página, os arquivos que ela carrega e os módulos que `script.js` importa |
| `served` | a página e os seus arquivos locais carregam do serviço web; a textura e os cinco modelos respondem 404 |
| `scene` | o trace da cena: o que `init()` monta, cada modelo carregado com um substituto, as teclas, a GUI, um quadro e uma mudança de janela |
| `scene-early-roll` | marcar RollX com só o Mew carregado mantém os quadros vindo, e o Pickle Rick gira quando carrega |

Uma falha imprime a diferença com o arquivo esperado. O trace roda `script.js` no Node.js com o three.js
trocado por gravadores ([tests/trace.mjs](../tests/trace.mjs)), então mostra o que a cena pede ao three.js,
não o que um navegador desenha. Os [testes compartilhados](../README.pt-BR.md#testes-compartilhados)
explicam cada script.

## Limitações

- A textura do chão e os cinco modelos não estão no repositório, então o chão sai preto e os modelos e a
  GUI nunca aparecem. A [#93](https://github.com/ruanpato/computer-science-studies/issues/93) traz uma cena
  com modelos que podem ser publicados.
- A primeira vista mostra só o chão: a câmera olha $59^\circ$ para baixo com um ângulo de visão vertical de
  $45^\circ$.
- A página carrega o three.js três vezes: `http://threejs.org/build/three.min.js`, que responde 404, a
  versão r105 do cdnjs, que nada usa, e a versão r110 como módulos, que a cena usa. Ela também carrega
  tween.js e stats.js de `http://threejs.org/examples/js/libs/`, que respondem 404 e não são usados.
- `clampWhenFinished` e `LoopOnce` valem só para a última animação do Mew. Uma animação chamada
  `metarig|SunAction` não aparece na GUI, e o seu lugar na lista de opções fica vazio.
- O Pickle Rick gira um ângulo fixo por quadro, então mais rápido numa tela que se atualiza mais rápido.
- O script importa `Stats`, cria um `Raycaster` e declara um objeto `rotation` que nada usa.
- As teclas são lidas por `event.keyCode`, que os navegadores mantêm mas marcam como obsoleto.

## Créditos

- A GUI que toca as animações segue o exemplo `webgl_animation_skinning_morph` do three.js r110, e o chão
  com textura e o limite da órbita seguem o exemplo `webgl_animation_cloth`; os dois exemplos são dos
  autores do three.js, sob a [licença MIT](https://github.com/mrdoob/three.js/blob/r110/LICENSE).

## Referências

- Documentação e exemplos do three.js r110; SHIRLEY, P.; MARSCHNER, S. Fundamentals of computer graphics.
  3. ed. A K Peters, 2009; ANGEL, E.; SHREINER, D. Interactive computer graphics. 6. ed. Addison-Wesley,
  2012. Veja as [referências de computação gráfica](../../docs/references/computer-graphics.md).
