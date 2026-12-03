[English](graphics-pipeline.md) · **Português**

# O pipeline gráfico

Uma placa de vídeo desenha triângulos, e desenha todos do mesmo jeito: os cantos passam por uma cadeia de matrizes, o triângulo vira um conjunto de pixels, cada
pixel guarda o triângulo mais próximo, e o pixel ganha uma cor da luz naquele ponto. Este texto segue um triângulo por essa cadeia, com números pequenos o bastante
para o papel.

**Antes de ler:** vetores, produto escalar e vetorial, e multiplicação de matrizes. [Cenas em three.js](three-js-scenes.pt-BR.md) mostra as mesmas peças por fora.
**Neste repositório:** o [software-rasteriser](../software-rasteriser/README.pt-BR.md) faz cada passo abaixo em C, sem biblioteca gráfica. O
[traçado de raios](ray-tracing.pt-BR.md) é a outra maneira de desenhar os mesmos triângulos.

## Um vértice por quatro referenciais

Um vértice é escrito no referencial da sua própria malha. Ele tem que acabar num lugar da tela, e chega lá em passos que têm uma tarefa cada um:

| Referencial | O que é a origem | Como um ponto chega lá |
|---|---|---|
| objeto | o meio da malha | é escrito ali |
| mundo | um lugar da cena | a matriz de modelo: esticar, depois girar, depois mover |
| câmera | o olho, que olha ao longo de $-z$ | a matriz de visão |
| espaço de recorte | o olho, com a vista transformada num cubo | a matriz de projeção |

Os pontos têm um quarto número, $w = 1$. Com ele, uma matriz $4 \times 4$ também move um ponto, porque a última coluna é multiplicada por 1. Uma direção tem $w = 0$, e
nenhuma matriz a move.

### Como funciona

Uma matriz multiplica o vetor coluna à sua direita, então num produto a última matriz acontece primeiro:

```math
\mathbf{p}_\text{recorte} = P\,V\,M\,\mathbf{p}, \qquad M = T\,R\,S
```

A matriz de visão é feita de três vetores unitários: $\mathbf{b}$ do alvo para o olho, $\mathbf{r}$ para a direita e $\mathbf{u}$ para cima. As suas linhas são esses
vetores, e a última coluna traz o olho $\mathbf{e}$ para a origem:

```math
V = \begin{bmatrix}
r_x & r_y & r_z & -\mathbf{r} \cdot \mathbf{e} \cr
u_x & u_y & u_z & -\mathbf{u} \cdot \mathbf{e} \cr
b_x & b_y & b_z & -\mathbf{b} \cdot \mathbf{e} \cr
0 & 0 & 0 & 1
\end{bmatrix}
```

A perspectiva deixa as coisas menores em proporção à distância, e uma matriz não sabe dividir. Então a projeção põe a distância em $w$, e a divisão vem depois. Com um
ângulo vertical $\theta$, a proporção $a$ (largura sobre altura) e os planos às distâncias $n$ e $f$:

```math
P = \begin{bmatrix}
c / a & 0 & 0 & 0 \cr
0 & c & 0 & 0 \cr
0 & 0 & \frac{n + f}{n - f} & \frac{2 n f}{n - f} \cr
0 & 0 & -1 & 0
\end{bmatrix}, \qquad c = \frac{1}{\tan(\theta / 2)}
```

Depois da divisão por $w$, o que a câmera vê está dentro do cubo de $-1$ a $1$, com $-1$ no plano próximo e $1$ no distante.

### Exemplo resolvido

A câmera está na origem e olha ao longo de $-z$, com 90° e uma imagem quadrada, então $c = 1$ e $a = 1$. Os planos estão em $n = 1$ e $f = 5$, o que dá
$(1 + 5) / (1 - 5) = -1.5$ e $2 \cdot 5 / (1 - 5) = -2.5$ na terceira linha. O triângulo já está no mundo:

| | Ponto $(x, y, z)$ | No espaço de recorte $(x, y, -1.5 z - 2.5, -z)$ | Dividido por $w$ | Numa tela de 8 por 8 |
|---|---|---|---|---|
| A | $(-1, -1, -2)$ | $(-1, -1, 0.5, 2)$ | $(-0.5, -0.5, 0.25)$ | $(2, 6)$ |
| B | $(4, -4, -4)$ | $(4, -4, 3.5, 4)$ | $(1, -1, 0.875)$ | $(8, 8)$ |
| C | $(0, 2, -2)$ | $(0, 2, 0.5, 2)$ | $(0, 1, 0.25)$ | $(4, 0)$ |

