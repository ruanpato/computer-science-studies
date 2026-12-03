[English](README.md) · **Português**

# Algoritmos aleatorizados

O quicksort com pivô sorteado, o teste de primalidade de Miller-Rabin, um filtro de Bloom e a amostragem com reservatório. Cada um
joga dados, cada um vem com uma promessa sobre a sua sorte, e cada promessa é conferida: primeiro em todos os resultados de uma
execução pequena, com frações, e depois por medida, com uma tolerância que foi calculada e não chutada. Os primos viram chaves para
o programa de RSA deste repositório, e o filtro de Bloom é um formato que um programa em C preenche bit por bit.

| | |
|---|---|
| Área | [Probabilidade e estatística](../README.pt-BR.md) |
| Linguagem e ferramentas | Python 3.12 ou mais novo, com a biblioteca padrão para os algoritmos, o NumPy para as leis exatas e o matplotlib para os gráficos; o SciPy nos testes; ruff; unittest; C (C11) em [c-checks](c-checks/README.pt-BR.md) |
| Roda em | `python` |

Está escrito em Python porque os inteiros dele não têm tamanho, do que um teste de primalidade precisa, e porque as frações dele
deixam exatas as médias exatas. `randomised/miller_rabin.py` só usa a biblioteca padrão, e assim outros trabalhos podem importá-lo.

## O que pede

- implementar o quicksort com pivô sorteado, contar as comparações dele e comparar a média com o número esperado;
- implementar o teste de Miller-Rabin com um número escolhido de rodadas, e usá-lo para sortear primos que sirvam ao programa de RSA
  deste repositório;
- implementar um filtro de Bloom, e comparar a taxa medida de falsos positivos com a fórmula;
- implementar a amostragem com reservatório, e mostrar que todo item é escolhido com a mesma frequência;
- explicar a análise de cada algoritmo com as suas fórmulas.

## Como rodar

### Num contêiner

Da raiz do repositório (veja o [guia de execução](../../docs/running.pt-BR.md) para a primeira configuração):

```sh
./run probability-and-statistics/randomised-algorithms test                 # ruff e os 97 testes
./run probability-and-statistics/randomised-algorithms run sort             # as comparações do quicksort contra a fórmula
./run probability-and-statistics/randomised-algorithms run spread           # como elas variam, com a lei exata
./run probability-and-statistics/randomised-algorithms run prime 561 97     # testa números, e mostra os motivos
./run probability-and-statistics/randomised-algorithms run liars            # as bases que enganam o teste
./run probability-and-statistics/randomised-algorithms run race             # contra a divisão por tentativa, em contas e em tempo
./run probability-and-statistics/randomised-algorithms run rsa              # chaves para security/rsa; --lines imprime a entrada dele
./run probability-and-statistics/randomised-algorithms run bloom            # falsos positivos contra a taxa exata
./run probability-and-statistics/randomised-algorithms run bits             # um filtro de 32 bits, desenhado
./run probability-and-statistics/randomised-algorithms run hashing          # duas maneiras de fazer as posições, contra as ideais
./run probability-and-statistics/randomised-algorithms run reservoir        # com que frequência cada lugar de uma fila ganha
ls | ./run probability-and-statistics/randomised-algorithms run pick 3      # três linhas de qualquer entrada, ao acaso
./run probability-and-statistics/randomised-algorithms run plot             # cinco gráficos SVG em build/plots
./run probability-and-statistics/randomised-algorithms demo                 # oito cenas, cada uma conferida
./run probability-and-statistics/randomised-algorithms shell                # um shell na imagem python
./run probability-and-statistics/randomised-algorithms/c-checks test        # as chaves e o filtro ao lado de programas em C
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. `--seed` troca os dados que se jogam, e `--runs`, `--sizes` e
`--queries` o tamanho de um experimento. `--no-color` (antes do comando) ou a variável `NO_COLOR` desliga as cores, e
`python -m randomised --help` lista os comandos.

### Nativamente

| Sistema | Requisitos | Comandos, a partir desta pasta |
|---|---|---|
| Linux | Python 3.12 ou mais novo e `pip install numpy`; `pip install scipy matplotlib` para os testes e o `plot`; ruff para as checagens de formato e de lint | `python3 -m randomised sort`, `python3 -m randomised demo`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | os mesmos | os mesmos |
| Windows | os mesmos, no PowerShell, ou `uv` | `uv run --no-project --with numpy python -m randomised demo` e `uv run --no-project --with numpy --with scipy --with matplotlib python -m unittest discover -s tests -v` |

`sort`, `prime`, `liars`, `race`, `rsa`, `bits`, `reservoir` e `pick` não precisam de biblioteca nenhuma. Os testes e todos os
comandos deste README rodaram no contêiner (Python 3.14.10, NumPy 2.5.5, SciPy 1.18.1, matplotlib 3.11.2, ruff 0.17.6). Nada rodou
nativamente com o NumPy: a máquina Windows deste trabalho só tem Python pelo `uv`, sem ele.

### Exemplo

Quatro números, com o motivo de cada resposta (`run prime`):

```text
561 is composite: round 1 found a witness, 123.
  n - 1 = 2^4 * 35
  123^35 = 285 -> 441 -> 375 -> 375
  The fixed bases, which are proven here: composite.
