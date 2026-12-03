[English](three-js-scenes.md) · **Português**

# Cenas em three.js

Uma imagem 3D em tempo real é feita de poucas peças, que todo motor gráfico tem de alguma forma: uma
árvore de objetos posicionados por transformações, uma câmera que os projeta na tela, luzes que dão cor às
superfícies e um laço que desenha um quadro novo muitas vezes por segundo. O three.js chama essas peças de
`Scene`, `PerspectiveCamera`, as luzes e `WebGLRenderer`, e este texto as acompanha nos dois trabalhos da
área que o usam. O que acontece com um triângulo depois disso está em [O pipeline gráfico](graphics-pipeline.pt-BR.md).

**Antes de ler:** vetores, produto escalar e multiplicação de matrizes; ângulos em radianos.
**Neste repositório:** [threejs-scene](../threejs-scene/README.pt-BR.md), uma parada de ônibus no deserto feita de
esferas, cilindros e caixas, com um painel e teclas que movem a câmera, e [threejs-basics](../threejs-basics/README.pt-BR.md), um cubo girando e
um grupo de malhas.

## O grafo de cena

Todo objeto de uma cena do three.js é um `Object3D`: ele tem uma `position`, uma `rotation` (guardada
também como quatérnio) e uma `scale`, uma lista de `children` e um `parent`. `scene.add(objeto)` torna o
objeto filho da cena; `group.add(malha)` torna a malha filha do grupo. Os objetos formam uma árvore cuja
raiz é a `Scene`, e essa árvore é o grafo de cena.

### Como funciona

Cada objeto transforma as três propriedades numa matriz local, e `Object3D.updateMatrix` a compõe como
translação vezes rotação vezes escala:

```math
M_\text{local} = T(\mathbf{p})\,R(\mathbf{q})\,S(\mathbf{s})
```

A matriz que coloca o objeto no mundo multiplica as matrizes dos seus ancestrais, da raiz para baixo:

```math
M_\text{mundo} = M_\text{mundo}^\text{pai}\,M_\text{local}
```

Por isso mover um grupo move tudo o que está nele, e a `position` de um objeto é medida no referencial do
pai. `rotateX(ângulo)` gira o objeto em torno do seu próprio eixo x, no espaço local: multiplica a rotação
atual pela direita, e chamadas seguidas se somam.

### Exemplo resolvido

O chão da cena é uma `PlaneGeometry`, que fica no plano xy com a normal em $+z$. A cena faz
`ground.rotation.x = -Math.PI / 2`. Uma rotação de $\theta$ em torno de x é

```math
R_x(\theta) =
\begin{pmatrix} 1 & 0 & 0 \\ 0 & \cos\theta & -\sin\theta \\ 0 & \sin\theta & \cos\theta \end{pmatrix},
\qquad
R_x\!\left(-\tfrac{\pi}{2}\right) \begin{pmatrix} 0 \\ 0 \\ 1 \end{pmatrix}
= \begin{pmatrix} 1 & 0 & 0 \\ 0 & 0 & 1 \\ 0 & -1 & 0 \end{pmatrix} \begin{pmatrix} 0 \\ 0 \\ 1 \end{pmatrix}
= \begin{pmatrix} 0 \\ 1 \\ 0 \end{pmatrix}
```

e a normal passa a apontar para cima, $+y$: o plano virou piso.

A primeira página de estudo monta um grafo pequeno: um grupo adicionado à cena, duas malhas adicionadas ao
grupo, e a segunda malha escondida e removida. Depois dessas linhas, `group.children` tem só `mesh1` e
`group.parent` é a cena, como dizem os comentários no fim de `learning-0.js`.

A cena de [threejs-scene](../threejs-scene/README.pt-BR.md) é uma árvore mais funda. Uma parte dela:

```mermaid
flowchart TD
    S[Scene] --> H[HemisphereLight]
    S --> D[DirectionalLight]
    S --> G["chão: Mesh, girado -pi/2 em x"]
    S --> B[barril]
    S --> C["cacto: em (-1,7; 0; 1,1), girado 18 graus em y"]
    C --> K[corpo do cacto]
    K --> T[tronco, olhos, boca, flor]
    K --> L[braço esquerdo]
    K --> R["braço direito: em (0,3; 1,2; 0)"]
    R --> F[quatro malhas]
```

O braço acena quando o grupo dele gira, e as quatro malhas vão junto. O cacto pula quando o corpo se move, e os braços também vão.
Onde fica o ombro do braço direito no mundo? A posição dele, $(0{,}3;\ 1{,}2;\ 0)$, é girada pelos $18^\circ$ do cacto e depois
levada para onde o cacto está:

