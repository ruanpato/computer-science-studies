[English](three-js-scenes.md) · **Português**

# Cenas em three.js

Uma imagem 3D em tempo real é feita de poucas peças, que todo motor gráfico tem de alguma forma: uma
árvore de objetos posicionados por transformações, uma câmera que os projeta na tela, luzes que dão cor às
superfícies e um laço que desenha um quadro novo muitas vezes por segundo. O three.js chama essas peças de
`Scene`, `PerspectiveCamera`, as luzes e `WebGLRenderer`, e este texto as acompanha nos dois trabalhos da
área.

**Antes de ler:** vetores, produto escalar e multiplicação de matrizes; ângulos em radianos.
**Neste repositório:** [threejs-scene](../threejs-scene/README.pt-BR.md), uma cena com cinco modelos, uma
GUI e teclas que movem a câmera, e [threejs-basics](../threejs-basics/README.pt-BR.md), um cubo girando e
um grupo de malhas.

## O grafo de cena

Todo objeto de uma cena do three.js é um `Object3D`: ele tem uma `position`, uma `rotation` (guardada
também como quatérnio) e uma `scale`, uma lista de `children` e um `parent`. `scene.add(objeto)` torna o
objeto filho da cena; `group.add(malha)` torna a malha filha do grupo. Os objetos formam uma árvore cuja
raiz é a `Scene`, e essa árvore é o grafo de cena.

### Como funciona

Cada objeto transforma as três propriedades numa matriz local, e `Object3D.updateMatrix` a compõe como
translação vezes rotação vezes escala:

$$
M_\text{local} = T(\mathbf{p})\,R(\mathbf{q})\,S(\mathbf{s})
$$

A matriz que coloca o objeto no mundo multiplica as matrizes dos seus ancestrais, da raiz para baixo:

$$
M_\text{mundo} = M_\text{mundo}^\text{pai}\,M_\text{local}
$$

Por isso mover um grupo move tudo o que está nele, e a `position` de um objeto é medida no referencial do
pai. `rotateX(ângulo)` gira o objeto em torno do seu próprio eixo x, no espaço local: multiplica a rotação
atual pela direita, e chamadas seguidas se somam.

### Exemplo resolvido

O chão da cena é uma `PlaneBufferGeometry`, que fica no plano xy com a normal em $+z$. A cena faz
`mesh.rotation.x = -Math.PI / 2`. Uma rotação de $\theta$ em torno de x é

$$
R_x(\theta) =
\begin{pmatrix} 1 & 0 & 0 \\ 0 & \cos\theta & -\sin\theta \\ 0 & \sin\theta & \cos\theta \end{pmatrix},
\qquad
R_x\!\left(-\tfrac{\pi}{2}\right) \begin{pmatrix} 0 \\ 0 \\ 1 \end{pmatrix}
= \begin{pmatrix} 1 & 0 & 0 \\ 0 & 0 & 1 \\ 0 & -1 & 0 \end{pmatrix} \begin{pmatrix} 0 \\ 0 \\ 1 \end{pmatrix}
= \begin{pmatrix} 0 \\ 1 \\ 0 \end{pmatrix}
$$

e a normal passa a apontar para cima, $+y$: o plano virou piso.

A primeira página de estudo monta um grafo pequeno: um grupo adicionado à cena, duas malhas adicionadas ao
grupo, e a segunda malha escondida e removida. Depois dessas linhas, `group.children` tem só `mesh1` e
`group.parent` é a cena, como dizem os comentários no fim de `learning-0.js`.

A cena de [threejs-scene](../threejs-scene/README.pt-BR.md) é uma árvore rasa:

```mermaid
flowchart TD
    S[Scene: cor do céu 0x87ceeb] --> H[HemisphereLight]
    S --> D[DirectionalLight]
    S --> G[chão: Mesh, 20000 x 20000, girado -pi/2 em x]
    S --> B[bikini: o cenário, escala 60]
    S --> SB[SpongeBob, escala 80]
    S --> P[Pickle Rick, escala 10]
    S --> F[Fat Psyduck, escala 90]
    S --> M[Mew, escala 0.4]
```

### Custo

Atualizar as matrizes de mundo visita cada objeto uma vez, $\Theta(n)$ para $n$ objetos, e cada
atualização é um produto de duas matrizes $4 \times 4$, um trabalho constante.

### No código

`init()` em [threejs-scene/script.js](../threejs-scene/script.js) adiciona as luzes e o chão à cena, e cada
callback de `loader.load(...)` posiciona um modelo com `position.set`, `scale.set` e
`rotateY(Math.PI / 2)` antes de `scene.add(model.scene)`. O grupo fica no fim de
[threejs-basics/learning-0.js](../threejs-basics/learning-0.js).

## A câmera e a projeção perspectiva

Uma `PerspectiveCamera(fov, aspect, near, far)` enxerga uma pirâmide cortada por dois planos, o frustum:
`fov` é o ângulo de visão vertical em graus, `aspect` a largura da imagem dividida pela altura, e `near` e
`far` as distâncias dos dois planos. O que está dentro é desenhado; o resto é cortado.

