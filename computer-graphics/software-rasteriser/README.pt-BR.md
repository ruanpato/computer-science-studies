[English](README.md) · **Português**

# Rasterizador em software

Um programa em C que desenha triângulos sem biblioteca gráfica. Ele leva malhas pelas etapas do pipeline gráfico, da transformação de modelo à
luz de cada pixel, e grava a imagem num arquivo. Também desenha o que cada etapa sabe, para que se possa acompanhar o pipeline do primeiro vértice
ao último pixel. A cena principal é a parada de ônibus do [threejs-scene](../threejs-scene/README.pt-BR.md).

| | |
|---|---|
| Área | [Computação gráfica](../README.pt-BR.md) |
| Linguagem e ferramentas | C11 com a biblioteca padrão, Make; Python 3 para um teste |
| Roda em | `c-cpp` |

## O que pede

O trabalho faz em software o que uma placa de vídeo e o seu driver fazem para um programa como o three.js:

- vetores e matrizes 4x4, com as transformações de modelo, de visão e de projeção perspectiva;
- triângulos transformados em pixels com coordenadas baricêntricas e um z-buffer;
- descarte das faces de trás, e recorte no plano próximo;
- iluminação de Phong (ambiente, difusa e especular), com uma luz para cada triângulo ou para cada pixel;
- malhas lidas de arquivos OBJ;
- imagens gravadas em arquivos PPM, e cenas de exemplo desenhadas por um comando.

## Conteúdo

| Arquivo | O que tem |
|---|---|
| [src/vec.h](src/vec.h), [src/numbers.h](src/numbers.h) | vetores, matrizes e transformações; o seno, as potências e a raiz quinta de que as imagens precisam |
| [src/mesh.h](src/mesh.h), [src/obj.h](src/obj.h) | malhas de triângulos, as quatro formas e o leitor de arquivos OBJ e MTL |
| [src/scene.h](src/scene.h) | a cena: câmera, luzes, materiais, texturas e malhas posicionadas, e o formato de texto de onde vêm |
| [src/lighting.h](src/lighting.h) | a iluminação de Phong |
| [src/pipeline.h](src/pipeline.h) | as etapas, uma função para cada |
| [src/image.h](src/image.h) | a imagem: luz linear, sRGB, PPM, BMP e a prévia no terminal |
| [src/cli.h](src/cli.h), [src/main.c](src/main.c) | as opções e o programa |
| [scenes/](scenes/) | as cenas de exemplo; [scenes/parts/](scenes/parts/) tem os arquivos que elas usam |
| [render.sh](render.sh), [demo.sh](demo.sh) | desenham todas as cenas; tocam a demonstração |

As bibliotecas não conhecem o programa: o [traçador de raios](../ray-tracer/README.pt-BR.md) usa o que está em `src/`, sem o `main.c`.

### As cenas

| Cena | O que tem |
|---|---|
| [bus-stop.scene](scenes/bus-stop.scene) | a parada de ônibus, a pedra, o cacto, o boneco de neve e o barril de [objects.js](../threejs-scene/objects.js), com a mesma câmera e as mesmas luzes; 26.768 triângulos |
| [bus-arrives.scene](scenes/bus-arrives.scene) | o mesmo, e o ônibus, que é um arquivo OBJ com um letreiro como textura. Ele não para |
| [marbles.scene](scenes/marbles.scene) | quatro esferas num tabuleiro com textura, sob um sol e uma lâmpada |

Os objetos da primeira cena são gravados pelo [export-scene.mjs](../threejs-scene/export-scene.mjs) do trabalho em three.js, e um teste de lá compara
o arquivo com `objects.js`. O comentário no começo de [src/scene.h](src/scene.h) descreve o formato. Tudo nas cenas foi feito para este repositório.

Os arquivos OBJ de exemplo terminam com `.obj.txt`, porque o Git ignora `*.obj` aqui: esse também é o nome de arquivos compilados. O programa lê
como OBJ qualquer arquivo cujo nome não termine com `.scene`.

## O pipeline, etapa por etapa

