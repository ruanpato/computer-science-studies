[English](README.md) · **Português**

# Traçador de raios

Um programa em C que desenha uma cena seguindo raios de luz de trás para a frente, do olho por cada pixel, com sombras, espelhos e vidro. Ele lê as cenas do
[rasterizador em software](../software-rasteriser/README.pt-BR.md) e usa os vetores, a luz e os arquivos de imagem dele, então a mesma cena pode ser desenhada das duas maneiras e as imagens, comparadas pixel por pixel.

| | |
|---|---|
| Área | [Computação gráfica](../README.pt-BR.md) |
| Linguagem e ferramentas | C11 com a biblioteca padrão e threads POSIX, Make; Python 3 para um teste |
| Roda em | `c-cpp` |

## O que pede

O trabalho desenha com raios o que o rasterizador desenha com triângulos, e o que ele não consegue desenhar:

- um raio da câmera por cada pixel, e onde ele encontra esferas e planos;
- iluminação de Phong, com um raio até cada luz que diz se o ponto está na sombra;
- reflexos por recursão, com um limite;
- bordas suaves, com muitos raios em um pixel;
- os vetores e o gravador de PPM do rasterizador, sem cópia;
- a mesma cena nos dois programas, com os resultados e os tempos lado a lado.

## Conteúdo

| Arquivo | O que tem |
|---|---|
| [src/ray.h](src/ray.h) | um raio, e onde ele encontra uma esfera, um plano, um triângulo e uma caixa |
| [src/tree.h](src/tree.h) | as formas de uma cena em uma árvore de caixas, e a busca do que um raio encontra primeiro |
| [src/tracer.h](src/tracer.h) | a câmera, as sombras, os espelhos, o vidro e as threads |
| [src/compare.h](src/compare.h) | a que distância duas imagens estão uma da outra |
| [src/main.c](src/main.c) | as opções e o programa |
| [scenes/](scenes/) | as cenas de exemplo |
| [render.sh](render.sh), [demo.sh](demo.sh) | desenham todas as cenas; tocam a demonstração |

Tudo o que está em [software-rasteriser/src](../software-rasteriser/src/), sem o `main.c` de lá, também é compilado neste programa: a matemática, o leitor de cenas e de arquivos OBJ, a iluminação de Phong, a imagem e as opções
comuns. O próprio rasterizador está ali para o `--compare`.

### As cenas

| Cena | O que tem |
|---|---|
| [mirage.scene](scenes/mirage.scene) | a parada de ônibus do rasterizador com um lago na frente, que é um espelho. Não há lago nesse deserto |
| [glass.scene](scenes/glass.scene) | uma bola de vidro que vira o tabuleiro de cabeça para baixo, uma de aço, uma placa vermelha com sombra vermelha, e três bolas que não fazem nada |
| [two-mirrors.scene](scenes/two-mirrors.scene) | o boneco de neve experimenta um chapéu entre dois espelhos, e vê uma fila |
| [one-ray.scene](scenes/one-ray.scene) | a bola do [texto sobre traçado de raios](../notes/ray-tracing.pt-BR.md), em que um raio é seguido à mão |

O programa também desenha as [cenas do rasterizador](../software-rasteriser/scenes/), com sombras. O formato é o mesmo, descrito no começo de [scene.h](../software-rasteriser/src/scene.h). Duas palavras de um material são para
raios, e o rasterizador desenha a cor do material no lugar delas: `mirror 0.8` devolve 80% da luz que chega, e `glass 1.5` é transparente com esse índice de refração.

## Como ele desenha

```mermaid
flowchart TD
    A[um raio pelo pixel] --> B{o que ele<br>encontra primeiro?}
    B -->|nada| C[o fundo]
    B -->|uma superfície| D[um raio até cada luz:<br>há algo no caminho?]
    D --> E[iluminação de Phong<br>com as luzes que chegam]
    E -->|espelho| F[um raio na direção<br>do espelho]
    E -->|vidro| G[um raio refletido e<br>um que atravessa]
    F --> B
    G --> B
```

Os comandos rodam da raiz do repositório, e as imagens vão para `build/pictures/` na pasta do trabalho, que o Git ignora. Com um nome de saída que termina com `.bmp`, o arquivo é um que o Windows abre.