```math
\begin{pmatrix} -1{,}7 \\ 0 \\ 1{,}1 \end{pmatrix} +
\begin{pmatrix} 0{,}3\cos 18^\circ \\ 1{,}2 \\ -0{,}3\,\mathrm{sen}\, 18^\circ \end{pmatrix}
= \begin{pmatrix} -1{,}415 \\ 1{,}2 \\ 1{,}007 \end{pmatrix}
```

### Custo

Atualizar as matrizes de mundo visita cada objeto uma vez, $\Theta(n)$ para $n$ objetos, e cada
atualização é um produto de duas matrizes $4 \times 4$, um trabalho constante.

### No código

Os objetos são dados, em [threejs-scene/objects.js](../threejs-scene/objects.js): uma parte tem uma forma ou partes próprias, e
`createObject`, em [build-objects.js](../threejs-scene/build-objects.js), faz uma `Mesh` ou um `Group` de cada uma. `init()`, em
[script.js](../threejs-scene/script.js), as adiciona à cena, com as luzes e o chão. Um grupo menor fica no fim de
[threejs-basics/learning-0.js](../threejs-basics/learning-0.js).

## Formas e texturas

Uma placa de vídeo desenha triângulos, então toda forma é feita deles. Uma `BoxGeometry` tem 12. Uma `CylinderGeometry` com $n$ faces
em volta tem $2n$ triângulos no lado e $n$ em cada ponta. Mais faces fazem uma forma mais redonda e levam mais tempo para desenhar. As
normais fazem uma parte do trabalho: cada vértice de uma esfera tem a normal da esfera, e não a do seu triângulo, então a luz muda aos
poucos ao longo das faces. `flatShading` usa a normal do triângulo, e as faces aparecem.

Uma **textura** é uma imagem posta numa superfície. Cada vértice tem coordenadas $(u, v)$ nela, de 0 a 1, e um pixel entre os vértices
recebe a cor que está entre elas. Com `RepeatWrapping` e `repeat.set(80, 80)`, os mesmos 128 por 128 pixels cobrem o chão 80 vezes em
cada direção. A borda esquerda tem de continuar a direita, ou cada cópia mostra uma emenda.

### Exemplo resolvido

A areia é calculada, em [sand.js](../threejs-scene/sand.js). Com $x$ e $y$ em pixels e

$$
u = \frac{2\pi x}{128}, \qquad v = \frac{2\pi y}{128},
$$

as ondas são $`\mathrm{sen}(6v + 0{,}9\,\mathrm{sen}\,u + 0{,}5\,\mathrm{sen}\,2u)`$. O termo $6v$ faz seis ondas de baixo até em cima, e
os outros dois as entortam. Todo ângulo é um número inteiro de voltas na borda da imagem, então o valor em $x = 128$ é o de $x = 0$, e não
há emenda.

Longe, muitos pixels da textura caem num pixel da tela. Ler só um deles faz a areia tremer quando a câmera se move. A placa guarda cópias
menores da textura, cada uma com a metade da largura da anterior, e lê a cópia do tamanho certo. São os **mipmaps**, e eles ocupam um
terço a mais de memória:

$$
1 + \frac14 + \frac1{16} + \cdots = \frac43
$$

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

```math
h = 2\,d\,\tan(\text{fov}/2)
```

### Exemplo resolvido

A cena usa `fov = 45`, near 0,1 e far 200. Numa janela de 1280 por 720 pixels:

| Grandeza | Valor |
|---|---|
| $a = 1280/720$ | 1,7778 |
| $\tan(22{,}5^\circ)$ | 0,41421 |
| $f$ | 2,41421 |
| $f/a$ | 1,35800 |

A câmera está em $(7{,}3;\ 4;\ 10{,}5)$ e olha para $(0{,}9;\ 1{,}1;\ 0)$, um ponto a 12,63 metros; a fatia que ela mostra ali tem
$2 \times 12{,}63 \times 0{,}41421 = 10{,}47$ metros de altura. Ela olha para baixo a
$\mathrm{arcsen}(2{,}9/12{,}63) = 13{,}27^\circ$ do horizonte. A metade do ângulo de visão é $22{,}5^\circ$, então a borda de cima da
imagem aponta $9{,}23^\circ$ acima do horizonte, e há céu na primeira vista.

Quando a janela passa a 800 por 600, `onWindowResize` põe o aspecto em $1{,}3333$ e recalcula $P$, e uma bola continua redonda.

### No código

`init()` cria a câmera, `resetView()` a põe no seu primeiro lugar, e `onWindowResize()` a atualiza. Um teste muda o tamanho da janela e
compara o aspecto.

## Luzes e sombreamento de Lambert