```mermaid
flowchart LR
    A[malha] -->|modelo, visão,<br>projeção| B[espaço de recorte]
    B -->|recorte, divisão por w,<br>descarte| C[triângulos na<br>tela]
    C -->|cobertura,<br>z-buffer| D[triângulo da frente<br>em cada pixel]
    D -->|interpolação,<br>luz| E[luz linear]
    E -->|mistura das amostras,<br>sRGB| F[PPM]
```

Cada etapa é uma função de [src/pipeline.c](src/pipeline.c) que lê o que a anterior deixou. Os comandos rodam da raiz do repositório, e as imagens vão
para `build/pictures/` na pasta do trabalho, que o Git ignora. Com um nome de saída que termina com `.bmp`, o arquivo é um que o Windows abre.

### 1. Transformar os vértices

`transform_vertices` multiplica cada posição pela matriz de modelo do seu objeto, que a coloca no mundo, depois pela matriz de visão, que põe a câmera
na origem olhando ao longo de $-z$, e pela matriz de projeção, que dá o espaço de recorte. Uma normal passa pela transposta da inversa da matriz de
modelo, para continuar perpendicular a uma superfície que foi esticada.

```sh
./run computer-graphics/software-rasteriser run scenes/bus-stop.scene --show points -o build/pictures/1-points.ppm
```

### 2. Recortar e descartar

`assemble_triangles` descarta os triângulos que estão fora da vista, corta os que atravessam o plano próximo, divide por $w$, arredonda os cantos a 1/256 de
pixel e descarta os triângulos vistos por trás. Nesta cena o chão é um quadrado de 200 metros com a câmera em cima, e o plano próximo corta os seus dois
triângulos.

```sh
./run computer-graphics/software-rasteriser run scenes/bus-stop.scene --show wireframe -o build/pictures/2-wireframe.ppm
```

O plano distante também corta. Dos lados, um triângulo só é cortado quando passa de quatro vezes a largura ou a altura da vista, o que mantém pequenos os
números da próxima etapa; o que está fora da tela e dentro desse limite nunca é visitado.

### 3. Rasterizar

`rasterise` visita os pixels do retângulo em volta de cada triângulo. Três funções de aresta, em números inteiros, dizem se o meio do pixel está dentro, e
divididas pela área do triângulo são as coordenadas baricêntricas. O z-buffer guarda a profundidade e o número do triângulo mais próximo.

```sh
./run computer-graphics/software-rasteriser run scenes/bus-stop.scene --show triangles -o build/pictures/3-triangles.ppm
./run computer-graphics/software-rasteriser run scenes/bus-stop.scene --show weights -o build/pictures/3-weights.ppm
./run computer-graphics/software-rasteriser run scenes/bus-stop.scene --show depth -o build/pictures/3-depth.ppm
./run computer-graphics/software-rasteriser run scenes/bus-stop.scene --show overdraw -o build/pictures/3-overdraw.ppm
```

`weights` mostra as três coordenadas como vermelho, verde e azul, `depth` mostra o z-buffer com o que está perto em cinza claro, e `overdraw` é mais claro onde
mais triângulos cobrem o pixel; com `--keep-back-faces` se vê o que o descarte economiza.

**A regra das arestas.** Um pixel pertence a um triângulo quando o seu meio está dentro dele, ou exatamente na aresta de cima ou numa aresta da esquerda. Uma aresta
de cima é horizontal e tem o triângulo embaixo; uma da esquerda é qualquer outra que tenha o triângulo à direita. Dois triângulos que dividem uma aresta a têm em
lados opostos, então os pixels que estão nela são de um deles: não há buraco e nada é pintado duas vezes. Os cantos são números inteiros, então "exatamente" não
tem tolerância.

### 4. Sombrear

`shade` visita cada pixel uma vez, não importa quantos triângulos o cubram, e calcula o ponto, a normal e o lugar na textura do triângulo da frente, com a
perspectiva corrigida. Depois soma a luz:

```math
L = k_d \left( L_a + \sum_i L_i \max(0, \mathbf{n} \cdot \mathbf{l}_i) \right) + k_s \sum_i L_i \max(0, \mathbf{r}_i \cdot \mathbf{v})^n
```