### 1. O que o raio encontra

Uma **esfera** e um **plano** são exatos. O raio vai para o referencial do objeto pela inversa da matriz dele, onde toda esfera é uma esfera em torno da origem e todo plano é $y = 0$, e a distância $t$ é a mesma lá. Caixas,
cilindros e arquivos OBJ são **triângulos**, e o raio os encontra pelas funções de aresta do rasterizador, vistas ao longo do raio. Dois triângulos com uma aresta comum não deixam fresta.

Uma árvore de caixas mantém pequeno o número de perguntas: entre os 26.768 triângulos da parada de ônibus, um raio pergunta em média a 2,9 triângulos e a 23,5 caixas. A imagem de `--show work` é mais clara onde um pixel perguntou
mais.

```sh
./run computer-graphics/ray-tracer run scenes/mirage.scene --show work -o build/pictures/1-work.ppm
```

### 2. Sombras

De cada ponto sai um raio até cada luz. Ele acaba na lâmpada, então o que está atrás da lâmpada não conta. O que é opaco esconde a luz, e o vidro dá a ela a sua cor.

```sh
./run computer-graphics/ray-tracer run ../software-rasteriser/scenes/marbles.scene -o build/pictures/2-shadows.ppm
./run computer-graphics/ray-tracer run ../software-rasteriser/scenes/marbles.scene --no-shadows -o build/pictures/2-no-shadows.ppm
./run computer-graphics/ray-tracer run ../software-rasteriser/scenes/marbles.scene --no-offset -o build/pictures/2-spots.ppm
```

**O primeiro passo de um raio.** O ponto em que um raio começa foi arredondado, e pode estar um pouco atrás da própria superfície, que então esconde a luz de si mesma. Por isso cada novo raio começa $10^{-9} (1 + |\mathbf{p}|)$ para
fora da superfície, ao longo da normal. O terceiro comando pula esse passo: as bolas ganham manchas, e o tabuleiro, riscos escuros.

### 3. Espelhos e vidro

Um espelho mistura a própria cor com o que vê o raio na direção do espelho, e esse raio pode encontrar outro espelho. No vidro o raio vira dois: a lei de Snell dá a direção do que atravessa, e as equações de Fresnel dizem quanto da
luz tem cada um. Depois de `--bounces` encontros, 6 quando nada é dito, um espelho ou vidro mostra a própria cor, como se fosse pintado.

```sh
./run computer-graphics/ray-tracer run scenes/two-mirrors.scene --bounces 1 -o build/pictures/3-one-bounce.ppm
./run computer-graphics/ray-tracer run scenes/two-mirrors.scene --bounces 16 -o build/pictures/3-many-bounces.ppm
./run computer-graphics/ray-tracer run scenes/glass.scene -o build/pictures/3-glass.ppm
```

### 4. Bordas suaves

`--samples 3` segue 3 por 3 raios em cada pixel, nos lugares em que o rasterizador tem as suas amostras, e mistura a luz deles.

```sh
./run computer-graphics/ray-tracer run scenes/glass.scene --samples 3 -o build/pictures/4-smooth.ppm
```

### 5. Threads

As threads pegam as linhas da imagem uma a uma, e cada pixel é escrito por uma delas. A imagem tem os mesmos bytes com qualquer número de threads, e as contagens que o programa mostra também são as mesmas.

## A mesma cena nos dois programas

As cenas do rasterizador são desenhadas como são, com as esferas e os planos como formas exatas e o resto como triângulos. `--compare` desenha a cena com o rasterizador, e depois com raios, em quatro passos que acrescentam uma coisa
cada um. Ele conta os pixels com uma cor a mais de 1 nível de 255 da cor do rasterizador.

```sh
./run computer-graphics/ray-tracer run ../software-rasteriser/scenes/bus-stop.scene --compare --timing 21 --threads 1
./run computer-graphics/ray-tracer run scenes/glass.scene --compare --timing 21 --threads 1
```