A última coluna é $(x + 1) / 2 \cdot 8$ e $(1 - y) / 2 \cdot 8$: na tela, $y$ desce.

### Uma normal não é uma direção

Uma normal diz para onde uma superfície está virada, e tem que continuar perpendicular à superfície. Tome uma rampa que vai ao longo de $(1, -1, 0)$, com a normal
$(1, 1, 0)$, e estique-a para o dobro da largura. A rampa agora vai ao longo de $(2, -1, 0)$. A mesma matriz levaria a normal para $(2, 1, 0)$, cujo produto escalar com a
rampa é $3$. A normal certa é $(1, 2, 0)$, a menos do comprimento: $2 - 2 = 0$.

A regra vem desse produto escalar. Se os pontos passam por $M$, as normais passam por uma matriz $N$ com $(N \mathbf{n})^T (M \mathbf{t}) = \mathbf{n}^T \mathbf{t}$ para toda
direção $\mathbf{t}$ da superfície, então $N^T M = I$ e

```math
N = (M^{-1})^T
```

Numa rotação a inversa é a transposta e $N = M$, e por isso o erro só aparece no que é esticado.

### No código

`look_at`, `perspective` e `transform_normal` estão em [vec.c](../software-rasteriser/src/vec.c), e `transform_vertices`, em
[pipeline.c](../software-rasteriser/src/pipeline.c), as aplica.

## Recorte

A divisão por $w$ é certa para o que está na frente do olho. Um ponto atrás dele tem $w$ negativo, e a divisão o vira ao contrário: ele cairia na tela, de cabeça para baixo. Um
ponto no plano do olho tem $w = 0$ e não cai em lugar nenhum. Então o que está mais perto do que o plano próximo tem que sair antes da divisão.

### Como funciona

No espaço de recorte o plano próximo é $z = -w$, e $d = w + z$ é positivo do lado visível. O algoritmo de Sutherland e Hodgman anda em volta do polígono:

```text
para cada aresta de P a Q:
    se d(P) >= 0: guarde P
    se d(P) e d(Q) têm sinais diferentes:
        t = d(dentro) / (d(dentro) - d(fora))      dentro e fora: as duas pontas da aresta
        guarde dentro + t (fora - dentro)
```

Um triângulo cortado por um plano vira nada, um triângulo ou um quadrilátero, que é dividido em dois outra vez. O mesmo passeio serve para os outros planos da vista, um
depois do outro.

### Exemplo resolvido

A aresta vai de $(0, 0, -5)$, 5 metros na frente do olho, a $(0, 0, 3)$, 3 metros atrás dele, e o plano próximo está a 1 metro. Com $n = 1$ e $f = 5$ como acima,
$d = w + z_\text{recorte} = -z - 1.5 z - 2.5 = -2.5 z - 2.5$. Nas pontas ele é $10$ e $-10$, então $t = 10 / 20 = 0.5$ e o corte está em $z = -5 + 0.5 \cdot 8 = -1$: no plano
próximo, como deve ser.

Dois triângulos que dividem a aresta podem andar por ela em sentidos opostos. Se um calculasse o corte de P para Q e o outro de Q para P, os últimos bits poderiam diferir, e uma
linha de pixels poderia ficar aberta entre eles. Começar sempre na ponta que está dentro dá aos dois os mesmos números.

### No código

`clip_polygon` e `cross_plane`, em [pipeline.c](../software-rasteriser/src/pipeline.c). Cada canto novo também guarda quanto tem dos três cantos do triângulo da malha, e todo o
resto é interpolado a partir disso.

## Que pixels um triângulo cobre

Ande em volta de um triângulo, sempre com o lado de dentro na mesma mão. Um ponto está dentro quando está nessa mão das três arestas.

### Como funciona

Para uma aresta de $\mathbf{a}$ a $\mathbf{b}$ e um ponto $\mathbf{p}$, a função de aresta é o produto vetorial de dois vetores da tela:

```math
E_{ab}(\mathbf{p}) = (b_x - a_x)(p_y - a_y) - (b_y - a_y)(p_x - a_x)
```

O seu sinal é o lado, e o seu valor é o dobro da área do triângulo $(\mathbf{a}, \mathbf{b}, \mathbf{p})$. Os três triângulos pequenos em volta de $\mathbf{p}$ enchem o grande, então as
suas áreas, divididas pela do todo, somam 1. Essas são as coordenadas baricêntricas: quanto $\mathbf{p}$ tem de cada canto.

