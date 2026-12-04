[English](README.md) · **Português**

# Heurísticas de busca para o caixeiro-viajante

Oito jeitos de procurar um percurso curto por muitas cidades, atrás de uma só interface: busca aleatória, o vizinho mais
próximo, busca local, busca tabu, recozimento simulado, colônias de formigas, um algoritmo evolutivo e um memético. Cada um
recebe a mesma instância, semente e orçamento, e devolve o seu melhor percurso e o registro de como chegou lá. O comando
`tsp` os roda, compara e desenha os percursos no terminal.

| | |
|---|---|
| Área | [Meta-heurísticas](../README.pt-BR.md) |
| Linguagem e ferramentas | C++17, Make, `clang-format`; AddressSanitizer e UndefinedBehaviorSanitizer nos testes |
| Roda em | `c-cpp` |

O trabalho é em C++ porque um experimento são centenas de execuções com milhões de passos pequenos cada: a comparação das
cinco instâncias abaixo, 800 execuções, leva cerca de quatro segundos em 16 processadores.

## O que pede

Construir um conjunto de heurísticas de busca para o problema do caixeiro-viajante cujas execuções possam ser repetidas.

- um leitor de instâncias no formato TSPLIB, e o comprimento de um percurso;
- busca aleatória, e construção gulosa pelo vizinho mais próximo;
- busca local monótona com 2-opt, e busca tabu e recozimento simulado na mesma vizinhança;
- otimização por colônia de formigas, e um algoritmo evolutivo com um operador de recombinação;
- uma só interface para todos: entram uma instância, uma semente e um orçamento de cálculos de custo, e saem o melhor
  percurso e um registro da convergência;
- uma explicação de cada técnica e dos seus parâmetros.

## Como rodar

### Num contêiner

Da raiz do repositório (veja o [guia de execução](../../docs/running.pt-BR.md) para a primeira configuração):

```sh
./run metaheuristics/travelling-salesman test                                         # o formato, os testes e a demonstração
./run metaheuristics/travelling-salesman demo                                         # o passeio roteirizado, sem entrada
./run metaheuristics/travelling-salesman run help                                     # os comandos do tsp
./run metaheuristics/travelling-salesman run solve examples/lakes.tsp --watch         # recozimento simulado, desenhado enquanto roda
./run metaheuristics/travelling-salesman run compare examples/lakes.tsp --runs 20     # todas as técnicas, 20 vezes
./run metaheuristics/travelling-salesman shell                                        # um shell na imagem c-cpp
```

Depois de `run`, a primeira palavra é o comando do `tsp`; os caminhos são relativos a esta pasta, e os arquivos que ele
escreve ficam bem em `build/`. No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos.

### Nativamente

