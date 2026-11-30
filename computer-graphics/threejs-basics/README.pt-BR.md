[English](README.md) · **Português**

# Fundamentos de three.js

Duas páginas de estudo de three.js: a primeira desenha um cubo que gira um pouco a cada quadro e depois
monta um grupo de duas malhas, e a segunda tem só a parte sobre grupos. Elas mostram o menor programa que
desenha com three.js (uma cena, uma câmera, um renderizador, uma malha e um laço) e como objetos se agrupam
num grafo de cena.

| | |
|---|---|
| Área | [Computação gráfica](../README.pt-BR.md) |
| Linguagem e ferramentas | JavaScript (scripts clássicos) e three.js de uma CDN; prettier, eslint e html-validate |
| Roda em | `node`, com o serviço `web` |

## O que pede

As duas páginas percorrem os primeiros passos com three.js:

- montar uma cena, uma câmera perspectiva e um renderizador WebGL do tamanho da janela;
- desenhar um cubo com um material que colore cada face pela sua normal, e girá-lo num laço de desenho;
- pôr malhas num grupo, esconder uma e tirá-la, e ler os filhos e o pai do grupo.

## Conteúdo

| Arquivo | O que mostra |
|---|---|
| [learning-0.html](learning-0.html) | "Basic Three.js using cdn": carrega o three.js e [learning-0.js](learning-0.js) |
| [learning-0.js](learning-0.js) | um cubo $1 \times 1 \times 1$ com `MeshNormalMaterial`, visto de $z = 5$ por uma câmera com ângulo de visão de 75°, que gira 0,1 radiano em x e em y a cada quadro; depois um grupo que recebe duas malhas com a geometria e o material do cubo, esconde a segunda e a remove |
| [learning-1.html](learning-1.html) | "Basic object usage Three.js using cdn": carrega o three.js e [learning-1.js](learning-1.js) |
| [learning-1.js](learning-1.js) | só a parte sobre grupos, que usa uma `scene`, uma `mesh1` e uma `mesh2` que não declara |
| [style.css](style.css) | uma folha de estilo sem margens e sem barras de rolagem, que nenhuma das páginas cita |

## Como rodar

### Em container

Da raiz do repositório (veja o [guia de execução](../../docs/running.pt-BR.md) para a primeira configuração):

```sh
./run computer-graphics/threejs-basics test     # sobe o serviço web e confere as duas páginas
./run computer-graphics/threejs-basics run      # confere que carregam e imprime os endereços
./run --stop-services                           # para o serviço no fim
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos.

### Nativo

As páginas são scripts clássicos e abrem do arquivo, ou por HTTP como na
[cena](../threejs-scene/README.pt-BR.md#nativo). Para rodar as conferências nativamente, veja
[o README da área](../README.pt-BR.md#nativo).

| Sistema | Requisitos | Abrir as páginas |
|---|---|---|
| Linux | um navegador | abra `learning-0.html` pelo gerenciador de arquivos ou pelo navegador |
| macOS | um navegador | o mesmo |
| Windows | um navegador | o mesmo |

### Exemplo

```text
$ ./run computer-graphics/threejs-basics run
The pages of threejs-basics are served; open them in a browser:
  http://127.0.0.1:8080/computer-graphics/threejs-basics/learning-0.html
  http://127.0.0.1:8080/computer-graphics/threejs-basics/learning-1.html
./run --stop-services stops the web service.
```

Nesses endereços as duas páginas ficam em branco, e o console do navegador diz
`Uncaught ReferenceError: THREE is not defined`: o endereço de onde as páginas carregam o three.js responde
404. O trace dos testes mostra o que `learning-0.js` pede ao three.js quando o three.js está lá:

```text
Mesh#1 = new THREE.Mesh(BoxGeometry#1, MeshNormalMaterial#1)
Scene#1.add(Mesh#1)
PerspectiveCamera#1.position.z = 5
requestAnimationFrame(<function render>)
Mesh#1.rotation.x = 0.1
Mesh#1.rotation.y = 0.1
WebGLRenderer#1.render(Scene#1, PerspectiveCamera#1)
```

## Conceitos

- **O menor programa em three.js.** Uma `Scene`, uma `PerspectiveCamera(75, aspect, 0.1, 1000)`, um
  `WebGLRenderer` cujo canvas entra na página, e uma `Mesh` feita de uma geometria e um material.
- **O laço de desenho.** `render()` pede o próximo quadro com `requestAnimationFrame`, gira o cubo e
  desenha; a velocidade é por quadro, então depende da tela.
- **Grupos.** Um `Group` é um `Object3D` sem forma: o que ele contém se move com ele. Depois das últimas
  linhas, `group.children` tem só `mesh1` e `group.parent` é a cena.

A explicação completa está em [Cenas em three.js](../notes/three-js-scenes.pt-BR.md).

## Testes

```sh
./run computer-graphics/threejs-basics test
```

Sete conferências, cada uma comparada com um arquivo de
[../tests/expected/threejs-basics](../tests/expected/threejs-basics/):

| Conferência | O que demonstra |
|---|---|
| `format` | as páginas, a folha de estilo e os scripts seguem o prettier |
| `lint` | os scripts passam nas regras de [eslint.config.js](../eslint.config.js), menos os três nomes que `learning-1.js` usa sem declarar |
| `validate` | as duas páginas seguem o html-validate:standard e a folha de estilo é CSS válido |
| `references` | o título de cada página e os arquivos que ela carrega |
| `served` | as duas páginas e os seus scripts carregam do serviço web |
| `learning-0` | o trace da primeira página: o cubo, o grupo e mais dois quadros em que o cubo gira |
| `learning-1` | o trace da segunda página: ela para em `scene`, que não declara |

Uma falha imprime a diferença com o arquivo esperado. Os
[testes compartilhados](../README.pt-BR.md#testes-compartilhados) explicam cada script.

## Limitações

- As duas páginas carregam o three.js de `http://threejs.org/build/three.min.js`, que responde 404, então
  num navegador não desenham nada. A [#93](https://github.com/ruanpato/computer-science-studies/issues/93)
  traz uma cena que roda.
- `learning-1.js` usa `scene`, `mesh1` e `mesh2` sem declarar; é um trecho sobre grupos, não um programa,
  e para na segunda linha.
- Em `learning-0.js`, `mesh1` tem o tamanho e o lugar do cubo, então os dois se sobrepõem.
- As páginas também carregam tween.js e stats.js, que não usam e que respondem 404, e nenhuma cita
  [style.css](style.css).
- O cubo gira um ângulo fixo por quadro, então mais rápido numa tela que se atualiza mais rápido.

## Referências

- Documentação do three.js r110; GORTLER, S. J. Foundations of 3D computer graphics. MIT Press, 2012. Veja
  as [referências de computação gráfica](../../docs/references/computer-graphics.md).
