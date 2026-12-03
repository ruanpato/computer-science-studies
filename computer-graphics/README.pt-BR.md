[English](README.md) · **Português**

# Computação gráfica

3D em tempo real no navegador com three.js: uma parada de ônibus no deserto feita de formas simples, com luzes, um painel e teclas que
movem a câmera, e duas páginas de estudo de 2019, um cubo girando e um grupo de malhas. Depois, a mesma parada de ônibus sem biblioteca
gráfica: um rasterizador em C que faz o que a placa de vídeo faz, e um traçador de raios que desenha as mesmas cenas com sombras, espelhos e
vidro. Cada pasta abaixo é um trabalho próprio, com o seu README, os seus testes e um comando que o roda.

| Trabalho | O que mostra | Roda em |
|---|---|---|
| [threejs-scene](threejs-scene/README.pt-BR.md) | uma cena de esferas, cilindros e caixas, com uma textura calculada, sombras, um painel que toca os movimentos de um cacto e rola um barril, e teclas que andam; testes que olham o que um navegador desenha | `node`, com o serviço `web` |
| [software-rasteriser](software-rasteriser/README.pt-BR.md) | triângulos desenhados em C sem biblioteca gráfica: matrizes, recorte, um z-buffer, texturas com a perspectiva corrigida, iluminação de Phong e um leitor de OBJ, com uma imagem do que cada etapa sabe; imagens comparadas por soma de verificação | `c-cpp` |
| [ray-tracer](ray-tracer/README.pt-BR.md) | as cenas do rasterizador desenhadas seguindo raios de luz: esferas e planos exatos, malhas em uma árvore de caixas, sombras, espelhos, vidro e threads; os dois programas comparados pixel por pixel, com os tempos | `c-cpp` |
| [threejs-basics](threejs-basics/README.pt-BR.md) | um cubo que gira um pouco a cada quadro, e um grupo que recebe duas malhas, esconde uma e a remove | `node`, com o serviço `web` |

A cena usa uma versão fixa do three.js, que a construção copia da imagem, então ela abre sem internet. As páginas de estudo carregam o
three.js de um endereço que não responde mais, então não desenham nada, e os seus testes as rodam sem navegador.

Da raiz do repositório:

```sh
./run computer-graphics/threejs-scene test    # sobe o serviço web e confere a cena
./run computer-graphics/threejs-scene run     # confere que a página carrega e imprime o endereço
./run --stop-services                         # para o serviço no fim
./run computer-graphics/software-rasteriser run     # desenha as cenas de exemplo em arquivos PPM
./run computer-graphics/software-rasteriser demo    # toca uma sessão roteirizada, com as imagens em texto
./run computer-graphics/ray-tracer run              # desenha-as de novo com raios, e mais quatro cenas
./run computer-graphics/ray-tracer demo             # sombras, espelhos e vidro, um de cada vez, em texto
```

Enquanto o serviço `web` roda, as páginas ficam em <http://127.0.0.1:8080/computer-graphics/>. Ele serve o
repositório inteiro, só para leitura e só nesta máquina. No Windows PowerShell, use `.\run.ps1` com os
mesmos argumentos.

A explicação completa está em três textos. [Cenas em three.js](notes/three-js-scenes.pt-BR.md) tem o grafo de cena e as
suas matrizes, as formas e as texturas, a câmera perspectiva, o sombreamento de Lambert com as duas luzes da cena, o laço de
desenho, as animações e os controles de órbita. [O pipeline gráfico](notes/graphics-pipeline.pt-BR.md) segue um triângulo à mão dos vértices aos
pixels: projeção, recorte, cobertura, o z-buffer, a interpolação com a perspectiva correta e a iluminação de Phong. [Traçado de raios](notes/ray-tracing.pt-BR.md)
segue um raio à mão do olho até a sombra de uma bola, e continua com espelhos, vidro e a árvore de caixas. Os livros, os artigos e a documentação
que eles citam estão nas
[referências de computação gráfica](../docs/references/computer-graphics.md).

## Testes compartilhados

Os trabalhos em three.js usam os scripts de [tests](tests/); o `work.toml` de cada trabalho chama
[tests/run-tests.sh](tests/run-tests.sh) com a sua pasta, e [tests/open.sh](tests/open.sh) para abri-lo.

| Script | O que faz |
|---|---|
| [tests/run-tests.sh](tests/run-tests.sh) | roda todas as conferências de um trabalho; a maioria compara o que imprime com `tests/expected/<trabalho>/`, e `--record` grava esses arquivos. Para a cena, roda também os testes do [próprio trabalho](threejs-scene/README.pt-BR.md#testes), num navegador |
| [tests/trace.mjs](tests/trace.mjs) | roda um script de estudo no Node.js com o three.js e a página trocados por gravadores, e imprime cada objeto que ele cria, propriedade que define e método que chama |
| [tests/served.mjs](tests/served.mjs) | carrega cada página de um trabalho do serviço web, com os arquivos locais que ela cita; arquivos de outros sites são listados e não pedidos |
| [tests/open.sh](tests/open.sh) | confere que as páginas de um trabalho carregam e imprime os endereços |

`run-tests.sh` também confere o formato com o prettier, os scripts com as regras de
[eslint.config.js](eslint.config.js) e as páginas com o html-validate, nas regras padrão de
[.htmlvalidate.json](.htmlvalidate.json). Um trace mostra o que um script pede ao three.js, não o que um
navegador desenha, e os seus substitutos respondem a qualquer pergunta, então um trace não diz nada sobre a
versão do three.js.

### Nativo

A cena é feita de módulos ES, que os navegadores não carregam de um arquivo: sirva o repositório por HTTP. Da
raiz dele:

| Sistema | Requisitos | Servir as páginas |
|---|---|---|
| Linux | Python 3 | `python3 -m http.server 8000` |
| macOS | Python 3 (`brew install python`) | `python3 -m http.server 8000` |
| Windows | Python 3 de [python.org](https://www.python.org/downloads/), com o lançador `py` | `py -m http.server 8000` |

Depois abra <http://127.0.0.1:8000/computer-graphics/threejs-scene/index.html>, com os dois comandos que o
[README da cena](threejs-scene/README.pt-BR.md#nativo) dá para o three.js já rodados. Com o Node.js instalado, nesta pasta,
`node tests/served.mjs threejs-scene http://127.0.0.1:8000` confere as páginas contra esse servidor, e
`node tests/trace.mjs script threejs-basics/learning-0.js` imprime o trace de uma página de estudo. As conferências de formato e
de lint precisam das ferramentas da [imagem node](../containers/node/web-tools/package.json): nesta pasta,
`npm ci --prefix ../containers/node/web-tools` e depois, com `../containers/node/web-tools/node_modules/.bin`
no `PATH`, `prettier --check threejs-scene` e `eslint threejs-scene/script.js`. Esses comandos foram
conferidos dentro das imagens dos contêineres, e não no macOS nem no Windows.