### Como funciona

`updateProjectionMatrix` monta a matriz que leva o frustum ao cubo $[-1, 1]^3$. Com
$f = 1/\tan(\text{fov}/2)$, aspecto $a$, near $n$ e far $F$, ela é

$$
P = \begin{pmatrix}
f/a & 0 & 0 & 0 \\
0 & f & 0 & 0 \\
0 & 0 & \dfrac{F + n}{n - F} & \dfrac{2Fn}{n - F} \\
0 & 0 & -1 & 0
\end{pmatrix}
$$

e, depois do produto, o ponto é dividido pela última coordenada, $-z$: essa divisão é o que deixa pequeno
o que está longe. A câmera só lê `fov` e `aspect` quando essa matriz é recalculada, então uma mudança da janela
precisa definir `camera.aspect` e chamar `camera.updateProjectionMatrix()`, como faz `onWindowResize`.

A uma distância $d$ da câmera, a imagem mostra uma fatia do mundo de altura

$$
h = 2\,d\,\tan(\text{fov}/2)
$$

### Exemplo resolvido

A cena usa `fov = 45`, near 1 e far 50000, e a janela do teste tem 1280 por 720 pixels:

| Grandeza | Valor |
|---|---|
| $a = 1280/720$ | 1,7778 |
| $\tan(22{,}5^\circ)$ | 0,41421 |
| $f$ | 2,41421 |
| $f/a$ | 1,35800 |

A câmera está em $(500, 297, 10)$ e olha para $(440, 197, 10)$, um ponto a 116,62 unidades; a fatia que ela
mostra ali tem $2 \times 116{,}62 \times 0{,}41421 = 96{,}61$ unidades de altura. Ela olha para baixo a
$\arctan(100/60) = 59{,}04^\circ$ do horizonte e, com metade do ângulo de visão, $22{,}5^\circ$, até a borda
de cima da imagem aponta $36{,}54^\circ$ abaixo do horizonte. A primeira imagem é só chão; o céu só aparece
quando a câmera é girada para cima.

Quando a janela passa a 800 por 600, `onWindowResize` põe o aspecto em $1{,}3333$ e recalcula $P$; o trace do
teste da cena mostra os dois passos.

### No código

`init()` cria a câmera e chama `camera.lookAt(new THREE.Vector3(440, 197, 10))`; `onWindowResize()` a
atualiza.

## Luzes e sombreamento de Lambert

Uma superfície parece clara onde a luz cai de frente e escura onde cai de raspão. O modelo de Lambert
escreve isso como o cosseno do ângulo entre a normal $\mathbf{n}$ e a direção $\mathbf{l}$ que vai para a
luz, nunca abaixo de zero:

$$
L_\text{difusa} = k_d \, c_\text{luz} \, \max(0,\ \mathbf{n} \cdot \mathbf{l})
$$

em que $k_d$ é a cor da superfície (aqui, a sua textura) e $c_\text{luz}$ a cor da luz.
`MeshLambertMaterial` calcula isso em cada vértice e interpola ao longo de cada face.

A cena tem duas luzes:

- uma `DirectionalLight`, cuja direção vai da sua posição até o seu alvo, a origem por padrão; todos os
  seus raios são paralelos, como os do sol;
- uma `HemisphereLight`, que tem uma cor de céu e uma cor de chão. O three.js mistura as duas conforme a
  normal aponta para a direção da luz, aqui para cima: o peso é $w = \tfrac12(\mathbf{n} \cdot \mathbf{u}) +
  \tfrac12$, então uma normal para cima recebe a cor do céu, e uma para baixo, a do chão.

### Exemplo resolvido

A normal do piso é $\mathbf{n} = (0, 1, 0)$. A luz direcional está em $(0, 20, 10)$, então

$$
\mathbf{l} = \frac{(0, 20, 10)}{\lVert (0, 20, 10) \rVert} = (0;\ 0{,}8944;\ 0{,}4472),
\qquad \mathbf{n} \cdot \mathbf{l} = 0{,}8944
$$

e o piso recebe 89 % da luz direcional. A luz hemisférica está em $(0, 20, 0)$, bem em cima:
$\mathbf{n} \cdot \mathbf{u} = 1$, $w = 1$, e o piso recebe a cor do céu inteira, `0xffffff`.

As duas são multiplicadas por $k_d$, a cor da textura de grama. A textura não está no repositório, então
nunca chega; num navegador o piso sai preto, e o céu, `scene.background = 0x87ceeb`, sai na cor
$(135, 206, 235)$ onde nenhum objeto o cobre.

## O laço de desenho

O navegador chama `requestAnimationFrame(callback)` uma vez, antes da próxima repintura, em geral tantas
vezes por segundo quanto a tela se atualiza. Um laço pede o próximo quadro a cada quadro:

```text
animate():
    atualiza o que se move
    controls.update()
    requestAnimationFrame(animate)
    renderer.render(scene, camera)
```

`Clock.getDelta()` dá os segundos desde a sua última chamada; uma velocidade em unidades por segundo, vezes
esse delta, move as coisas no mesmo ritmo em qualquer tela.

### Exemplo resolvido

O cubo de estudo gira `0.1` radiano por quadro em torno de x e de y. A 60 quadros por segundo, ele gira
$0{,}1 \times 60 = 6$ radianos por segundo, uma volta em $2\pi/6 \approx 1{,}05$ segundo; numa tela de
120 Hz, duas vezes mais rápido. O Pickle Rick gira do mesmo jeito, `rotateX(0.1)` por quadro. As animações
do Mew usam o delta: `mixer.update(deltaSeconds)` avança cada animação pelo tempo que passou.

## Animações e controles de órbita

Um modelo glTF pode trazer clipes de animação. Um `AnimationMixer` os toca num modelo:
`mixer.clipAction(clip)` dá uma ação, `play()` e `stop()` a iniciam e a param, e `mixer.update(dt)` avança
toda ação que está tocando. Uma ação se repete para sempre, a não ser que o seu `loop` seja
`THREE.LoopOnce`; com `clampWhenFinished`, ela então fica parada no último quadro.

`OrbitControls` move a câmera sobre uma esfera em volta de um `target`. Em coordenadas esféricas, com raio
$r$, ângulo polar $\varphi$ medido a partir de $+y$ e azimute $\theta$, a câmera fica em

$$
\mathbf{c} = \mathbf{t} + r\,(\sin\varphi \sin\theta,\ \cos\varphi,\ \sin\varphi \cos\theta)
$$

A cena começa com a câmera a $(60, 100, 0)$ do alvo: $r = 116{,}62$,
$\varphi = \arccos(100/116{,}62) = 30{,}96^\circ$ e $\theta = 90^\circ$. `maxPolarAngle = Math.PI * 0.5`
para $\varphi$ em $90^\circ$, então a câmera nunca desce abaixo da altura do alvo, e as teclas W, A, S, D,
Shift e Ctrl movem o próprio alvo em 2 unidades ao longo de z, x e y.

## Erros comuns

- **Mudar a câmera sem recalcular a matriz.** `camera.aspect = ...` não muda nada na tela até
  `camera.updateProjectionMatrix()`.
- **Velocidades por quadro.** `rotation.x += 0.1` roda mais rápido numa tela mais rápida; multiplique pelo
  delta de um `Clock` para ter uma velocidade por segundo.
- **Usar um modelo antes de ele carregar.** `loader.load` retorna na hora e chama de volta depois. A GUI da
  cena chega com o Mew, então uma caixa de giro pode ser marcada antes de o Pickle Rick carregar;
  `animate()` confere que o modelo está lá antes de girá-lo, senão o quadro pararia num erro e nenhum outro
  viria.
- **Uma câmera que só vê o chão.** Com o ângulo do exemplo resolvido, a primeira vista da cena não tem céu
  nenhum.
- **Carregar o three.js duas vezes.** `index.html` carrega o three.js r105 como script clássico, e
  `script.js` importa o r110 como módulo; só o módulo é usado.

## Teste-se

1. Por que o piso precisa de `rotation.x = -Math.PI / 2`, e o que $+\pi/2$ faria com a sua normal?
2. Com `fov = 45`, qual a altura da fatia do mundo vista a 500 unidades? (Resposta: cerca de 414 unidades.)
3. Troque o `0.1` de [threejs-basics/learning-0.js](../threejs-basics/learning-0.js) por uma velocidade por
   segundo com um `THREE.Clock` e veja com `./run computer-graphics/threejs-basics test` quais linhas do
   trace mudam.
4. Em que ângulo polar `maxPolarAngle` para a órbita, e o que a câmera veria além dele?

## Referências

- SHIRLEY, P.; MARSCHNER, S. Fundamentals of computer graphics. 3. ed. A K Peters, 2009. Para
  transformações, visualização e sombreamento.
- ANGEL, E.; SHREINER, D. Interactive computer graphics. 6. ed. Addison-Wesley, 2012. Para o pipeline, a
  câmera e a iluminação num programa OpenGL.
- HUGHES, J. F. et al. Computer graphics: principles and practice. 3. ed. Addison-Wesley, 2014. Para grafos
  de cena e a câmera.
- GORTLER, S. J. Foundations of 3D computer graphics. MIT Press, 2012. Para referenciais, rotações e
  projeção, com as matrizes deduzidas.
- DUNN, F.; PARBERRY, I. 3D math primer for graphics and game development. 2. ed. A K Peters, 2011. Para
  vetores, matrizes, rotações e coordenadas esféricas.
- Documentação do three.js, versão r110, para cada classe citada acima.

Todas estão listadas, com os ISBNs, nas [referências de computação gráfica](../../docs/references/computer-graphics.md).