```sh
./run computer-graphics/software-rasteriser run scenes/bus-stop.scene --show normals -o build/pictures/4-normals.ppm
./run computer-graphics/software-rasteriser run scenes/marbles.scene --show ambient -o build/pictures/4-ambient.ppm
./run computer-graphics/software-rasteriser run scenes/marbles.scene --show diffuse -o build/pictures/4-diffuse.ppm
./run computer-graphics/software-rasteriser run scenes/marbles.scene --show highlights -o build/pictures/4-highlights.ppm
./run computer-graphics/software-rasteriser run scenes/marbles.scene --shading flat -o build/pictures/4-flat.ppm
./run computer-graphics/software-rasteriser run scenes/marbles.scene --shading pixel -o build/pictures/4-pixel.ppm
```

Com `--shading flat`, a luz é calculada no meio de cada triângulo da malha, com a normal do seu plano, e o triângulo inteiro a recebe.

**O espaço das cores.** A luz é somada em luz linear, em que o dobro do número é o dobro da luz. As cores das cenas e dos arquivos MTL estão em sRGB, como no CSS, e
ficam lineares quando são lidas; as amostras de um pixel também são misturadas em luz linear; o último passo transforma cada valor no mais próximo dos 256 níveis do
sRGB. Valores acima de 1 ficam brancos.

### 5. Gravar a imagem

`write_image` grava um arquivo PPM do tipo P6: um cabeçalho curto em texto, e depois três bytes para cada pixel.

```sh
./run computer-graphics/software-rasteriser run scenes/bus-stop.scene --samples 3 -o build/pictures/5-bus-stop.ppm
```

## Como rodar

### Num contêiner

Da raiz do repositório (veja o [guia de execução](../../docs/running.pt-BR.md) para a primeira vez):

```sh
./run computer-graphics/software-rasteriser test     # compila e roda os testes
./run computer-graphics/software-rasteriser run      # desenha todas as cenas de exemplo em build/pictures/
./run computer-graphics/software-rasteriser run scenes/marbles.scene --preview    # desenha uma, também no terminal
./run computer-graphics/software-rasteriser run --help
./run computer-graphics/software-rasteriser demo     # toca uma sessão roteirizada, com as imagens em texto
./run computer-graphics/software-rasteriser shell    # abre um shell na mesma imagem
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos. O GIMP e o ImageMagick abrem arquivos PPM.

Um arquivo OBJ pode ser desenhado sozinho, com uma câmera que o vê inteiro. A parada de ônibus como o trabalho em three.js a exporta:

```sh
./run computer-graphics/threejs-scene shell          # no shell: node export-obj.mjs, e depois exit
./run computer-graphics/software-rasteriser run ../threejs-scene/build/bus-stop.obj
```

### Nativamente

Nesta pasta, `make` compila `build/rasteriser` e `sh render.sh` desenha as cenas. `make test` precisa de Python 3 e de um compilador com AddressSanitizer, e usa o
Valgrind e o clang-format quando existem.

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | `gcc`, `make`, `python3` | `make && build/rasteriser scenes/bus-stop.scene` |
| macOS | as ferramentas de linha de comando (`xcode-select --install`), Python 3 | `make && build/rasteriser scenes/bus-stop.scene` |
| Windows | MSYS2 com `mingw-w64-ucrt-x86_64-gcc` e `make`, no seu shell UCRT64 | `make && build/rasteriser scenes/bus-stop.scene` |

O programa foi conferido com o GCC 14 no Debian, no contêiner, e não numa instalação nativa de nenhum dos três sistemas.

**Os mesmos bytes em outro lugar.** Os testes comparam o SHA-256 de 17 imagens. O programa só usa operações que a IEEE 754 define até o último bit (`+`, `-`, `*`, `/` e a
raiz quadrada) e tem o seu próprio seno, as suas potências e a sua curva sRGB, então qualquer máquina com aritmética `double` de 64 bits deve desenhar os mesmos bytes. Três
coisas podem mudá-los:

- um compilador que junta uma multiplicação e uma soma numa instrução só, o que a opção `-ffp-contract=off` do Makefile proíbe;
- `-ffast-math`, ou `/fp:fast`, que deixam o compilador mudar a ordem das operações;
- a unidade x87 dos processadores de 32 bits, que tem mais dígitos do que um `double`.

No contêiner os bytes são os mesmos com `-O0`, `-O1` e os sanitizers, `-O2` e `-O3 -march=native`. Quando uma soma de verificação muda, o teste diz onde a imagem parece
diferente, ou que nada parece e só um arredondamento mudou.

### Exemplo

```text
$ build/rasteriser scenes/bus-arrives.scene --samples 3 --preview 80 --no-color
build/pictures/bus-arrives.ppm: 640 x 400 pixels, 9 samples in each
      27600 triangles
       4204 outside the view
      12623 seen from behind
          1 without an area on the screen
      10772 drawn; 4 triangles were clipped
    2886933 fragments, for 1610935 pixels with something in front