| 640 por 400 pixels, 1 amostra | `bus-stop` difere em | 1 thread | 16 threads | `glass` difere em | 1 thread | 16 threads |
|---|---|---|---|---|---|---|
| o rasterizador | | 22 ms | | | 17 ms | |
| raios, os mesmos triângulos | 9 pixels | 64 ms | 19 ms | 2 pixels | 38 ms | 7 ms |
| e esferas e planos exatos | 2.129 (0,83%) | 63 ms | 8 ms | 3.600 (1,41%) | 45 ms | 5 ms |
| e sombras | 11.866 (4,64%) | 88 ms | 12 ms | 14.997 (5,86%) | 66 ms | 7 ms |
| e espelhos e vidro | 11.866 (4,64%) | 88 ms | 11 ms | 63.226 (24,70%) | 244 ms | 26 ms |

**Por que as imagens diferem.**

- **Os mesmos triângulos: alguns pixels.** Os dois programas olham para o meio de um pixel, e os dois têm a resposta certa para os seus triângulos. Os triângulos não são bem os mesmos: o rasterizador arredonda os cantos para 1/256 de
  pixel, e um raio não. Os pixels que diferem têm o meio no contorno de algo, ou na linha em que duas coisas se encontram.
- **Formas exatas: contornos e brilhos.** O rasterizador desenha uma esfera com pedaços planos, e o contorno dela tem cantos. A pedra da parada de ônibus tem poucas faces e vira um ovo liso. Por dentro, as normais dos cantos são
  misturadas em linha reta, o que dá quase a normal da esfera, mas não exatamente ela.
- **Sombras.** No rasterizador, a luz de um ponto não sabe nada dos outros objetos. Essa é a maior diferença que se vê na parada de ônibus.
- **Espelhos e vidro.** O rasterizador desenha a cor do material. Lá, a bola de aço é tinta cinza.

**Por que os tempos diferem.** O rasterizador visita cada triângulo uma vez, e dali acha os pixels; com raios, cada pixel procura na árvore. Para um só olhar a uma cena desse tamanho, o rasterizador é mais rápido. O traçador de raios
paga de novo por cada luz, cada reflexo e cada amostra. Com as formas exatas e 16 threads ele tem menos a construir e mais mãos, e leva cerca de metade do tempo do rasterizador, que tem uma thread, já com as sombras.

Os tempos são as medianas de 21 execuções, com a árvore construída em cada uma e nenhum arquivo gravado, no contêiner do Docker Desktop no Windows, em um Intel Core i7-13620H com 16 processadores lógicos que também estava ocupado com
um pouco de outro trabalho.

## Como rodar

### Em um contêiner

Da raiz do repositório (o [guia de execução](../../docs/running.pt-BR.md) cobre a primeira configuração):

```sh
./run computer-graphics/ray-tracer test     # compila e roda os testes
./run computer-graphics/ray-tracer run      # desenha todas as cenas dos dois trabalhos em build/pictures/
./run computer-graphics/ray-tracer run scenes/mirage.scene --preview    # desenha uma, no terminal também
./run computer-graphics/ray-tracer run --help
./run computer-graphics/ray-tracer demo     # toca uma sessão roteirizada, com as imagens em texto
./run computer-graphics/ray-tracer shell    # abre um shell na mesma imagem
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. O GIMP e o ImageMagick abrem arquivos PPM.

### Nativamente

Nesta pasta, `make` compila `build/tracer` e `sh render.sh` desenha as cenas. `make test` precisa do Python 3 e de um compilador com AddressSanitizer, e usa o Valgrind e o clang-format quando existem.

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | `gcc`, `make`, `python3` | `make && build/tracer scenes/mirage.scene` |
| macOS | as ferramentas de linha de comando (`xcode-select --install`), Python 3 | `make && build/tracer scenes/mirage.scene` |
| Windows | MSYS2 com `mingw-w64-ucrt-x86_64-gcc` e `make`, no shell UCRT64 | `make && build/tracer scenes/mirage.scene` |

O programa foi conferido com o GCC 14 no Debian, no contêiner, e não em uma instalação nativa de nenhum dos três sistemas.

**Os mesmos bytes em outros lugares.** Os testes comparam o SHA-256 de 10 imagens. Como no rasterizador, o programa só usa operações que o IEEE 754 define até o último bit, e o README de lá diz
[o que pode mudá-los](../software-rasteriser/README.pt-BR.md#nativamente): uma instrução que junta uma multiplicação e uma soma, que o Makefile proíbe, `-ffast-math`, e a unidade x87 dos processadores de 32 bits. No contêiner os bytes
são os mesmos com `-O0`, `-O1`, `-O2` e `-O3 -march=native`, com os sanitizers, e com qualquer número de threads.

### Exemplo

```text
$ build/tracer scenes/mirage.scene --samples 3 --preview 80 --no-color
build/pictures/mirage.ppm: 640 x 400 pixels, 9 samples in each
          28 exact spheres and planes, and 2924 triangles
        2295 boxes around them, in a tree 16 levels deep
     2304000 rays from the camera, 1724605 to the lights, 598460 reflected, 0 refracted
        25.7 boxes and 9.6 shapes asked for each ray