Desta pasta:

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | G++ com C++17 e Make | `make`, depois `build/tsp demo` |
| macOS | as ferramentas de linha de comando do Xcode | `make`, depois `build/tsp demo` |
| Windows | [MSYS2](https://www.msys2.org/) com `gcc` e `make`, ou WSL | `make`, depois `build/tsp demo` |

`make test` também precisa do `clang-format` 19. Os comandos foram conferidos dentro do contêiner, e não nativamente em
nenhum sistema.

### Comandos

```text
solve FILE               o melhor percurso que uma técnica encontra (--with TECHNIQUE, --seed N, --budget N, --set NAME=VALUE,
                         --map, --watch; --tour, --log e --svg escrevem arquivos)
techniques               as técnicas e os seus parâmetros
compare FILE...          todas as técnicas muitas vezes (--with A,B, --runs N; --csv e --curves escrevem todas as execuções)
tune FILE                uma técnica com cada combinação de valores de um ou dois parâmetros
info FILE                as cidades, as distâncias e o percurso mais curto, se é conhecido
exact FILE               o percurso mais curto, para 18 cidades no máximo
bound FILE               um comprimento que nenhum percurso consegue bater
check FILE TOUR          o comprimento de um percurso em um arquivo, ou o que há de errado com ele
generate KIND CITIES     uma instância: uniform, clusters, circle ou grid
```

Erros na linha de comando ou em um arquivo saem com status 2. As cores se desligam com `--no-color` ou com a variável
`NO_COLOR`.

### Exemplo

`examples/lakes.tsp` tem cem pontos de pesca em volta de cinco lagos.

```text
$ tsp solve examples/lakes.tsp --with memetic --seed 7
  lakes, 100 cities, by memetic algorithm, the evolutionary one with a local search on some children
  length    3,493
  bound     no tour is shorter than 3,486; this one is at most 0.20% above the shortest
  used      20,000 of 20,000 cost computations, for 414,422 candidates
  progress  ███▇▇▇▇▇▇▇▇▇▆▆▆▆▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁  206 improvements
```

`./run metaheuristics/travelling-salesman demo` faz um passeio de onze passos pelos comandos.

## As instâncias

O leitor recebe as instâncias simétricas da TSPLIB (`TYPE : TSP`): coordenadas com as funções de distância `EUC_2D`,
`EUC_3D`, `MAX_2D`, `MAX_3D`, `MAN_2D`, `MAN_3D`, `CEIL_2D`, `GEO` e `ATT`, ou uma matriz em qualquer dos nove formatos. As
distâncias são números inteiros, e o jeito de arredondá-las faz parte da instância:

| Função | Distância |
|---|---|
| `EUC_2D` | $\lfloor \sqrt{dx^2 + dy^2} + 0{,}5 \rfloor$ |
| `CEIL_2D` | $\lceil \sqrt{dx^2 + dy^2} \rceil$ |
| `ATT` | $r = \sqrt{(dx^2 + dy^2) / 10}$, arredondado para o inteiro mais próximo e, se ele fica abaixo de $r$, um a mais |
| `GEO` | em uma esfera de raio 6378,388 km, com coordenadas em graus e minutos (`DDD.MM`) e $\pi = 3{,}141592$, cortada para um inteiro depois de somar 1 |

Para `GEO`, o manual da TSPLIB arredonda os graus de uma coordenada para o inteiro mais próximo, e o FAQ dela, que é
posterior, corta a parte decimal. O programa segue o FAQ, e os arquivos concordam com ele: o percurso 1, 2, 3… de `gr666`
tem o comprimento que o manual dá, 423.710, e teria 427.458 com os graus arredondados.

Os exemplos são gerados, e o comentário de cada arquivo é o comando que o faz de novo:

| Arquivo | Cidades | Percurso mais curto |
|---|---:|---|
| [cafes.tsp](examples/cafes.tsp) | 13, em qualquer lugar | 3.482, pela solução exata |
| [carousel.tsp](examples/carousel.tsp) | 60, em um círculo | 7.560, em volta dele |
| [chessboard.tsp](examples/chessboard.tsp) | 64, em uma malha | 6.400: nenhuma estrada é mais curta do que 100 |
| [lakes.tsp](examples/lakes.tsp) | 100, em cinco grupos | 3.486: foi encontrado um percurso tão longo quanto o limite inferior |

### As instâncias da TSPLIB

Os arquivos da TSPLIB não estão no repositório, que tem o endereço e o checksum deles, em
[docs/datasets.md](../../docs/datasets.md). As páginas, o FAQ e o manual da TSPLIB não declaram licença. Um comando, fora do
contêiner, baixa o pacote das instâncias simétricas:

```sh
uv run tools/fetch_dataset.py tsplib-symmetric
```

A próxima compilação o confere e o descompacta em `build/tsplib/`:

```sh
./run metaheuristics/travelling-salesman run solve build/tsplib/berlin52.tsp --map
```

O programa lê 100 das 111 instâncias. Dez têm mais de 5.000 cidades, e `linhp318` tem uma estrada fixa. Ele conhece o ótimo
publicado de cada uma das 100, pelo nome, diz a que distância um percurso está dele, e para com um erro se um percurso for
mais curto. Sem o pacote, todo o resto funciona, e os testes que precisam dele são pulados.

## O orçamento

Todas as técnicas são comparadas com o mesmo *orçamento de cálculos de custo*. Um cálculo de custo é o que leva somar um
percurso do zero: $n$ olhadas em uma distância, para $n$ cidades. Por isso o orçamento é guardado em olhadas, ou
**leituras**, e $B$ cálculos de custo são $B \cdot n$ leituras.

**Toda olhada em uma distância custa uma leitura,** de quem quer que seja e por qualquer motivo:

| O quê | Leituras | Em cálculos de custo |
|---|---:|---:|
| o comprimento de um percurso | $n$ | 1 |
| a mudança do comprimento por um movimento 2-opt | 4 | $4/n$ |
| um percurso pelo vizinho mais próximo | $n(n-1)/2 + 1$ | cerca de $n/2$ |
| as listas das cidades mais próximas | $n(n-1)/2$ | cerca de $n/2$ |
| um passo da busca tabu, com listas de $k$ cidades | até $2n(1 + 3k)$ | até $2 + 6k$ |
| o percurso de uma formiga, com listas de $k$ cidades | até $k$ por cidade, e $n$ para o comprimento | até $k + 1$, e mais quando uma lista se esgota |
| um filho de dois percursos | $n$ | 1 |

- Um número que uma técnica guarda e que está no lugar de uma distância, como a atração de uma estrada para as formigas,
  custa uma leitura a cada vez que é usado. Senão, uma técnica poderia copiar a tabela uma vez e buscar de graça.
- O que uma técnica lembra da sua própria busca é de graça: o feromônio, a lista tabu, os comprimentos de percursos já
  pagos.
- A busca local para de somar um movimento assim que vê que ele não pode ajudar, e paga só pelo que leu.
- A busca termina na leitura que o orçamento não tem, no meio do que estiver fazendo. O melhor percurso até ali é o
  resultado.

A conta está em um só lugar, a classe `Search`, em [search.hpp](src/search.hpp). As técnicas nunca veem a tabela de
distâncias: elas pedem a uma `Search`, e ela conta.

Outras regras são possíveis, e favorecem outras técnicas. Contar cada percurso candidato como um, por mais barato que seja
o cálculo do seu comprimento, torna um movimento 2-opt tão caro quanto um percurso inteiro. Contar só as somas inteiras
torna os movimentos gratuitos. Contar o tempo depende da máquina e do cuidado de cada programa. As leituras são as mesmas em
toda parte, e aqui ficam perto do tempo. O resultado de uma execução também tem o número de `candidates`, para quem prefere
a primeira regra.

## Conceitos

### As técnicas

Todos os números abaixo são parâmetros, e `tsp techniques` os lista. As três buscas locais dividem uma vizinhança: um
*movimento 2-opt* tira duas estradas do percurso e põe as duas outras que o fecham de novo. Só são tentados os movimentos
que ligam uma cidade a uma das suas `neighbours` mais próximas.

**`random`** sorteia percursos e guarda o melhor. Não tem parâmetros, e está ali para ser vencida.

**`nearest`** começa em uma cidade, sempre vai para a mais próxima que resta, e volta para casa. Faz isso a partir de cada
cidade, em uma ordem aleatória, e depois não tem mais o que tentar.

**`local`** faz qualquer movimento que encurte o percurso, até não haver nenhum: o percurso é então um *ótimo local*. Depois
começa de novo, de outro percurso.

- `neighbours` (20), `start` (1): um percurso do vizinho mais próximo, ou um aleatório com 0.

**`tabu`** olha todos os movimentos e faz o melhor, também quando o percurso fica mais longo. Para não voltar logo, uma
estrada que saiu não pode entrar de novo por alguns passos, a menos que isso dê o melhor percurso até então.

- `tenure` (20) e `spread` (50): por quantos passos, no mínimo, e quantos a mais, ao acaso;
- `neighbours` (20), `start` (1).

**`annealing`** tenta um movimento aleatório de cada vez. Um percurso mais curto é sempre aceito, e um que é $\Delta$ mais
longo, com probabilidade $e^{-\Delta / T}$. A temperatura $T$ cai pelo mesmo fator em partes iguais do orçamento.

- `hot` (1) e `cold` (0,05): a primeira e a última temperatura, em estradas médias do primeiro percurso;
- `neighbours` (20), `start` (1).

**`ants`** é o sistema de formigas MAX-MIN. Cada formiga constrói um percurso estrada por estrada, e prefere estradas curtas
e estradas com feromônio: a estrada $ab$ tem peso $`\tau_{ab}^{\alpha} \, (1/d_{ab})^{\beta}`$. Depois de cada iteração, o
feromônio evapora, e o melhor percurso da iteração, ou a cada cinco vezes o melhor de todos, deixa um pouco. Ele é mantido
entre dois limites.

- `ants` (10) por iteração, `alpha` (1), `beta` (3), `rho` (0,3), a parte que evapora, e `neighbours` (10).

**`evolution`** mantém uma população de percursos. Dois pais são escolhidos por torneios e têm um filho por *recombinação de
arestas*, que toma as suas estradas dos pais. Muitas vezes um pedaço do filho é invertido. O filho toma o lugar do pior
percurso se for melhor, e a menos que já haja um do mesmo comprimento.

- `population` (20), `tournament` (3), `mutation` (0,8), a chance da inversão, e `operator`: 0 recombina as arestas, e 1 é o
  *cruzamento de ordem*.

**`memetic`** é o mesmo algoritmo com `polish` em 0,1: um filho em cada dez passa pela busca local.

Os valores foram escolhidos em outras quatro instâncias, duas uniformes, uma em grupos e uma em malha, com um orçamento de
20.000. Outros orçamentos e instâncias têm outros melhores valores; `tsp tune` os procura.

A explicação completa, com exemplos resolvidos, a solução exata e o limite inferior, está em
[Heurísticas de busca](../notes/search-heuristics.pt-BR.md).

### A interface

```cpp
const Instance instance = parse_instance(text);
const Result result = run(find_technique("annealing"), instance, /*seed=*/1, /*budget=*/20000, {{"hot", 2}});
result.tour;       // as cidades em ordem, a partir de 0
result.cost;       // o comprimento
result.reads;      // no máximo orçamento · n
result.candidates; // percursos cujo comprimento ficou conhecido
result.log;        // para cada percurso melhor, quantas leituras tinham sido feitas e o comprimento
```

Uma técnica nova é uma função que recebe uma `Search` e uma linha em [search.cpp](src/search.cpp):

```cpp
void my_technique(Search &search) {
    while (true) { // até o orçamento acabar
        const Tour tour = search.random.permutation(search.cities());
        search.offer(tour, search.length(tour));
    }
}
```

`run` soma de novo o percurso devolvido, com a tabela e não com a busca, e para se o comprimento não é o informado. Os
números aleatórios vêm do Mersenne Twister de 64 bits com distribuições escritas aqui, porque o padrão deixa as dele em
aberto. A mesma semente dá o mesmo resultado, com qualquer número de threads.

## O que as buscas encontram

`tsp compare`, com 20 execuções de 20.000 cálculos de custo e as sementes de 1 a 20. Um desvio é quanto a mediana das
execuções está acima do percurso mais curto, ou acima do melhor percurso da tabela para `uniform-250-6`, que vem de
`tsp generate uniform 250 --seed 6`. Esse melhor, 12.074, está no máximo 1,40% acima do mais curto.

| Técnica | cafes (13) | carousel (60) | chessboard (64) | lakes (100) | uniform-250-6 |
|---|---:|---:|---:|---:|---:|
| `random` | 25,98% | 834,33% | 234,03% | 666,22% | 853,75% |
| `nearest` | 0,00% | 0,00% | 18,12% | 17,30% | 16,37% |
| `local` | 0,00% | 0,00% | 0,00% | 0,90% | 3,68% |
| `tabu` | 0,00% | 0,00% | 1,28% | 1,36% | 4,48% |
| `annealing` | 0,00% | 0,00% | 0,00% | 0,27% | 0,82% |
| `ants` | 0,00% | 0,00% | 0,64% | 8,36% | 6,16% |
| `evolution` | 0,00% | 0,00% | 5,77% | 11,19% | 125,06% |
| `memetic` | 0,00% | 0,00% | 0,00% | 0,03% | 0,58% |

O mesmo em instâncias da TSPLIB, acima dos ótimos publicados:

| Técnica | att48 | berlin52 | gr96 | kroA100 | ch150 | a280 | pcb442 |
|---|---:|---:|---:|---:|---:|---:|---:|
| `random` | 237,52% | 206,34% | 448,94% | 546,14% | 610,49% | 1.075,90% | 1.298,17% |
| `nearest` | 13,02% | 8,47% | 15,82% | 16,05% | 8,96% | 15,39% | 16,55% |
| `local` | 0,24% | 0,00% | 0,64% | 0,47% | 0,64% | 2,64% | 2,95% |
| `tabu` | 2,33% | 2,65% | 3,95% | 1,95% | 2,32% | 4,03% | 3,10% |
| `annealing` | 0,55% | 0,00% | 0,55% | 0,45% | 1,16% | 1,16% | 1,51% |
| `ants` | 0,91% | 0,07% | 3,22% | 2,65% | 1,98% | 6,84% | 11,65% |
| `evolution` | 4,00% | 7,78% | 16,52% | 19,14% | 50,98% | 174,53% | 308,38% |
| `memetic` | 0,00% | 0,00% | 0,37% | 0,00% | 0,32% | 0,21% | 1,21% |

Com um décimo do orçamento e com dez vezes mais, em `uniform-250-6`. Aqui o desvio é acima do limite inferior, 11.907, que é
o mesmo para os três orçamentos:

| Técnica | 2.000 | 20.000 | 200.000 |
|---|---:|---:|---:|
| `nearest` | 19,29% | 18,01% | 18,01% |
| `local` | 6,23% | 5,13% | 4,48% |
| `tabu` | 12,31% | 5,95% | 4,99% |
| `annealing` | 4,49% | 2,24% | 1,60% |
| `ants` | 19,74% | 7,65% | 3,74% |
| `evolution` | 480,90% | 128,21% | 13,56% |
| `memetic` | 5,08% | 1,99% | 1,52% |

O que as tabelas mostram, para estas instâncias e estes parâmetros:

- Uma recombinação sozinha é lenta: um filho custa um percurso inteiro, e 20.000 filhos são poucos para 250 cidades. Com uma
  busca local em um filho de cada dez, o mesmo algoritmo é o melhor ou quase.
- O recozimento precisa do seu orçamento para esfriar. Depois de um décimo dele, o melhor percurso ainda é aquele de onde
  começou.
- A busca tabu olha todos os movimentos para cada passo, e por isso dá poucos passos. Aqui ela é a mais lenta das três
  buscas locais, e a que mais ganha com mais orçamento.
- O vizinho mais próximo esgota os seus percursos, um por cidade, muito antes do fim.
- O quadro é quase o mesmo nas instâncias da TSPLIB, para as quais nada foi ajustado. O algoritmo memético é o primeiro, ou
  empata em primeiro, nas sete. O recozimento e a busca local vêm em seguida, e `local` fica à frente de `annealing` em duas
  delas.

Estas são medianas de 20 execuções em uma instância de cada tipo. Se as diferenças se distinguem da sorte é uma pergunta para
testes estatísticos. A [comparação estatística](../heuristic-comparison/README.pt-BR.md) os faz em outras 24 instâncias, com
as execuções que `--csv` e `--curves` escrevem:

| Arquivo | Colunas |
|---|---|
| `--csv` | `instance,cities,technique,seed,budget,reads,candidates,cost,reference,reference_from` |
| `--curves` | `instance,technique,seed,budget_used,cost`, com `--parts` linhas por execução; `cost` fica vazio enquanto não há percurso |

Com a mesma semente, as quatro técnicas que começam do vizinho mais próximo começam da mesma cidade. Fora isso, a mesma
semente em duas técnicas não quer dizer nada.

## Testes

```sh
./run metaheuristics/travelling-salesman test
```

Eles rodam com AddressSanitizer e UndefinedBehaviorSanitizer, e cada um imprime a frase que mostra.

- **O formato** ([instance_test.cpp](tests/instance_test.cpp)): cada função de distância em casos calculados à mão, `GEO`
  contra a fórmula dos haversines em 2.000 pares, os nove formatos de matriz, e erros com as suas linhas.
- **Todas as técnicas** ([search_test.cpp](tests/search_test.cpp)), em 16 instâncias, de 3 cidades para cima, com cidades no
  mesmo lugar e com distâncias que nenhum mapa tem: o percurso é uma permutação com o comprimento informado, o orçamento é
  respeitado, o registro desce, e nenhum percurso fica abaixo do mais curto ou do limite inferior.
- **A mesma semente, o mesmo resultado,** até no registro, com uma thread ou sete; e uma execução com um orçamento menor é o
  começo de uma mais longa, menos no recozimento, cuja temperatura segue o orçamento.
- **A conta do orçamento,** contra o que cada técnica tem de ter lido.
- **Respostas conhecidas:** todas as técnicas que vão de percurso em percurso encontram o mais curto de instâncias pequenas,
  que a solução exata dá, e a solução exata é comparada com todas as ordens das cidades.
- **As peças:** um movimento 2-opt contra as estradas que ele tem de mudar, um ótimo local contra todas as trocas de duas
  estradas, a recombinação contra as estradas dos pais.
- **As ideias:** a busca tabu sem memória, o recozimento sem calor e as formigas sem feromônio dão percursos mais longos.
- **Os arquivos da TSPLIB** ([tsplib_test.cpp](tests/tsplib_test.cpp)), quando foram baixados: os comprimentos que o manual
  dá para três percursos, os 32 percursos ótimos do pacote contra os comprimentos publicados, a solução exata de três
  instâncias pequenas, e todas as técnicas e o limite inferior contra cinco ótimos.
- **A linha de comando** ([cli_test.cpp](tests/cli_test.cpp)): arquivos que são escritos e lidos de novo, quadros, cores e
  erros.

`build/checked/tests budget` roda só os testes cuja frase tem essa palavra.

## Limitações

- Só instâncias simétricas, até 5.000 cidades: as distâncias ficam em uma tabela. Arestas fixas e as funções de distância
  especiais das instâncias de cristalografia não são lidas.
- Um movimento é 2-opt. Os melhores programas para o problema usam movimentos de três estradas e mais, como os de Lin e
  Kernighan, e encontram percursos mais curtos do que estes.
- Inverter um pedaço do percurso leva até $n/2$ passos, que o orçamento não conta.
- Duas máquinas com outras bibliotecas matemáticas podem arredondar `exp`, `pow`, `cos` ou `acos` de modo diferente no último
  bit. A mesma semente pode então dar outro percurso em `annealing` e `ants`, e `GEO`, outra distância por um.
- Os parâmetros foram ajustados à mão em poucas instâncias, para um orçamento. Uma técnica que é a última nas tabelas é a
  última com estes parâmetros e esta conta.
- O limite inferior leva $O(n^2)$ passos em cada uma de até 5.000 rodadas: cerca de um segundo para 250 cidades.
- `--map` e `--watch` precisam de um terminal com caracteres Braille.

## Além do trabalho

- **A busca, desenhada enquanto roda:** `tsp solve examples/lakes.tsp --watch`, e `--svg` para um desenho.
- **Ajuste de parâmetros** com um orçamento fixo, por uma malha de valores: `tsp tune examples/lakes.tsp --with annealing
  --set hot=0.2,1,5 --set cold=0.005,0.05`.
- **Um algoritmo memético,** a recombinação e a busca local juntas.
- **Quão bom é um percurso, sem conhecer o mais curto:** o limite inferior de Held e Karp. Para `lakes.tsp` ele é igual ao
  melhor percurso, o que demonstra que esse é o mais curto: `tsp bound examples/lakes.tsp`.
- **A solução exata** por programação dinâmica, para 18 cidades no máximo: `tsp exact examples/cafes.tsp --map`.
- **Instâncias de ótimo conhecido,** em um círculo e em uma malha: `tsp generate grid 64`.
- **Comparações em todos os processadores,** com todas as execuções em um arquivo CSV.
- **Um passeio roteirizado:** `./run metaheuristics/travelling-salesman demo`, que para com um erro se um passo não mostra o
  que diz.

O [resolvedor de SAT e reduções](../../theory-of-computation/sat-and-reductions/README.pt-BR.md) toma a outra saída de um
problema difícil: uma busca exata, que responde com certeza e pode demorar demais.

## Referências

- REINELT, G. TSPLIB—A Traveling Salesman Problem Library. ORSA Journal on Computing, 3(4), 1991. DOI
  10.1287/ijoc.3.4.376.
- REINELT, G. TSPLIB95. Universität Heidelberg, [manual](https://comopt.ifi.uni-heidelberg.de/software/TSPLIB95/tsp/tsp95.pdf)
  e [FAQ](https://comopt.ifi.uni-heidelberg.de/software/TSPLIB95/tsp/TSPFAQ.html).
- CROES, G. A. A Method for Solving Traveling-Salesman Problems. Operations Research, 6(6), 1958. DOI
  10.1287/opre.6.6.791.
- BENTLEY, J. J. Fast Algorithms for Geometric Traveling Salesman Problems. ORSA Journal on Computing, 4(4), 1992. DOI
  10.1287/ijoc.4.4.387.
- GLOVER, F. Tabu Search—Part I. ORSA Journal on Computing, 1(3), 1989. DOI 10.1287/ijoc.1.3.190.
- KIRKPATRICK, S.; GELATT, C. D.; VECCHI, M. P. Optimization by Simulated Annealing. Science, 220(4598), 1983. DOI
  10.1126/science.220.4598.671.
- DORIGO, M.; MANIEZZO, V.; COLORNI, A. Ant system: optimization by a colony of cooperating agents. IEEE Transactions on
  Systems, Man, and Cybernetics, Part B, 26(1), 1996. DOI 10.1109/3477.484436.
- STÜTZLE, T.; HOOS, H. H. MAX–MIN Ant System. Future Generation Computer Systems, 16(8), 2000. DOI
  10.1016/S0167-739X(00)00043-1.
- EIBEN, A. E.; SMITH, J. E. Introduction to Evolutionary Computing. 2. ed. Springer, 2015.
- HELD, M.; KARP, R. M. A Dynamic Programming Approach to Sequencing Problems. Journal of the Society for Industrial and
  Applied Mathematics, 10(1), 1962. DOI 10.1137/0110015.
- HELD, M.; KARP, R. M. The Traveling-Salesman Problem and Minimum Spanning Trees. Operations Research, 18(6), 1970. DOI
  10.1287/opre.18.6.1138.
- MATSUMOTO, M.; NISHIMURA, T. Mersenne twister. ACM Transactions on Modeling and Computer Simulation, 8(1), 1998. DOI
  10.1145/272991.272995.

Veja as [referências de meta-heurísticas](../../docs/references/metaheuristics.md).