################################################################################
################################################################################
################################################################################
################################################################################
################################################################################
################################################################################
################################################################################
################################################################################
####################****#############*+###*+++++++++++++++*+++++++++++**********
##############***#####+#**++==+++++++--###=.....::::.  .::::::::::::::-:+*******
######**++====++*+*###+######=+++++**--+*+-:..   ..    .     .:    .:...-+++++++
############**+-=-----:=+****++++++++==***++:......    .     ..    .::  :#######
##############*---:-=#++++%%+=+++++++==###++--------==----::.:.    .::...*######
#############+=----::***#@@@%=:-=--==-=*##++:-==-:::::::-----=.    :::::-#######
##############+----:-****###**+*****+=.--***-=-::::-++=::..+- .    :::=:*#######
################=---####@@@@@#+++****+-+=*##+####***+==-::.:..=::::=++=----==++*
########################%@@@=:::::***++*-****#############***++=-::::-==-:::::++
########################**++:::::.*#****=###########################**++=-::::::
############################:.::..*##########################################**+
############################+....:##############################################
#############################*+**###############################################
################################################################################
################################################################################
################################################################################
################################################################################
```

## Conceitos

- **Coordenadas homogêneas.** Com um quarto número $w$, uma matriz 4x4 também move um ponto e prepara a perspectiva, que é uma divisão.
- **Recorte antes da divisão.** Um ponto atrás da câmera tem $w < 0$, e a divisão o colocaria na frente. Sutherland e Hodgman cortam o polígono com um plano
  depois do outro, no espaço de recorte, em $O(n)$ para cada plano.
- **Funções de aresta.** O sinal de um produto vetorial diz de que lado da aresta um pixel está. De um pixel para o próximo ele muda por uma constante, então o teste custa
  três somas.
- **O z-buffer.** Cada pixel lembra a menor profundidade. Os triângulos podem vir em qualquer ordem, e o custo é o número de fragmentos.
- **Interpolação com a perspectiva correta.** Na tela, $1/w$ e tudo o que é dividido por $w$ mudam em linha reta; uma coordenada de textura não muda.
  `--interpolation affine` mostra a diferença.
- **Iluminação e interpolação de Phong.** A luz de um ponto tem três partes, e a normal é interpolada antes de a luz ser calculada, para que um brilho possa ser menor
  do que um triângulo.

A explicação completa, com um triângulo seguido à mão por todas as etapas, está em [O pipeline gráfico](../notes/graphics-pipeline.pt-BR.md).

## Testes

```sh
./run computer-graphics/software-rasteriser test
```

- **Testes de unidade** ([tests/](tests/)), com AddressSanitizer e UBSan. As matrizes, as coordenadas baricêntricas, a interpolação e a luz são comparadas com valores
  feitos à mão; o seno, as potências e as cores, com a biblioteca de C.
- **Cobertura.** 3.000 triângulos aleatórios cobrem os mesmos pixels que um teste de cada pixel em aritmética exata. Em 200 malhas aleatórias que enchem a tela, cada pixel
  é pintado uma vez. De dentro de formas fechadas, em 60 direções cada, todo pixel tem uma parede.
- **Recorte.** Um chão que vai para trás da câmera é comparado, em cada pixel, com o ponto onde o raio daquele pixel o encontra. Dois triângulos que dividem uma aresta são
  cortados no mesmo ponto dela, até o último bit.
- **Arquivos errados.** 52 arquivos OBJ, MTL e de cena com um erro são recusados com a linha e o motivo. 400 malhas com cantos a até um bilhão de metros são desenhadas sem
  estouro.
- **Imagens** ([tests/pictures_test.py](tests/pictures_test.py)). 17 imagens de 320 por 200 pixels são comparadas com as somas de verificação de
  [tests/expected/pictures.txt](tests/expected/pictures.txt), com o programa compilado para uso e com o dos sanitizers. Ao lado de cada soma estão as cores médias de 16 por 10
  blocos, que dizem onde uma imagem com outros bytes parece diferente.
- A **linha de comando**, o **Valgrind**, o formato do código e a **demonstração**.

Depois de uma mudança feita para mudar as imagens, olhe para elas e rode `python3 tests/pictures_test.py build/rasteriser --record` no shell do trabalho.

## Limitações

- Não há sombras, reflexos nem transparência: a luz de um ponto não sabe nada dos outros objetos. O
  [traçador de raios](../ray-tracer/README.pt-BR.md) desenha as mesmas cenas com eles, e compara as suas imagens com as deste programa.
- Uma textura não tem cópias menores nem filtro. Longe, os seus texels são pulados, e `--samples` só ajuda até 8 por 8.
- `map_Kd` e as outras texturas dos arquivos MTL não são lidas, e a cor ambiente `Ka` também não: a luz ambiente usa a cor difusa.
- O nome de um material é o mesmo na cena inteira. Quando dois arquivos OBJ usam um nome para duas cores, a primeira vence.
- Um polígono de um arquivo OBJ tem que ser convexo. Faces sem normais são planas, e os grupos de suavização não são usados.
- Os cantos são arredondados a 1/256 de pixel. Um triângulo mais fino do que isso pode virar ou perder a sua área, e então os pixels em volta podem ser pintados duas vezes,
  ou ter a cor de um vizinho.
- A imagem tem no máximo 16.384 amostras de cada lado, e o programa usa um núcleo.
- A câmera não pode olhar reto para cima nem reto para baixo.

## Além do enunciado

- **Texturas com a perspectiva corrigida**, em texto dentro da cena: a estrada e o letreiro de `bus-arrives.scene`, o tabuleiro de `marbles.scene`.
  `--interpolation affine` as desenha erradas de propósito.
- **O que cada etapa sabe**: as dez imagens de `--show`.
- **Uma volta em torno da cena**: `--frames 36` dá a volta no alvo e grava de `<cena>-000.ppm` a `<cena>-035.ppm`.
- **Superamostragem**: `--samples N` desenha N por N amostras em cada pixel e mistura a luz delas.
- **Um formato de cena** com grupos, materiais, texturas e arquivos dentro de arquivos, com erros que dizem a linha.
- **Uma prévia no terminal**, em cores ou com caracteres, e arquivos BMP.
- **O tempo de cada etapa**: `--timing 41` imprime a tabela abaixo.

| Etapa | `bus-stop`, 1 amostra | `bus-arrives`, 9 amostras |
|---|---|---|
| 1. transformar os vértices | 1,0 ms | 1,5 ms |
| 2. recortar e descartar | 4,0 ms | 5,2 ms |
| 3. rasterizar | 5,0 ms | 63 ms |
| 4. sombrear | 24 ms | 199 ms |
| 5. misturar as amostras | 4,6 ms | 7,9 ms |
| 6. gravar o arquivo | 9,2 ms | 9,8 ms |
| todas | 49 ms | 288 ms |

As duas são imagens de 640 por 400 pixels, medidas no contêiner do Docker Desktop no Windows, num núcleo de um Intel Core i7-13620H que também estava ocupado com outro
trabalho: as medianas de 41 e de 21 execuções. As duas primeiras etapas custam por triângulo, e as outras por amostra.

## Referências

- SHIRLEY, P.; MARSCHNER, S. Fundamentals of computer graphics. 3. ed. A K Peters, 2009; GORTLER, S. J. Foundations of 3D computer graphics. MIT Press, 2012; HUGHES, J. F.
  et al. Computer graphics: principles and practice. 3. ed. Addison-Wesley, 2014.
- PHONG, B. T. Illumination for computer generated pictures. Communications of the ACM, 1975; SUTHERLAND, I. E.; HODGMAN, G. W. Reentrant polygon clipping. Communications of
  the ACM, 1974; PINEDA, J. A parallel algorithm for polygon rasterization. SIGGRAPH, 1988.

Os detalhes estão nas [referências de computação gráfica](../../docs/references/computer-graphics.md).