De um pixel para o próximo à direita, $E_{ab}$ muda de $-(b_y - a_y)$, e para a próxima linha de $b_x - a_x$. O teste de um pixel são três somas e três comparações, que é a ideia
do artigo de Pineda.

### Exemplo resolvido

O triângulo da tabela é A $(2, 6)$, B $(8, 8)$ e C $(4, 0)$ na tela. Indo de A a C e a B, a área é positiva onde $y$ desce:

```math
E_{AC}(B) = (4 - 2)(8 - 6) - (0 - 6)(8 - 2) = 4 + 36 = 40
```

O pixel na coluna 4 e na linha 4 tem o meio em $\mathbf{p} = (4.5, 4.5)$:

```math
\begin{aligned}
E_{CB}(\mathbf{p}) &= (8 - 4)(4.5 - 0) - (8 - 0)(4.5 - 4) = 14 &&\Rightarrow \lambda_A = 14 / 40 = 0.35 \cr
E_{AC}(\mathbf{p}) &= (4 - 2)(4.5 - 6) - (0 - 6)(4.5 - 2) = 12 &&\Rightarrow \lambda_B = 12 / 40 = 0.30 \cr
E_{BA}(\mathbf{p}) &= (2 - 8)(4.5 - 8) - (6 - 8)(4.5 - 8) = 14 &&\Rightarrow \lambda_C = 14 / 40 = 0.35
\end{aligned}
```

Os três são positivos, então o pixel está coberto, e eles somam 1.

### Os pixels numa aresta

Quando $E = 0$, o meio do pixel está na própria aresta. Se os dois triângulos de uma aresta comum o pegassem, ele seria pintado duas vezes, o que aparece quando as cores são misturadas; se
nenhum pegasse, haveria um buraco. A regra que as placas de vídeo usam é que um triângulo é dono das suas arestas de cima e da esquerda:

- uma aresta de cima é horizontal e o triângulo está embaixo dela;
- uma aresta da esquerda não é horizontal e o triângulo está à sua direita.

A aresta comum é a da direita, ou a de baixo, para o outro triângulo, então exatamente um deles é dono do pixel. Outro jeito de ver a regra: mova todo meio um tantinho para a direita, e um
tantinho muito menor para baixo. Nenhum meio fica mais numa aresta, e as respostas são as mesmas.

"Exatamente" precisa de números inteiros. Os cantos são arredondados a 1/256 de pixel, e com uma tela de no máximo $2^{14}$ amostras de cada lado as funções de aresta cabem em 53 bits,
sem nenhum arredondamento depois disso.

### No código

`edge` e `owns_edge` estão em [pipeline.h](../software-rasteriser/src/pipeline.h), e `rasterise_triangle`, em [pipeline.c](../software-rasteriser/src/pipeline.c), anda pelos pixels.

## Que triângulo está na frente

Duas respostas vêm antes de qualquer pixel. Uma forma fechada nunca mostra o lado de dentro dos seus triângulos, e na tela esses têm os cantos na ordem contrária: o sinal da área diz quais são.
Isso é o descarte das faces de trás, que tira cerca de metade dos triângulos de uma forma fechada.

Para o resto, o z-buffer guarda a menor profundidade vista até agora em cada pixel, junto com o triângulo que a tinha. Os triângulos podem vir em qualquer ordem, também quando atravessam uns aos
outros.

### Exemplo resolvido

No exemplo, a profundidade depois da divisão é $0.25$ em A e C e $0.875$ em B. Um plano continua um plano no espaço de recorte e depois da divisão, então $z / w$ é interpolado com as
coordenadas da tela:

```math
0.35 \cdot 0.25 + 0.30 \cdot 0.875 + 0.35 \cdot 0.25 = 0.4375
```

Isso não é a metade do caminho entre os planos. De $z / w = 1.5 - 2.5 / w$, a distância é $w = 2.5 / (1.5 - 0.4375) = 2.35$ metros. A maior parte dos números de $-1$ a $1$ é gasta perto do plano
próximo: com os planos a 0,1 e a 200 metros, metade deles já acabou a 0,2 metro. Um plano próximo perto demais deixa poucos números para o resto da cena.

### Custo

