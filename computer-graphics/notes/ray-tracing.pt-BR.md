[English](ray-tracing.md) · **Português**

# Traçado de raios

Um rasterizador pergunta, para cada triângulo, quais pixels ele cobre. Um traçador de raios pergunta, para cada pixel, o que se vê ali. Ele segue a luz de trás para a frente: do olho, pelo pixel, até a
primeira superfície, e dessa superfície até as lâmpadas, até o que ela reflete e até o que está atrás dela. Sombras, espelhos e vidro deixam de ser casos especiais. São a mesma pergunta com outro raio.

**Antes de ler:** vetores e o produto escalar, e a luz de um ponto em [O pipeline gráfico](graphics-pipeline.pt-BR.md#a-luz-de-um-ponto), que aqui é a mesma.
**Neste repositório:** [ray-tracer](../ray-tracer/README.pt-BR.md) faz em C cada passo abaixo, e desenha as cenas do [rasterizador em software](../software-rasteriser/README.pt-BR.md).

## Um raio, e onde ele encontra uma esfera

Um raio é um ponto de partida $\mathbf{o}$ e uma direção $\mathbf{d}$. Os seus pontos são $`\mathbf{o} + t\,\mathbf{d}`$ com $t > 0$, então "onde ele encontra a forma" é uma pergunta sobre um único número. A primeira coisa que o
raio encontra é a de menor $t$ positivo.

### Como funciona

**A câmera.** A imagem é uma janela a um passo do olho. Com os vetores unitários $\mathbf{a}$ para a frente, $\mathbf{r}$ para a direita e $\mathbf{u}$ para cima, um ângulo vertical $\theta$ e uma proporção $w / h$, o raio pelo
lugar $(x, y)$ da imagem, ambos de 0 a 1 e com $y$ para baixo, tem a direção

```math
\mathbf{d} = \mathbf{a} + (2x - 1) \tan\tfrac{\theta}{2}\, \tfrac{w}{h}\, \mathbf{r} + (1 - 2y) \tan\tfrac{\theta}{2}\, \mathbf{u}
```

Ela não é normalizada. Assim, $t$ é a distância até o plano do olho, que é a profundidade guardada no z-buffer de um rasterizador.

**Uma esfera** de raio $R$ em torno da origem é $\mathbf{p} \cdot \mathbf{p} = R^2$. Pondo ali o ponto do raio, sai uma equação do segundo grau em $t$:

```math
(\mathbf{d} \cdot \mathbf{d})\, t^2 + 2 (\mathbf{o} \cdot \mathbf{d})\, t + (\mathbf{o} \cdot \mathbf{o} - R^2) = 0
```

Sem solução: o raio passa ao lado. Com duas: ele entra no menor $t$ e sai no maior. Quando só o maior é positivo, o raio começa dentro. A normal em um ponto da esfera é o caminho do centro até esse ponto.

**Um plano** $y = 0$ é ainda mais curto: $t = -o_y / d_y$.

**O que foi movido, girado ou esticado** é encontrado no seu próprio referencial. A inversa da sua matriz leva $\mathbf{o}$ e $\mathbf{d}$ para lá, e $t$ é o mesmo dos dois lados, porque a matriz é linear e $\mathbf{d}$ não é
normalizada no meio do caminho. Assim, o programa conhece uma única esfera e um único plano.

### Exemplo resolvido

Esta é a cena [one-ray.scene](../ray-tracer/scenes/one-ray.scene). Uma bola de raio 1 está no chão $y = 0$, com o centro em $(0, 1, 0)$. O olho está em $(0, 0.4, 4.8)$ e olha na direção $(0, 0, -1)$, então essa é a direção do
raio no meio da imagem.

1. Visto do centro da bola, o raio começa em $\mathbf{o} = (0, -0.6, 4.8)$. Então $\mathbf{o} \cdot \mathbf{d} = -4.8$ e $\mathbf{o} \cdot \mathbf{o} - 1 = 0.36 + 23.04 - 1 = 22.4$.
2. $`t^2 - 9.6\, t + 22.4 = 0`$ dá $t = 4.8 \pm \sqrt{23.04 - 22.4} = 4.8 \pm 0.8$, então o raio entra em $t = 4$ e sairia em $t = 5.6$.
3. O ponto é $P = (0, 0.4, 0.8)$, e a normal ali é $P$ menos o centro: $\mathbf{n} = (0, -0.6, 0.8)$, que já tem comprimento 1.

### Os dígitos que se perdem

A fórmula da escola é $t = (b \pm \sqrt{b^2 - c})$, com $b = -\mathbf{o} \cdot \mathbf{d}$ e $c = \mathbf{o} \cdot \mathbf{o} - R^2$. Para uma bola de gude de 1 centímetro a 100 quilômetros, $b^2$ e
$\mathbf{o} \cdot \mathbf{o}$ são ambos $10^{10}$, e a diferença entre eles é $10^{-4}$. Um `double` tem cerca de 16 dígitos, então sobram dois, e a bola ganha degraus. O ponto da reta mais próximo do centro,
$`\mathbf{m} = \mathbf{o} + b\,\mathbf{d}`$ para uma direção de comprimento 1, já é pequeno, e $R^2 - \mathbf{m} \cdot \mathbf{m}$ é o mesmo número com quase todos os seus dígitos.

### No código

`camera_ray` em [tracer.c](../ray-tracer/src/tracer.c); `hit_sphere` e `hit_plane` em [ray.c](../ray-tracer/src/ray.c); a passagem para o referencial do objeto em `hit_piece`, em [tree.c](../ray-tracer/src/tree.c).

## Um raio e um triângulo

Olhe ao longo do raio. O triângulo fica plano, o raio é um ponto, e a pergunta é a do rasterizador: o ponto está dentro? As mesmas funções de aresta respondem.

### Como funciona

Para cada canto, tome o caminho $\mathbf{a}$ do começo do raio até ele, e o produto vetorial $\mathbf{a} \times \mathbf{d}$. Mover o canto ao longo do raio não muda esse produto, então ele diz onde o canto está para quem olha ao
longo do raio. Dois dos seus três números bastam: os que ficam de través em relação ao eixo em que $\mathbf{d}$ é mais longa. O próprio raio está em $(0, 0)$. Com os cantos em $A$, $B$ e $C$ nesse desenho,

```math
E_{BC} = B_x C_y - B_y C_x, \qquad E_{CA} = C_x A_y - C_y A_x, \qquad E_{AB} = A_x B_y - A_y B_x
```

Quando os três têm o mesmo sinal, ou são 0, o raio atravessa o triângulo. Divididos pela soma, eles são as coordenadas baricêntricas, que dão o ponto, a normal e o lugar na textura.

### Exemplo resolvido

Os cantos são $(0, 0, 0)$, $(4, 0, 0)$ e $(0, 4, 0)$, e o raio começa em $(1, 1, 3)$ e vai na direção $(0, 0, -1)$. Dali, os cantos estão em $(-1, -1, -3)$, $(3, -1, -3)$ e $(-1, 3, -3)$. Para essa direção, os dois primeiros
números do produto vetorial são $(-y, x)$:

| | $A$ | $B$ | $C$ |
|---|---|---|---|
| No desenho | $(1, -1)$ | $(1, 3)$ | $(-3, -1)$ |

$E_{BC} = 1 \cdot (-1) - 3 \cdot (-3) = 8$, $E_{CA} = (-3)(-1) - (-1) \cdot 1 = 4$ e $E_{AB} = 1 \cdot 3 - (-1) \cdot 1 = 4$. A soma é 16, então o ponto tem $1/2$ do primeiro canto e $1/4$ de cada um dos outros dois:
$(1, 1, 0)$, em $t = 3$.

### Nenhuma fresta entre dois triângulos

Um raio que passa exatamente entre dois triângulos tem de encontrar um deles, ou uma caixa fechada tem furos. Cada canto ganha um só lugar no desenho, seja qual for o triângulo que pergunta. Para a aresta comum, os dois
triângulos calculam os mesmos dois produtos e os subtraem na ordem contrária, então os resultados são números opostos, até o último bit. O arredondamento nunca torna um produto menor maior do que o outro, então um sinal que não é
0 está certo. Se um triângulo diz "fora desta aresta", o outro diz "dentro". Essa é a ideia de Woop, Benthin e Wald, que chamam o teste de estanque (*watertight*).

### No código

`hit_triangle` em [ray.c](../ray-tracer/src/ray.c). O programa aceita os dois lados de um triângulo, porque um raio pode estar dentro de uma caixa de vidro.

## Sombras

Uma lâmpada ilumina um ponto quando não há nada entre os dois. Então, do ponto $P$, mande um raio até a lâmpada e procure qualquer coisa opaca no caminho. Para uma lâmpada, a busca acaba na distância dela, e uma parede atrás da
lâmpada não conta. Para o sol, ela não tem fim. Qualquer encontro serve, não só o primeiro, e a busca para ali.

### Exemplo resolvido

De volta à bola. Metade do que ela mostra é reflexo, então o raio continua. Com $\mathbf{v} = (0, 0, 1)$ de $P$ de volta ao olho, a direção do espelho é

```math
\mathbf{r} = 2 (\mathbf{n} \cdot \mathbf{v})\, \mathbf{n} - \mathbf{v} = 2 \cdot 0.8 \cdot (0, -0.6, 0.8) - (0, 0, 1) = (0, -0.96, 0.28)
```

Ela desce. O chão está em $t = 0.4 / 0.96 = 0.4167$, e o ponto ali é $Q = (0, 0, 0.8 + 0.4167 \cdot 0.28) = (0, 0, 0.9167)$.

O sol está na direção $\mathbf{l} = (0, 0.8, -0.6)$. $Q$ recebe a luz dele? Visto do centro da bola, $Q$ está em $(0, -1, 0.9167)$. Agora $\mathbf{o} \cdot \mathbf{l} = -0.8 - 0.55 = -1.35$ e
$\mathbf{o} \cdot \mathbf{o} - 1 = 0.8403$, então $t = 1.35 \pm \sqrt{1.8225 - 0.8403} = 1.35 \pm 0.991$. Os dois são positivos: a bola está no caminho, e $Q$ só tem a luz ambiente, $0.2$.

A bola é preta, e a luz própria dela é 0. O pixel recebe metade da luz de $Q$, que é $0.1$, o nível 89 do sRGB. Sem o raio de sombra, $Q$ teria $0.2 + 0.8 \cdot 0.8 = 0.84$ e o pixel, $0.42$, que é o nível 173.

```mermaid
flowchart LR
    E[olho] -->|raio da câmera<br>t = 4| P[bola em P<br>0.5 do que ela reflete]
    P -->|raio refletido<br>t = 0.4167| Q[chão em Q<br>luz ambiente 0.2]
    Q -->|raio de sombra<br>bloqueado em t = 0.36| S[sol]
```

### A superfície que faz sombra em si mesma

O ponto $P$ foi arredondado. No papel ele está na bola, e no computador pode estar $10^{-16}$ para dentro dela. Um raio que começa ali encontra a bola na hora, em um $t$ positivo minúsculo. Na imagem, muitos pontos de uma
superfície iluminada ganham sombra da própria superfície, e ela parece ter manchas. O nome em inglês é *shadow acne*.

O remédio é começar um pouco para fora, ao longo da normal da superfície. Um passo pequeno demais não ajuda, e um grande demais faz sombras que não tocam os seus objetos. O erro de arredondamento cresce com o tamanho das
coordenadas, então o passo tem de crescer com elas. Aqui ele é $10^{-9} (1 + |P|)$: um milionésimo de milímetro perto da origem, que ainda é muito mais do que o erro, e muito menos do que um pixel vê.

Um raio refletido que começa dentro da bola encontra a bola de novo, que é o mesmo erro com outra cara. Use `--no-offset` com a cena do exemplo, e o pixel do meio passa ao nível 44.

### No código

`light_that_arrives` e `outside_of` em [tracer.c](../ray-tracer/src/tracer.c).

## Espelhos, e quando parar

Um espelho que devolve a parte $k$ da luz tem a cor

```math
L = (1 - k)\, L_\text{própria} + k\, L(\mathbf{r})
```

em que $L(\mathbf{r})$ é o que o programa devolve para o raio na direção do espelho. É a mesma função, que chama a si mesma. Foi isso que o artigo de Whitted, de 1980, somou ao lançamento de raios que já se conhecia: a árvore de
raios.

Dois espelhos frente a frente não acabam nunca. Cada reflexo multiplica a luz por $k$, então depois de $n$ deles falta no máximo $k^n$ do pixel: com $k = 0.9$ e 16 reflexos ainda são 19%, o que se vê, e por isso importa o que um
espelho mostra no limite. Aqui ele mostra a própria cor, como se fosse pintado. Preto seria mais simples, e um corredor de espelhos ficaria escuro no fim.

### Exemplo resolvido

No chão há um meio espelho de cor 1 e, acima dele, um meio espelho preto, sob uma luz ambiente de 1. Um raio vai e volta entre eles. Com o limite em 0, 1, 2 e 3 reflexos ele recebe

```math
1, \qquad \tfrac12 + \tfrac12 \cdot 0 = \tfrac12, \qquad \tfrac12 + \tfrac14 \cdot 1 = \tfrac34, \qquad \tfrac12 + \tfrac14 \left( \tfrac12 + \tfrac12 \cdot 0 \right) = \tfrac58
```

e segue até $1/2 + 1/8 + 1/32 + \dots = 2/3$.

## Vidro

A luz que entra no vidro fica mais lenta e muda de direção. O índice $\eta$ diz quanto mais lenta: cerca de 1 no ar, e 1.5 no vidro comum.

### Como funciona

**A direção** vem da lei de Snell, com os ângulos com a normal dos dois lados:

```math
\eta_1 \sin \theta_1 = \eta_2 \sin \theta_2
```

Com a razão $\eta = \eta_1 / \eta_2$, uma direção $\mathbf{d}$ de comprimento 1 e a normal $\mathbf{n}$ do lado de onde ela vem, a nova direção é

```math
\mathbf{t} = \eta\, \mathbf{d} + \left( \eta \cos\theta_1 - \cos\theta_2 \right) \mathbf{n}, \qquad \cos\theta_2 = \sqrt{1 - \eta^2 (1 - \cos^2\theta_1)}
```

Quando o número dentro da raiz é negativo, esse ângulo não existe: toda a luz é refletida. Isso só acontece na saída, além do ângulo cujo seno é $1/1.5$, que é 41.8°. É por isso que uma bola de vidro tem um anel claro.

**Quanto** é refletido depende do ângulo. Para as duas maneiras como a luz pode oscilar, as equações de Fresnel dão

```math
F = \frac12 \left[ \left( \frac{\eta \cos\theta_1 - \cos\theta_2}{\eta \cos\theta_1 + \cos\theta_2} \right)^2 + \left( \frac{\eta \cos\theta_2 - \cos\theta_1}{\eta \cos\theta_2 + \cos\theta_1} \right)^2 \right]
```

e o resto atravessa. Cada raio que encontra vidro vira dois, então a árvore de raios tem galhos, e $n$ encontros podem custar $2^n$ raios.

### Exemplo resolvido

Um raio encontra o vidro com $\cos\theta_1 = 0.8$, então $\sin\theta_1 = 0.6$. Dentro, $\sin\theta_2 = 0.6 / 1.5 = 0.4$ e $\cos\theta_2 = 0.9165$. As duas frações são $-0.3832 / 1.4498 = -0.2643$ e
$-0.1890 / 1.4110 = -0.1339$, então $F = (0.0699 + 0.0179) / 2 = 0.044$. O vidro reflete 4% da luz para quem olha de frente, não muito mais a 37°, e quase toda ela ao longo da superfície: uma janela é um espelho vista de lado.

### No código

`refract_ray`, `reflected_share` e `glass_light` em [tracer.c](../ray-tracer/src/tracer.c). No caminho, a cor do vidro multiplica a luz em cada superfície, na entrada e na saída.

## Perguntar a poucas formas

A parada de ônibus tem 26.768 triângulos e a imagem, 256.000 pixels. Perguntar a cada triângulo por cada raio são sete bilhões de perguntas, antes da primeira sombra. Quase todas as respostas são não, e uma caixa em volta de muitos
triângulos diz isso de uma vez.

### Como funciona

Ponha uma caixa em volta de todas as formas. Divida-as em dois grupos, cada um com a sua caixa, e continue até um grupo ter poucas. Para seguir um raio:

```text
primeiro encontro de um raio em um nó:
    se o raio erra a caixa, ou entra nela atrás do melhor encontro até aqui: nada
    se o nó é uma folha: pergunte às suas formas
    senão: procure no filho em cuja caixa o raio entra primeiro, depois no outro
```

A ordem importa. Um encontro no filho mais próximo encurta o limite, e muitas vezes o outro filho fica atrás dele.

**Onde dividir.** Um raio qualquer que atravessa uma caixa também atravessa uma menor dentro dela com uma probabilidade que é a razão entre as superfícies. Então, com $S$ para a superfície, e o custo de uma caixa ou de uma forma
como unidade, uma folha com $n$ formas custa $n$, e uma divisão em $n_L$ e $n_R$ custa

```math
2 + \frac{S_L}{S}\, n_L + \frac{S_R}{S}\, n_R
```

O programa experimenta as divisas entre 16 fatias em cada eixo e fica com a mais barata. Essa estimativa se chama heurística da área de superfície (*surface area heuristic*). Goldsmith e Salmon escolheram os grupos com ela em 1987,
e Wald escreveu sobre as fatias em 2007.

### Exemplo resolvido

Quatro cubos de lado 1 estão em fila, em $x = 0$, $1$, $10$ e $11$. A caixa em volta deles é de 12 por 1 por 1, com $S = 2 (12 + 1 + 12) = 50$. Como folha, ela custa 4. Dividida no vão, cada lado é de 2 por 1 por 1, com
$S = 2 (2 + 1 + 2) = 10$, e o custo é $2 + \frac{10}{50} \cdot 2 + \frac{10}{50} \cdot 2 = 2.8$. Dividida depois do primeiro cubo, os lados têm as superfícies $6$ e $2 (11 + 1 + 11) = 46$, e o custo é
$2 + \frac{6}{50} + \frac{46}{50} \cdot 3 = 4.88$: pior do que não dividir. O que se paga é a caixa grande e vazia, então a melhor divisão é no vão.

### Custo

Uma boa árvore de $n$ formas tem cerca de $\log_2 n$ níveis, e um raio desce por alguns dos seus galhos. Nada garante isso: no pior caso um raio encontra todas as caixas. Com os triângulos da parada de ônibus, a árvore tem 24 níveis,
e um raio pergunta em média a 23,5 caixas e a 2,9 triângulos dos 26.768. Um rasterizador visita cada triângulo uma vez, seja qual for o tamanho da imagem, e depois cada pixel que ele cobre. Um traçador de raios paga então pelo pixel
e pelo raio, e quase nada pelo triângulo.

### No código

`build_node`, `split` e `search` em [tree.c](../ray-tracer/src/tree.c). Com `--show work`, a imagem é a quantas caixas e formas cada pixel perguntou.

## Muitos raios em um pixel

Um raio no meio de um pixel diz o que há no seu meio. Na borda de uma bola, o pixel é bola ou é fundo, e a borda tem degraus. Com 3 por 3 raios, o pixel recebe a média de nove, em luz linear, como
[no rasterizador](graphics-pipeline.pt-BR.md#somar-luz-precisa-de-números-lineares). Uma placa de vídeo pode calcular a luz uma vez para todas as amostras de um triângulo em um pixel. Um traçador de raios segue cada raio até o fim.

Nenhum raio precisa saber de outro, então as linhas da imagem podem ser repartidas entre threads. Cada uma pega a próxima linha que ninguém tem, porque uma linha de céu custa muito menos do que uma linha de vidro. A ordem em que elas
terminam não muda a imagem: cada pixel é escrito uma vez, pela thread que tem a sua linha.

## Erros comuns

- **Começar o novo raio exatamente na superfície.** Manchas na luz, e espelhos com ruído. Olhe para um chão grande no sol.
- **Normalizar a direção no referencial do objeto.** Então $t$ está em outra unidade, e uma esfera esticada aparece na frente do que está na frente dela.
- **Procurar sombras além da lâmpada.** Um teto acima da lâmpada escurece tudo.
- **Tomar só a menor raiz.** De dentro de uma bola ela é negativa, e a bola de vidro não tem o lado de lá.
- **Não virar a normal e a razão na saída.** A bola de vidro vira uma bola de algo que não existe, e nada é refletido dentro dela.
- **Parar os espelhos em um limite que ninguém vê.** Teste com dois espelhos frente a frente, e conte os raios.
- **Uma árvore com caixas exatamente do tamanho das formas.** Um triângulo plano tem uma caixa plana, e o arredondamento pode perdê-la. Uma pequena margem não custa nada.

## Teste-se

1. O olho do exemplo sobe para $(0, 1.6, 4.8)$ e olha na mesma direção. Onde o raio encontra a bola, e o que o pixel mostra?
2. Mova o sol do exemplo para que $Q$ fique na luz. Quais direções com $x = 0$ servem? Mude a cena e olhe.
3. Em que ângulo com a normal a luz sai de uma placa plana de vidro, se entrou a 60°? O índice importa?
4. Rode `--bounces 1`, `2` e `3` em `two-mirrors.scene`. Quantos chapéus há em cada vez, e por quê?
5. Por que a busca de uma sombra para em qualquer encontro, e a de um espelho não?

## Referências

- WHITTED, T. An improved illumination model for shaded display. Communications of the ACM, v. 23, n. 6, p. 343-349, 1980. A árvore de raios: sombras, espelhos e vidro em uma função recursiva.
- SHIRLEY, P.; MARSCHNER, S. Fundamentals of computer graphics. 3. ed. Wellesley, MA: A K Peters, 2009. O capítulo sobre traçado de raios, da câmera ao espelho.
- HUGHES, J. F. et al. Computer graphics: principles and practice. 3. ed. Addison-Wesley, 2014. Um lançador de raios e um rasterizador lado a lado.
- WOOP, S.; BENTHIN, C.; WALD, I. Watertight ray/triangle intersection. Journal of Computer Graphics Techniques, v. 2, n. 1, p. 65-82, 2013. O teste sem frestas, também para números com menos dígitos.
- GOLDSMITH, J.; SALMON, J. Automatic creation of object hierarchies for ray tracing. IEEE Computer Graphics and Applications, v. 7, n. 5, p. 14-20, 1987. A superfície das caixas como custo.
- WALD, I. On fast construction of SAH-based bounding volume hierarchies. In: 2007 IEEE Symposium on Interactive Ray Tracing, p. 33-40, 2007. As fatias.

Os detalhes dos registros estão nas [referências de computação gráfica](../../docs/references/computer-graphics.md).