3,215,031,751 is composite: round 1 found a witness, 1,372,175,474.
  n - 1 = 2^1 * 1,607,515,875
  1,372,175,474^1,607,515,875 = 1,085,871,652
  The fixed bases, which are proven here: composite.
2,147,483,647 passed 20 rounds. A composite does so with probability 9.1e-13 at most.
  n - 1 = 2^1 * 1,073,741,823
  2^1,073,741,823 = 1
  The fixed bases, which are proven here: prime.
1,433,895,289 is composite: round 1 found a witness, 1,054,209,174.
  n - 1 = 2^3 * 179,236,911
  1,054,209,174^179,236,911 = 221,466,124 -> 1,117,746,132 -> 343,196,090
  The fixed bases, which are proven here: composite.
```

Uma chave e uma mensagem de `run rsa --lines`, lidas pelo programa em C de [security/rsa](../../security/rsa/README.pt-BR.md), que
quebra a chave e imprime a mensagem:

```sh
./run probability-and-statistics/randomised-algorithms run rsa --lines --keys 1
echo "1308309473 65537 88686178" | ./run security/rsa run     # imprime 1112369116
```

## Conceitos

As deduções, com exemplos resolvidos e gráficos, estão no texto [Algoritmos aleatorizados](../notes/randomised-algorithms.pt-BR.md).
Em resumo:

### Quicksort

O pivô é cada um dos $n$ itens com probabilidade $1/n$. O $i$-ésimo e o $j$-ésimo menores itens só são comparados se um dos dois é o
primeiro pivô entre os $j - i + 1$ itens de um até o outro, então a probabilidade é $2/(j - i + 1)$, e o número esperado de
comparações é

```math
\mathrm{E}\,C_n = \sum_{i<j} \frac{2}{j - i + 1} = 2(n + 1)H_n - 4n \approx 1{,}39\, n \log_2 n , \qquad H_n = \sum_{k=1}^{n} \frac1k .
```

Isso vale para $n$ itens diferentes em qualquer ordem, porque os dados são jogados no algoritmo e não na entrada. O desvio padrão
cresce como $`0{,}65\,n`$, mais devagar que a média, e o pior caso, $n(n-1)/2$, tem probabilidade $2^{n-1}/n!$.

### Miller-Rabin

Escreva $n - 1 = 2^s d$ com $d$ ímpar. Para um primo $n$ e qualquer base $a$, a sequência $a^d, a^{2d}, a^{4d}, \dots$ módulo $n$
começa em 1 ou tem $n - 1$ entre os seus $s$ primeiros termos, porque 1 não tem outra raiz quadrada módulo um primo. Uma base que
não faz nenhuma das duas coisas mostra que $n$ é composto. Um composto ímpar com $r$ primos diferentes tem

```math
S(n) = \left(1 + \frac{2^{rv} - 1}{2^r - 1}\right) \prod_{p \mid n} \gcd(d, p - 1) \le \frac{n - 1}{4}
```

bases que não conseguem mostrar isso, onde $2^v$ é a maior potência de dois que divide $p - 1$ para todos os seus primos. Então $t$
rodadas com bases sorteadas erram com probabilidade no máximo $4^{-t}$, para todo $n$, e só para compostos. Abaixo de
3.317.044.064.679.887.385.961.981 bases fixas nunca erram, e `is_prime` as usa.

### Filtro de Bloom

$n$ chaves acendem $k$ de $m$ bits cada uma, e uma chave que nunca foi posta passa quando os $k$ bits dela estão acesos:

```math
f \approx \left(1 - e^{-kn/m}\right)^k , \qquad \text{a menor em } k = \frac mn \ln 2 , \text{ onde } f \approx 2^{-k} \approx 0{,}6185^{m/n} .
```

A fórmula toma os bits como independentes, e eles não são. Com $X$ bits acesos, a taxa exata é $\mathrm{E}(X/m)^k$, que `laws.py`
calcula somando um arremesso de cada vez. Uma chave que foi posta sempre passa.

### Amostragem com reservatório

Guarde os $k$ primeiros itens. O item de número $t$ sorteia um número inteiro abaixo de $t$, e se ele for menor que $k$ o item fica
com essa posição. Por indução, todo grupo de $k$ itens tem probabilidade $`1/\binom tk`$ depois de $t$ itens:

```math
\underbrace{\frac{1}{\binom{t-1}{k}} \cdot \frac{t - k}{t}}_{\text{um grupo sem o item } t}
= \underbrace{(t - k) \cdot \frac{1}{\binom{t-1}{k}} \cdot \frac1t}_{\text{um grupo com ele}} = \frac{1}{\binom tk} .
```

Cerca de $k \ln(n/k)$ itens entram depois dos $k$ primeiros. O algoritmo L só sorteia números para eles.

## O formato do filtro

Outro programa, em outra linguagem, pode ler e preencher os mesmos bits. As funções de hash fazem parte do formato:

1. $h$ é o hash FNV-1a de 64 bits dos bytes da chave (RFC 9923). Começa em `0xcbf29ce484222325`, e cada byte entra nele por XOR
   antes de uma multiplicação por `0x100000001b3` módulo $2^{64}$.
2. $h$ é misturado pelo último passo do MurmurHash3: `h ^= h >> 33`, vezes `0xff51afd7ed558ccd`, `h ^= h >> 33`, vezes
   `0xc4ceb9fe1a85ec53`, `h ^= h >> 33`.
3. $a$ são os 32 bits de baixo de $h$, e $b$ os 32 de cima, com o menor deles aceso. Os dois são números inteiros abaixo de
   $2^{32}$.
4. As posições são $(a + i b) \bmod m$ para $i = 0, 1, \dots, k - 1$, com somas de 64 bits, e $1 \le m \le 2^{32}$.
5. O bit $j$ é o bit $j \bmod 8$, contado a partir do menor, do byte $\lfloor j/8 \rfloor$, e há $\lceil m/8 \rceil$ bytes.

Um caso pequeno, com $m = 32$, $k = 3$ e as chaves em UTF-8 (`run bits`):

| Chave | FNV-1a | misturado | posições |
|---|---|---|---|
| `pastel` | `488f80deb9ff5c0c` | `132d2c2fc4af358c` | 12, 27, 10 |
| `coxinha` | `0a9f027f9a48cc91` | `582e3812be178d4c` | 12, 31, 18 |
| `pamonha` | `b99a1006cb984dcb` | `bd07c60df20574fc` | 28, 9, 22 |
| `brigadeiro` | `4cd5c0731c487ed1` | `5eb4dcfbb4326143` | 3, 30, 25 |

Os bytes são `08 16 44 da`, com 11 bits acesos. `quibe` (3, 4, 5) e `sushi` (24, 15, 6) não estão nele, e `pudim` (27, 18, 9) é um
falso positivo. `bloom.BloomFilter.array` guarda os bytes, e [c-checks](c-checks/README.pt-BR.md) tem o mesmo formato em C. O
[armazenamento chave-valor sobre uma árvore LSM](../../databases/lsm-store/README.pt-BR.md) guarda um desses filtros em cada um
dos seus arquivos.

## Resultados

1.000 chaves, 50.000 estranhos, e o melhor $k$ para cada tamanho:

| bits por chave | $k$ | medido | taxa exata | aceito |
|---:|---:|---:|---:|:---|
| 2 | 1 | 0,3958 | 0,39355 | 0,36558 a 0,42094 |
| 4 | 3 | 0,1486 | 0,14696 | 0,12764 a 0,16774 |
| 6 | 4 | 0,0571 | 0,056087 | 0,04712 a 0,0659 |
| 8 | 6 | 0,02302 | 0,021594 | 0,01692 a 0,0269 |
| 10 | 7 | 0,00864 | 0,008201 | 0,00586 a 0,0109 |
| 12 | 8 | 0,00362 | 0,0031454 | 0,00188 a 0,00464 |
| 16 | 11 | 0,00044 | 0,00045931 | 8,00e-05 a 0,00102 |

A fórmula usual fica a menos de 0,11% da taxa exata em todos eles.

As operações que leva ter certeza de um primo, pela divisão por tentativa e por 20 rodadas de Miller-Rabin (`run race`). São as
mesmas em toda execução:

| Primo | divisões | produtos módulo $n$ |
|---:|---:|---:|
| 6.577 | 41 | 295 |
| 803.053 | 448 | 490 |
| 70.563.109 | 4.200 | 688 |
| 3.889.816.061 | 31.184 | 989 |
| 645.150.880.961 | 401.606 | 1.123 |

O último primo levou 98 ms pela divisão por tentativa e 0,5 ms pelo teste, cada um a mediana de cinco tentativas no contêiner, numa
máquina que também fazia outras coisas.

## Testes

`tests/run-tests.sh` roda três checagens: `ruff format --check`, `ruff check` com as regras de `ruff.toml`, e os 97 testes de
`tests/` com unittest, cada um com o nome do que mostra:

- `test_quicksort.py`: 3.000 listas contra `sorted`; a média, a variância e a lei das comparações a partir de todas as escolhas dos
  pivôs, até 6 itens; cada ordem de 4 itens; as médias medidas;
- `test_miller_rabin.py`: a divisão por tentativa abaixo de 60.000; os números de Carmichael abaixo de 30.000; os menores
  pseudoprimos fortes de cada lista de bases fixas; o número de mentirosos contra experimentar toda base; com que frequência o teste
  é enganado; os primos sorteados e as chaves;
- `test_bloom.py`: o hash contra os vetores de teste da RFC; o caso pequeno acima; 300 filtros que nunca esquecem; as taxas medidas;
  a lei exata contra os números de Stirling do segundo tipo e contra o SciPy;
- `test_reservoir.py`: todos os resultados do algoritmo R para até 8 itens; as frequências dos dois algoritmos; um fluxo que só pode
  ser lido uma vez;
- `test_chance.py`: as tolerâncias contra o SciPy, e três programas errados que as mesmas checagens rejeitam;
- `test_note.py`: os números e os gráficos do texto de conceitos e deste README, nos dois idiomas;
- `test_cli.py`: a interface de ponta a ponta, os relatórios contra `tests/expected/`, as mensagens para valores errados, as cores,
  a demonstração e os gráficos.

```sh
./run probability-and-statistics/randomised-algorithms test
```

### A que distância um valor medido pode ficar

As tolerâncias são calculadas em `randomised/chance.py`. Cada checagem estatística tem um intervalo do qual um programa certo sai
com probabilidade no máximo $10^{-6}$, considerando todas as sementes:

- uma contagem de sucessos independentes tem as caudas exatas da binomial, com metade do $10^{-6}$ de cada lado;
- as contagens de muitos lugares ou grupos repartem o $10^{-6}$ entre elas;
- os falsos positivos de um filtro são uma mistura de binomiais, uma para cada número de bits que podem estar acesos;
- a média de 200 ordenações tem o limite de Chernoff, com a função geradora de momentos exata do número de comparações.

As sementes são fixas, e então os testes dão a mesma resposta em toda execução. São 38 checagens assim, e por isso um programa certo
falha em alguma delas com outra semente em no máximo 38 de um milhão de casos. Os filtros são a exceção: as chaves deles são fixas,
a garantia é para funções de hash ideais, e as medidas de `run hashing` dizem a que distância do ideal estas estão. Checagens como
essas, com experimentos menores, também rodaram uma vez com outras 100 sementes, 2.100 ao todo, e nenhuma falhou.

## Limitações

- Os números vêm do gerador do Python, o Mersenne Twister, e nada aqui testa esse gerador. Sem semente, os primos e as amostras usam
  o sistema operacional.
- As chaves têm primos de 16 bits, porque o programa em C lê números inteiros abaixo de $2^{31}$. Elas ensinam, e não protegem nada:
  aquele programa as quebra por divisão.
- `random_prime` dá a todo primo do intervalo a mesma chance, e não olha as outras propriedades de que uma chave em uso precisa.
- $4^{-t}$ é para um composto que já estava lá antes de as bases serem sorteadas. Uma semente que alguém conhece tira isso.
- As posições de uma chave vêm de um hash só, de 64 bits. Em filtros pequenos isso é pior que funções de hash ideais: cerca de 40%
  mais falsos positivos com 10 chaves e 80 bits, 5% com 100 chaves e 800 bits, e nada que desse para medir com 1.000 chaves e 8.000
  bits. Com 16 bits por chave pode haver alguns por cento a mais.
- O hash não tem chave secreta. Alguém que escolhe as chaves pode encher o filtro ou achar falsos positivos de propósito.
- O filtro não tem remoção, não cresce, e não conta as chaves. O programa não o grava num arquivo: o formato são os bytes na
  memória.
- O algoritmo R e o algoritmo L escolhem um grupo, e a ordem dele não é aleatória.
- Os números esperados de `sort` são para itens diferentes. Itens repetidos custam menos.
- A lei exata do quicksort vai até 100 itens, e a do filtro até $2 \times 10^9$ arremessos vezes bits.
- Os testes comparam execuções com semente com relatórios guardados. O Python e o NumPy não prometem os mesmos sorteios em toda
  versão futura. Se eles mudarem, `tests/expected/` e alguns números do texto têm de ser gerados de novo.

## Além do que foi pedido

- **As leis exatas ao lado dos valores medidos**: o número de comparações para cada contagem, os falsos positivos sem a aproximação,
  e os mentirosos de cada composto. `run spread`, `run bloom` e `run liars`.
- **Gráficos**: os falsos positivos contra o número de bits, o espalhamento do quicksort, os mentirosos, a corrida e o reservatório,
  como arquivos SVG: `run plot`.
- **Miller-Rabin contra a divisão por tentativa**, em operações e em tempo: `run race`.
- **Todos os resultados de uma execução pequena**, com frações: `randomised/exhaustive.py` responde a cada pergunta de um programa
  de todas as maneiras.
- **Programas errados** que os testes têm de rejeitar, e um hash sem o passo de mistura: `run bloom --scheme raw`.
- **O algoritmo L**, que pula os itens que não entram: `run reservoir`.
- **Bases fixas** com um limite provado, e a probabilidade de que um número que passou seja composto, que não é $4^{-t}$.
- **Linhas de qualquer entrada, ao acaso**: `run pick`.
- **As mesmas chaves e os mesmos bits em C**: [c-checks](c-checks/README.pt-BR.md).
- **Uma demonstração roteirizada** em oito cenas, cada uma conferida: `demo`.

## Referências

- MOTWANI, R.; RAGHAVAN, P. Randomized algorithms. Cambridge University Press, 1995.
- MITZENMACHER, M.; UPFAL, E. Probability and computing: randomized algorithms and probabilistic analysis. Cambridge University
  Press, 2005.
- HOARE, C. A. R. Quicksort. The Computer Journal, 5(1), 10-16, 1962.
- RABIN, M. O. Probabilistic algorithm for testing primality. Journal of Number Theory, 12(1), 128-138, 1980.
- MONIER, L. Evaluation and comparison of two efficient probabilistic primality testing algorithms. Theoretical Computer Science,
  12(1), 97-108, 1980.
- SORENSON, J.; WEBSTER, J. Strong pseudoprimes to twelve prime bases. Mathematics of Computation, 86(304), 985-1003, 2016.
- BLOOM, B. H. Space/time trade-offs in hash coding with allowable errors. Communications of the ACM, 13(7), 422-426, 1970.
- BOSE, P. et al. On the false-positive rate of Bloom filters. Information Processing Letters, 108(4), 210-213, 2008.
- KIRSCH, A.; MITZENMACHER, M. Less hashing, same performance: building a better Bloom filter. Random Structures & Algorithms,
  33(2), 187-218, 2008.
- VITTER, J. S. Random sampling with a reservoir. ACM Transactions on Mathematical Software, 11(1), 37-57, 1985.
- LI, K.-H. Reservoir-sampling algorithms of time complexity O(n(1 + log(N/n))). ACM Transactions on Mathematical Software, 20(4),
  481-493, 1994.
- RFC 9923. The FNV non-cryptographic hash algorithm. 2026.

Onde e quando cada entrada foi conferida, e os artigos sobre as outras listas de bases fixas, estão nas
[referências de probabilidade e estatística](../../docs/references/probability-and-statistics.md).