Com $T$ triângulos e $F$ fragmentos (pixels, contados uma vez para cada triângulo sobre eles), o custo é $O(T + F)$, e a memória é uma profundidade e um número para cada pixel. A parada de ônibus tem
26.768 triângulos e, em 640 por 400, 284.647 fragmentos para 204.227 pixels com algo na frente: 1,4 para cada um.

A ordem clássica é calcular a cor de cada fragmento e jogá-la fora quando vem algo mais próximo. O rasterizador deste repositório guarda só o número do triângulo e calcula as cores no fim, uma vez para
cada pixel, o que também mantém as etapas separadas.

## A perspectiva no meio de um triângulo

Olhe ao longo de um muro. Os tijolos que estão longe são estreitos na tela, então metade do muro na tela não é metade do muro. As coordenadas baricêntricas da tela são certas para a tela e erradas
para o muro.

### Como funciona

O que muda em linha reta na tela é $1 / w$, e todo valor dividido por $w$. Então divida, interpole e desfaça a divisão:

```math
\mu_i = \frac{\lambda_i / w_i}{\sum_j \lambda_j / w_j}
```

Os $\mu_i$ são as coordenadas baricêntricas no mundo, para a posição, a normal e o lugar na textura.

### Exemplo resolvido

Um muro começa a 1 metro, na borda esquerda da tela, e termina a 3 metros, na direita. A um quarto do caminho na tela, $\lambda = (0.75, 0.25)$:

```math
\mu_\text{longe} = \frac{0.25 / 3}{0.75 / 1 + 0.25 / 3} = \frac{0.0833}{0.8333} = 0.1
```

Um décimo do muro, e não um quarto. No triângulo de antes, $1 / w$ no pixel é $0.35 / 2 + 0.30 / 4 + 0.35 / 2 = 0.425$, e

```math
\mu_A = \frac{0.175}{0.425} = \frac{7}{17}, \qquad \mu_B = \frac{0.075}{0.425} = \frac{3}{17}, \qquad \mu_C = \frac{7}{17}
```

O ponto está em $z = -2 \cdot \frac{14}{17} - 4 \cdot \frac{3}{17} = -2.35$, que é a distância que o z-buffer deu.

### No código

`fragment_at`, em [pipeline.c](../software-rasteriser/src/pipeline.c). Com `--interpolation affine` o programa não faz a divisão, e o tabuleiro das bolinhas de gude entorta na diagonal dos seus dois
triângulos.

## A luz de um ponto

O modelo de Phong soma três tipos de luz que saem de um ponto em direção ao olho:

- **ambiente**: a luz que vem de todo lado, depois de dar voltas pela cena;
- **difusa**: a que uma superfície fosca espalha em todas as direções. O mesmo feixe cobre mais de uma superfície que está virada para outro lado, então ele conta pelo cosseno do ângulo entre a normal
  e a luz;
- **especular**: o brilho de uma superfície lisa, em volta da direção em que um espelho mandaria a luz.

### Como funciona

Todos os vetores têm comprimento 1 e saem do ponto: $\mathbf{n}$ é a normal, $\mathbf{l}_i$ vai para a luz $i$, $\mathbf{v}$ vai para o olho, e
$\mathbf{r}_i = 2 (\mathbf{n} \cdot \mathbf{l}_i) \mathbf{n} - \mathbf{l}_i$ é a direção do espelho.

```math
L = k_d \left( L_a + \sum_i L_i \max(0, \mathbf{n} \cdot \mathbf{l}_i) \right) + k_s \sum_i L_i \max(0, \mathbf{r}_i \cdot \mathbf{v})^m
```

$k_d$ é a cor da superfície e $k_s$ a força do brilho. O expoente $m$ o deixa estreito: com $m = 10$, a 30° da direção do espelho o brilho tem $0.866^{10} = 0.24$ da sua força, e com $m = 90$ quase nada. Uma
luz atrás da superfície não dá nada.

### Exemplo resolvido

Uma superfície está virada para cima, a luz vem de 60° da normal com força $0.8$, a luz ambiente é $0.3$, e a superfície tem $k_d = 1$, $k_s = 0.5$ e $m = 10$. Com o olho exatamente na direção do espelho:

```math
L = 1 \cdot (0.3 + 0.8 \cdot \cos 60^\circ) + 0.5 \cdot 0.8 \cdot 1^{10} = 0.7 + 0.4 = 1.1
```

Isso é mais do que a tela mostra, e fica branco. Com o olho bem em cima, a 60° da direção do espelho, o brilho é $0.5 \cdot 0.8 \cdot 0.5^{10} = 0.0004$, e a superfície tem $0.7$.