Uma superfície parece clara onde a luz cai de frente e escura onde cai de raspão. O modelo de Lambert
escreve isso como o cosseno do ângulo entre a normal $\mathbf{n}$ e a direção $\mathbf{l}$ que vai para a
luz, nunca abaixo de zero:

```math
L_\text{difusa} = k_d \, c_\text{luz} \, \max(0,\ \mathbf{n} \cdot \mathbf{l})
```

em que $c_\text{luz}$ é a cor da luz vezes a sua força, e $k_d$ diz quanto de cada cor a superfície devolve: a cor dela, $c$,
dividida por $\pi$, porque a luz que chega sai em todas as direções de uma meia esfera. `MeshLambertMaterial` calcula isso em cada
pixel, com a normal interpolada ao longo da face.

A cena tem duas luzes:

- uma `DirectionalLight`, o sol, cuja direção vai da sua posição até o seu alvo, a origem por padrão; todos os
  seus raios são paralelos;
- uma `HemisphereLight`, que tem uma cor de céu e uma cor de chão. O three.js mistura as duas conforme a
  normal aponta para a direção da luz, aqui para cima: o peso é $`w = \tfrac12(\mathbf{n} \cdot \mathbf{u}) +
  \tfrac12`$, então uma normal para cima recebe a cor do céu, e uma para baixo, a do chão.

### Exemplo resolvido

Uma placa cinza, `0x808080`, está deitada no chão, então a sua normal é $\mathbf{n} = (0, 1, 0)$. Às 10 da manhã o sol da cena está em
$(10;\ 17{,}32;\ 9)$:

$$
\mathbf{l} = \frac{(10;\ 17{,}32;\ 9)}{\lVert (10;\ 17{,}32;\ 9) \rVert} = (0{,}456;\ 0{,}790;\ 0{,}410),
\qquad \mathbf{n} \cdot \mathbf{l} = 0{,}790
$$

A luz hemisférica vem bem de cima: $\mathbf{n} \cdot \mathbf{u} = 1$, $w = 1$, e a placa recebe a cor do céu inteira, branca. O sol tem
uma força de 2,6 e o céu de 1,6, então a luz que chega no vermelho, em que o sol tem o valor 1, é

$$
2{,}6 \times 1 \times 0{,}790 + 1{,}6 = 3{,}653
$$

Uma cor como `0x80`, 128 de 255, é escrita em sRGB, em que passos iguais parecem iguais, e a luz tem de ser somada em valores
proporcionais a ela. Neles `0x80` é 0,216, e não 0,5:

| Canal | Cor do sol | em luz | Luz que chega | $\times\ 0{,}216/\pi$ | de volta ao sRGB |
|---|---|---|---|---|---|
| vermelho | 255 | 1 | 3,653 | 0,251 | 137 |
| verde | 244 | 0,905 | 3,458 | 0,238 | 134 |
| azul | 221 | 0,723 | 3,085 | 0,212 | 127 |

Um teste põe essa placa na cena e lê o pixel dela, que tem de estar a no máximo 3 de $(137, 134, 127)$ em cada canal.

### Sombras

A fórmula conhece a placa e a luz, e não o que está entre elas. Para as sombras, a cena é desenhada mais uma vez, de onde o sol está, e só
as distâncias são guardadas. Um ponto está na sombra quando o sol vê algo mais perto na direção dele. A imagem das distâncias tem 2048 por
2048 pixels para 18 por 18 metros, então um pixel dela tem 9 milímetros de largura, e a borda de uma sombra é nítida até aí.

## O laço de desenho

O navegador chama uma vez a função dada a `requestAnimationFrame`, antes da próxima repintura, em geral tantas vezes por segundo quanto a
tela se atualiza. Um laço pede o próximo quadro a cada quadro. `renderer.setAnimationLoop(animate)` faz os pedidos:

```text
animate(tempo):
    timer.update(tempo)
    move o que se move, pela sua velocidade vezes timer.getDelta()
    controls.update()
    renderer.render(scene, camera)
```

`Timer.getDelta()` dá os segundos entre os dois últimos quadros; uma velocidade em unidades por segundo, vezes esse delta, move as coisas
no mesmo ritmo em qualquer tela. (Programas mais antigos usam `Clock`, que a versão 183 do three.js marcou como obsoleto.)

### Exemplo resolvido

O cubo de estudo gira `0.1` radiano por quadro em torno de x e de y. A 60 quadros por segundo, ele gira
$0{,}1 \times 60 = 6$ radianos por segundo, uma volta em $2\pi/6 \approx 1{,}05$ segundo; numa tela de
120 Hz, duas vezes mais rápido. O barril da cena gira 3 radianos por segundo. A 60 quadros por segundo isso dá $3/60 = 0{,}05$ por quadro,
e a 5 quadros por segundo, num computador sem placa de vídeo, $3/5 = 0{,}6$: nos dois casos uma volta leva
$2\pi/3 \approx 2{,}09$ segundos.

