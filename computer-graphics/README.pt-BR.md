[English](README.md) · **Português**

# Computação gráfica

3D em tempo real no navegador com three.js, de 2019: uma cena com cinco modelos glTF, luzes, uma GUI e
teclas que movem a câmera, e duas páginas de estudo, um cubo girando e um grupo de malhas. Cada pasta
abaixo é um trabalho próprio, com o seu README, os seus testes e um comando que o serve.

| Trabalho | O que mostra | Roda em |
|---|---|---|
| [threejs-scene](threejs-scene/README.pt-BR.md) | um céu, um chão e cinco modelos (um cenário, SpongeBob, Pickle Rick, Fat Psyduck e Mew), com uma GUI que toca as animações do Mew e gira o Pickle Rick, e teclas que movem o ponto em volta do qual a câmera orbita | `node`, com o serviço `web` |
| [threejs-basics](threejs-basics/README.pt-BR.md) | um cubo que gira um pouco a cada quadro, e um grupo que recebe duas malhas, esconde uma e a remove | `node`, com o serviço `web` |

A cena precisa de uma textura e de cinco modelos que não estão no repositório, então num navegador ela
mostra só o céu e um chão preto; a [#93](https://github.com/ruanpato/computer-science-studies/issues/93)
traz uma cena que roda com modelos que podem ser publicados. As páginas de estudo carregam o three.js de um
endereço que não responde mais, então não desenham nada. Os testes conferem os dois trabalhos sem
navegador.

Da raiz do repositório:

```sh
./run computer-graphics/threejs-scene test    # sobe o serviço web e confere a cena
./run computer-graphics/threejs-scene run     # confere que a página carrega e imprime o endereço
./run --stop-services                         # para o serviço no fim
```

Enquanto o serviço `web` roda, as páginas ficam em <http://127.0.0.1:8080/computer-graphics/>. Ele serve o
repositório inteiro, só para leitura e só nesta máquina. No Windows PowerShell, use `.\run.ps1` com os
mesmos argumentos.

A explicação completa está em [Cenas em three.js](notes/three-js-scenes.pt-BR.md): o grafo de cena e as
suas matrizes, a câmera perspectiva, o sombreamento de Lambert com as duas luzes da cena, o laço de
desenho, as animações e os controles de órbita. Os livros e a documentação que ela cita estão nas
[referências de computação gráfica](../docs/references/computer-graphics.md).

## Testes compartilhados

Os trabalhos usam os scripts de [tests](tests/); o `work.toml` de cada trabalho chama
[tests/run-tests.sh](tests/run-tests.sh) com a sua pasta, e [tests/open.sh](tests/open.sh) para abri-lo.

| Script | O que faz |
|---|---|
| [tests/run-tests.sh](tests/run-tests.sh) | roda todas as conferências de um trabalho e compara o que cada uma imprime com `tests/expected/<trabalho>/`; `--record` grava esses arquivos |
| [tests/trace.mjs](tests/trace.mjs) | roda um script no Node.js com o three.js, o dat.gui e a página trocados por gravadores, e imprime cada objeto que ele cria, propriedade que define e método que chama |
| [tests/served.mjs](tests/served.mjs) | carrega cada página de um trabalho do serviço web, com os arquivos locais que ela cita e os arquivos que o seu script pede ao three.js; arquivos de outros sites são listados e não pedidos |
| [tests/open.sh](tests/open.sh) | confere que as páginas de um trabalho carregam e imprime os endereços |

`run-tests.sh` também confere o formato com o prettier, os scripts com as regras de
[eslint.config.js](eslint.config.js) e as páginas com o html-validate, nas regras padrão de
[.htmlvalidate.json](.htmlvalidate.json). Um trace mostra o que um script pede ao three.js, não o que um
navegador desenha, e os seus substitutos respondem a qualquer pergunta, então um trace não diz nada sobre a
versão do three.js.

### Nativamente

A cena é um módulo ES, que os navegadores não carregam de um arquivo: sirva o repositório por HTTP. Da
raiz dele:

| Sistema | Requisitos | Servir as páginas |
|---|---|---|
| Linux | Python 3 | `python3 -m http.server 8000` |
| macOS | Python 3 (`brew install python`) | `python3 -m http.server 8000` |
| Windows | Python 3 de [python.org](https://www.python.org/downloads/), com o lançador `py` | `py -m http.server 8000` |

Depois abra <http://127.0.0.1:8000/computer-graphics/threejs-scene/index.html>; o navegador precisa de
internet para carregar o three.js. Com o Node.js instalado, nesta pasta,
`node tests/served.mjs threejs-scene http://127.0.0.1:8000` confere as páginas contra esse servidor, e
`node tests/trace.mjs scene threejs-scene/script.js` imprime o trace da cena. As conferências de formato e
de lint precisam das ferramentas da [imagem node](../containers/node/web-tools/package.json): nesta pasta,
`npm ci --prefix ../containers/node/web-tools` e depois, com `../containers/node/web-tools/node_modules/.bin`
no `PATH`, `prettier --check threejs-scene` e `eslint threejs-scene/script.js`. Esses comandos foram
conferidos dentro das imagens dos contêineres, e não no macOS nem no Windows.