********************************************************************************
********************************************************************************
********************************************************************************
********************************************************************************
********************************************************************************
************************************************************************########
*******************************************************************#############
*******************######*+++=============---------=###*************************
********************######*++#**=****************-**++**************************
*##########+++++++*******=--+***=:::::-=++-------.--***#*+++++++++++++++++++++++
**####################+-*-=:+:**=:::::::==:::::::.:=#####******************+++++
##################**++=:-.::=:*#+----:=%@@+::::::.==++##########################
#################=------::::=***=** =++*##*===::-:-===##########################
#################*:.... .:::=++++++=+#@@@@@%++:  ...-=##########################
######################***===+#####**+=+*******+ ....==##########################
##################****##############***+++**#*+.    **##########################
***********************++:--=****+++*#########**+==+############################
***********************-=-----=*==++=+##%%*==++++**#############################
***********************=+=-----.....::=**#+++++.::::=+**########################
*************************+=-:..........+#*......:::-##**********################
###****************************++==--::--=:........-+*****************##########
########*********************************++=--:....-++**********************####
##############************************************+**#**************************
#####################***********************************************************
##############################**************************************************
```

## Conceitos

- **Um raio é uma pergunta sobre um número.** Os pontos de um raio são $`\mathbf{o} + t\,\mathbf{d}`$. A forma dá uma equação em $t$, e a menor resposta positiva é o que se vê.
- **Dígitos.** Para uma esfera pequena e distante, a fórmula da escola subtrai dois números grandes e quase iguais. O programa usa o ponto do raio mais próximo do centro, e uma bola de gude a 100 quilômetros é redonda.
- **Triângulos estanques.** Todo triângulo põe um canto comum no mesmo lugar, então os sinais dos dois lados de uma aresta são opostos até o último bit.
- **Uma árvore de caixas.** Um raio que erra uma caixa acabou com tudo o que há nela. As superfícies das caixas dizem onde dividir. Uma busca custa cerca de $O(\log n)$, e construir a árvore, $O(n \log n)$.
- **A árvore de raios.** Sombras, espelhos e vidro são a mesma função com outro raio. Com vidro nos dois caminhos, $b$ encontros podem custar $2^b$ raios.
- **Trabalho fácil de repartir.** Nenhum raio precisa de outro. As threads só compartilham o número da próxima linha.

A explicação completa, com um raio seguido à mão do olho até a sombra da bola, está em [Traçado de raios](../notes/ray-tracing.pt-BR.md).

## Testes

```sh
./run computer-graphics/ray-tracer test
```

- **Testes de unidade** ([tests/](tests/)), com AddressSanitizer e UBSan. Onde um raio encontra uma esfera, um plano, um triângulo e uma caixa é comparado com casos calculados à mão, e também as bordas das sombras, a luz de dois espelhos frente a frente, as leis de
  Snell e de Fresnel e uma placa de vidro que desloca um raio para o lado.
- **Nenhuma fresta.** 200.000 raios até a aresta entre dois triângulos encontram um deles, e de dentro de cada uma de 4 malhas fechadas 30.000 raios, muitos deles até os cantos, encontram todos uma parede.
- **A árvore** encontra o mesmo que perguntar a todas as formas, para 20.000 raios e para 30.000 que passam ao longo do lado de uma caixa.
- **Nenhuma mancha.** Os pontos de um chão e de duas esferas que estão no sol têm toda a luz dele. O mesmo teste sem o pequeno primeiro passo tem de falhar em mais de um décimo deles. Perto do ponto em que uma bola toca o chão, está
  escuro.
- **O rasterizador.** Com os mesmos triângulos e sem sombras, todos os pixels menos 1 em 1.000 são os do rasterizador.
- **Threads.** 1, 2, 3, 8 e 32 threads desenham a mesma imagem até o último bit, e o Helgrind procura condições de corrida.
- **Imagens.** 10 imagens de 320 por 200 pixels são comparadas com as somas de verificação de [tests/expected/pictures.txt](tests/expected/pictures.txt) pelo [teste do rasterizador](../software-rasteriser/tests/pictures_test.py), com o
  programa como é compilado para uso e com o dos sanitizers.
- A **linha de comando**, o **Valgrind**, o formato do código e a **demonstração**.

Depois de uma mudança que deva mudar as imagens, olhe para elas e rode
`python3 ../software-rasteriser/tests/pictures_test.py build/tracer --record` no shell do trabalho.

## Limitações

- Cada luz é um ponto, então as sombras têm bordas duras.
- O vidro não junta luz: não há mancha clara embaixo da bola, e um raio até uma luz atravessa o vidro em linha reta. Uma luz que brilha por meio de um espelho também não existe.
- O vidro é tratado como se estivesse no ar. Uma bolha dentro do vidro, ou duas coisas de vidro com uma parede comum, ficam com o ângulo errado entre elas. O que é de vidro precisa de um lado de dentro, então um plano de vidro não é uma
  boa placa; use uma caixa fina.
- A parte de `mirror` é a mesma em todos os ângulos, e um material com `glass` não a usa.
- Uma esfera com textura é desenhada com os seus triângulos, porque a forma exata não tem coordenadas de textura.
- Em uma malha suave com poucos triângulos, a borda da sombra tem degraus, porque os triângulos são planos para a sombra e redondos para a luz.
- A cor do vidro é aplicada em cada superfície, e não pelo comprimento do caminho dentro dele, então um pedaço grosso é tão escuro quanto um fino.
- A árvore é construída por uma thread, e de novo para cada imagem.

## Além do enunciado

- **Malhas de triângulos**, com uma árvore de caixas: a parada de ônibus, o ônibus de um arquivo OBJ, cilindros e caixas, e qualquer arquivo OBJ com `./run computer-graphics/ray-tracer run FILE.obj`.
- **Refração**, com reflexão total e sombras coloridas.
- **Threads**, com o ganho abaixo.
- **`--compare`**, que diz o que cada parte da imagem muda, e quanto tempo leva.
- **`--show work`** e **`--no-offset`**, que mostram a árvore em ação e o que dá errado sem o primeiro passo.
- **As opções do rasterizador**: uma volta completa com `--frames`, a prévia no terminal, arquivos BMP.

| Threads, 9 amostras em cada pixel | `glass` | Ganho | `mirage` | Ganho |
|---|---|---|---|---|
| 1 | 2.122 ms | 1,0 | 1.231 ms | 1,0 |
| 2 | 1.054 ms | 2,0 | 627 ms | 2,0 |
| 4 | 538 ms | 3,9 | 349 ms | 3,5 |
| 8 | 329 ms | 6,5 | 269 ms | 4,6 |
| 16 | 261 ms | 8,1 | 208 ms | 5,9 |

São as medianas de 15 execuções de `--samples 3 --timing 15 --threads N`, só da etapa que segue os raios, na mesma máquina. O processador tem 6 núcleos rápidos com duas threads cada um e 4 lentos, então depois de 6 threads cada nova
acrescenta menos.

## Referências

- WHITTED, T. An improved illumination model for shaded display. Communications of the ACM, 1980.
- WOOP, S.; BENTHIN, C.; WALD, I. Watertight ray/triangle intersection. Journal of Computer Graphics Techniques, 2013; GOLDSMITH, J.; SALMON, J. Automatic creation of object hierarchies for ray tracing. IEEE Computer Graphics
  and Applications, 1987; WALD, I. On fast construction of SAH-based bounding volume hierarchies. IEEE Symposium on Interactive Ray Tracing, 2007.
- SHIRLEY, P.; MARSCHNER, S. Fundamentals of computer graphics. 3. ed. A K Peters, 2009; HUGHES, J. F. et al. Computer graphics: principles and practice. 3. ed. Addison-Wesley, 2014.

Os detalhes estão nas [referências de computação gráfica](../../docs/references/computer-graphics.md).