## Animações e controles de órbita

Uma animação é uma lista de **quadros-chave**: neste segundo, esta parte tem esta posição ou esta rotação. Entre dois deles o valor é
interpolado, uma posição ao longo de uma reta, e uma rotação, guardada como quatérnio, ao longo do arco mais curto a uma velocidade
constante. Um `AnimationClip` guarda as trilhas, uma para cada parte que se move. Um `AnimationMixer` toca clipes num modelo:
`mixer.clipAction(clip)` dá uma ação, `play()` e `stop()` a iniciam e a param, e `mixer.update(dt)` avança toda ação que está
tocando. Uma ação se repete para sempre, a não ser que o seu `loop` seja `THREE.LoopOnce`.

O cacto acena com uma trilha, para o braço direito. O braço gira em z até $-45^\circ$ em 0,4 segundo e até $-15^\circ$ em 0,7 segundo. Em
0,55 segundo, metade do caminho, ele está em $-30^\circ$. O último quadro-chave, em 2 segundos, é o primeiro de novo, então a repetição não
tem um salto.

`OrbitControls` move a câmera sobre uma esfera em volta de um `target`. Em coordenadas esféricas, com raio
$r$, ângulo polar $\varphi$ medido a partir de $+y$ e azimute $\theta$, a câmera fica em

```math
\mathbf{c} = \mathbf{t} + r\,(\sin\varphi \sin\theta,\ \cos\varphi,\ \sin\varphi \cos\theta)
```

A cena começa com a câmera a $(6{,}4;\ 2{,}9;\ 10{,}5)$ do alvo: $r = 12{,}63$,
$\varphi = \arccos(2{,}9/12{,}63) = 76{,}73^\circ$ e $\theta = \arctan(6{,}4/10{,}5) = 31{,}36^\circ$. `maxPolarAngle = Math.PI * 0.5`
para $\varphi$ em $90^\circ$, então a câmera nunca desce abaixo da altura do alvo, e o alvo fica pelo menos 0,3 metro acima do chão. As
teclas movem o alvo e a câmera pelo mesmo vetor. W vai para onde a câmera olha, no nível do chão: $(0, 0, -1)$ girado de $\theta$ em
torno de y.

## Erros comuns

- **Mudar a câmera sem recalcular a matriz.** `camera.aspect = ...` não muda nada na tela até
  `camera.updateProjectionMatrix()`.
- **Velocidades por quadro.** `rotation.x += 0.1` roda mais rápido numa tela mais rápida; multiplique pelo
  delta de um `Timer` para ter uma velocidade por segundo.
- **Girar em torno do ponto errado.** Um grupo gira em torno da sua própria origem. A origem de um braço tem de estar no ombro, e a de um
  barril, no meio dele.
- **Somar luz em sRGB.** Uma textura de cor tem de dizer que é sRGB (`texture.colorSpace = THREE.SRGBColorSpace`), ou a imagem sai
  desbotada.
- **Duas cópias do three.js.** Um módulo que carrega a sua própria cópia tem outra `Mesh` e outro `Vector3`, e testes como
  `instanceof` falham. O import map da página dá o mesmo arquivo a todo `import "three"`.
- **Uma versão que muda.** Um endereço sem versão um dia entrega outra biblioteca. O `package-lock.json` tem a versão e a soma de
  verificação.

## Teste-se

1. Por que o piso precisa de `rotation.x = -Math.PI / 2`, e o que $+\pi/2$ faria com a sua normal?
2. Com `fov = 45`, qual a altura da fatia do mundo vista a 500 unidades? (Resposta: cerca de 414 unidades.)
3. Troque o `0.1` de [threejs-basics/learning-0.js](../threejs-basics/learning-0.js) por uma velocidade por
   segundo com um `THREE.Clock` e veja com `./run computer-graphics/threejs-basics test` quais linhas do
   trace mudam.
4. No painel da cena, ponha o sol na força 0. De que cor fica então a placa cinza do exemplo resolvido?
   (Resposta: 1,6 de luz nos três canais, então $(93, 93, 93)$.)
5. Ligue o wireframe e conte os triângulos de um poste. Qual número de `build-objects.js` está por trás deles?
6. Em que ângulo polar `maxPolarAngle` para a órbita, e o que a câmera veria além dele?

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
- Documentação do three.js, para cada classe citada acima: da versão r187 para a cena, e da r110 para as páginas de estudo.

Todas estão listadas, com os ISBNs, nas [referências de computação gráfica](../../docs/references/computer-graphics.md).