### Uma luz para o triângulo, ou para cada pixel

O sombreamento plano calcula a luz uma vez, com a normal do plano do triângulo, e uma esfera parece uma pedra lapidada. A segunda ideia de Phong foi interpolar as normais dos cantos e calcular a luz em cada pixel. Os
triângulos continuam lá, e o contorno os mostra, mas a luz não.

### Somar luz precisa de números lineares

Os níveis de um arquivo de imagem não são quantidades de luz. O sRGB dá mais dos seus 256 níveis às cores escuras, em que o olho vê passos menores, e o seu nível 128 tem 22% da luz do nível 255. Luz só pode ser somada como
quantidade, então uma cor fica linear quando é lida, e volta ao sRGB no último passo. A média de uma amostra branca e uma preta é metade da luz, que é o nível 188. Quem tira a média dos níveis chega a 128, e a bordas
escuras demais.

### No código

`light_surface` e `surface_light` estão em [lighting.c](../software-rasteriser/src/lighting.c), `linear_from_srgb` e `srgb_level` em [image.c](../software-rasteriser/src/image.c).

## Erros comuns

- **Dividir antes de recortar.** As coisas atrás da câmera aparecem de cabeça para baixo. Teste com um chão que passa por baixo da câmera.
- **Multiplicar na ordem errada.** Com vetores coluna, `T * R * S` estica primeiro. Quando um objeto gira em torno do ponto errado, a translação veio cedo demais.
- **Passar as normais pela matriz de modelo.** Parece certo até algo ser esticado por fatores diferentes.
- **Interpolar a textura com as coordenadas da tela.** A textura entorta na diagonal de cada retângulo, e nada quando a câmera se move.
- **Comparar arestas com uma tolerância.** Uma tolerância pequena pinta as arestas comuns duas vezes, e a contrária deixa buracos. Números inteiros e um dono para cada aresta não precisam de nenhuma.
- **Não devolver o comprimento 1 à normal interpolada.** O meio de dois vetores unitários é mais curto do que 1, e os brilhos enfraquecem no meio dos triângulos.
- **Somar valores sRGB.** Duas luzes que se sobrepõem ficam claras demais de uma vez, e as bordas ganham uma linha escura.

## Teste-se

1. Onde cai o ponto $(0, 0, 2)$, atrás da câmera do primeiro exemplo, quando é dividido pelo seu $w$? O que diz que está errado?
2. Um pixel tem o meio exatamente na diagonal de um quadrado cortado do canto de cima à esquerda ao de baixo à direita. Qual dos dois triângulos o pinta?
3. Calcule $\lambda$ e $\mu$ do primeiro exemplo no pixel da coluna 5 e da linha 6, e compare a profundidade com as de A, B e C.
4. Rode o programa com `--show overdraw`, com e sem `--keep-back-faces`. Por que as dunas mudam e o chão não?
5. Em `bus-stop.scene`, mude o plano próximo de 0.1 para 8. O que some, e quantos triângulos o programa diz que foram recortados?

## Referências

- SHIRLEY, P.; MARSCHNER, S. Fundamentals of computer graphics. 3. ed. Wellesley, MA: A K Peters, 2009. As transformações de visão, o pipeline e o sombreamento, com os mesmos passos daqui.
- GORTLER, S. J. Foundations of 3D computer graphics. Cambridge, MA: MIT Press, 2012. Por que $1 / w$ é o número a interpolar, e os referenciais de uma cena.
- HUGHES, J. F. et al. Computer graphics: principles and practice. 3. ed. Addison-Wesley, 2014. Um rasterizador e um lançador de raios construídos lado a lado.
- PHONG, B. T. Illumination for computer generated pictures. Communications of the ACM, v. 18, n. 6, p. 311-317, 1975. O brilho e as normais interpoladas.
- SUTHERLAND, I. E.; HODGMAN, G. W. Reentrant polygon clipping. Communications of the ACM, v. 17, n. 1, p. 32-42, 1974. Um plano depois do outro.
- PINEDA, J. A parallel algorithm for polygon rasterization. In: SIGGRAPH '88, p. 17-20, 1988. As funções de aresta e os seus incrementos.
- MICROSOFT. Rasterization rules. A regra das arestas de cima e da esquerda do Direct3D, com desenhos.
- W3C. CSS Color Module Level 4. As fórmulas do sRGB.

Os detalhes dos registros estão nas [referências de computação gráfica](../../docs/references/computer-graphics.md).
