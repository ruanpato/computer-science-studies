[English](README.md) · **Português**

# Matemática discreta

Contagem, recorrências, demonstrações por indução e aritmética modular, em programas pequenos o bastante para serem lidos ao lado da
matemática. Quase todo número é calculado de pelo menos duas maneiras que não compartilham nada: uma fórmula e uma lista de tudo o
que ela conta, uma recorrência e a forma fechada dela, um inverso e todos os números testados um a um. As últimas funções juntam as
outras em um RSA pequeno, em que dá para ver cada número da chave e da mensagem.

| | |
|---|---|
| Área | [Matemática para computação](../README.pt-BR.md) |
| Linguagem e ferramentas | Python 3.12 ou mais novo, só com a biblioteca padrão; ruff; unittest |
| Roda em | `python` |

É escrito em Python porque os inteiros dele não têm tamanho, então as fórmulas são as do livro, sem nada sobre estouro no meio.

## O que pede

- contar permutações, combinações e coeficientes binomiais, e listar os casos pequenos para conferir as contagens;
- calcular recorrências, entre elas os números de Stirling dos dois tipos, e compará-las com formas fechadas onde elas existem;
- demonstrar algumas identidades por indução, e pôr ao lado de cada demonstração um programa que a confere para $n$ pequeno;
- calcular com o algoritmo de Euclides, a forma estendida dele, potências modulares e inversos modulares;
- acompanhar o RSA com números pequenos por essas funções: a chave, a cifração e a decifração;
- explicar cada assunto com as suas fórmulas.

## Como rodar

### Em um contêiner

Da raiz do repositório (veja o [guia de execução](../../docs/running.pt-BR.md) para a primeira configuração):

```sh
./run mathematics-for-computing/discrete-mathematics test                          # ruff e os 76 testes
./run mathematics-for-computing/discrete-mathematics run count                     # os pares de quatro salgados, listados e contados
./run mathematics-for-computing/discrete-mathematics run count a b c --way arrangements --take 2
./run mathematics-for-computing/discrete-mathematics run pascal                    # os coeficientes binomiais, por somas
./run mathematics-for-computing/discrete-mathematics run stirling second           # ou first: os números de Stirling
./run mathematics-for-computing/discrete-mathematics run recurrence derangements   # uma regra ao lado da forma fechada
./run mathematics-for-computing/discrete-mathematics run check cassini             # uma identidade para n pequeno
./run mathematics-for-computing/discrete-mathematics run check chords              # um palpite que falha no sexto caso
./run mathematics-for-computing/discrete-mathematics run gcd 240 46                # o algoritmo de Euclides, linha por linha
./run mathematics-for-computing/discrete-mathematics run power 65 17 3233          # uma potência modular, bit a bit
./run mathematics-for-computing/discrete-mathematics run inverse 17 3120           # o número que desfaz um produto
./run mathematics-for-computing/discrete-mathematics run rsa                       # uma chave, uma mensagem e a volta dela
./run mathematics-for-computing/discrete-mathematics run rsa --random --bits 20    # o mesmo com dois primos sorteados
./run mathematics-for-computing/discrete-mathematics demo                          # oito cenas, cada uma conferida
./run mathematics-for-computing/discrete-mathematics shell                         # um shell na imagem python
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. `--no-color` (antes do comando) ou a variável `NO_COLOR` desliga
as cores. `python -m discrete --help` lista os comandos, e cada comando tem o seu `--help`.

### Nativamente

| Sistema | Requisitos | Comandos, desta pasta |
|---|---|---|
| Linux | Python 3.12 ou mais novo, e nenhuma biblioteca; ruff para as checagens de formato e de lint | `python3 -m discrete rsa`, `python3 -m discrete demo`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | os mesmos | os mesmos |
| Windows | os mesmos, no PowerShell, ou `uv` | `uv run --no-project python -m discrete demo` e `uv run --no-project python -m unittest discover -s tests -v` |

O pacote importa o teste de Miller-Rabin de
[randomised-algorithms](../../probability-and-statistics/randomised-algorithms/README.pt-BR.md) do lugar dele neste repositório, e
os testes leem arquivos de outros dois trabalhos, então a pasta tem de continuar onde está.

Os testes e todos os comandos deste README rodaram no contêiner (Python 3.14.10, ruff 0.17.6). A demo e os testes também rodaram
nativamente no Windows, com o Python 3.12.15 do `uv`.

### Exemplo

A chave do caso `textbook` de [security/rsa](../../security/rsa/README.pt-BR.md), e a mensagem dele (`run rsa`):

```text
Making the key
1. Two primes, p = 61 and q = 53.
2. The modulus, n = p q = 3,233.
3. Its totient, (p - 1)(q - 1) = 3,120.
4. The public exponent, e = 17: gcd(17, 3,120) = 1.
5. The private exponent, d = 2,753, the inverse of e modulo the totient: e d = 46,801 = 15 * 3,120 + 1.
Public: n = 3,233, e = 17. Private: d = 2,753, and p, q and the totient.

A message and its way back
65^17 = 2,790 modulo 3,233: the ciphertext.
2,790^2,753 = 65 modulo 3,233: the message.

The same way back in halves
Modulo p: 45^53 = 4 modulo 61. Modulo q: 34^49 = 12 modulo 53.
h = (4 - 12) * 38 = 1 modulo 61, and 12 + 1 * 53 = 65.
Products: 15 and 15. Their cost, with b^2 for a product of b bits: 2,160 and 540, 4.00 times less.

The message came back, both ways.
```

## Conceitos

As demonstrações, as deduções e os exemplos resolvidos estão em dois textos:
[Contagem, recorrências e indução](../notes/counting-and-recurrences.pt-BR.md) e
[Aritmética modular, até um RSA pequeno](../notes/modular-arithmetic.pt-BR.md). Em resumo:

- **Contagem.** Escolher $k$ de $n$ coisas dá $n!/(n-k)!$ listas quando a ordem importa, e cada grupo aparece em $k!$ delas, então
  há $`\binom nk = \frac{n!}{k!\,(n-k)!}`$ grupos. A última coisa está no grupo ou não, e essa é a regra de Pascal,
  $\binom nk = \binom{n-1}{k} + \binom{n-1}{k-1}$.
- **Recorrências.** A última de $n$ coisas sozinha no grupo dela ou com outras dá os números de Stirling do segundo tipo,
  $`S(n, k) = S(n-1, k-1) + k\,S(n-1, k)`$. Em mesas redondas dá os do primeiro tipo, $`c(n, k) = c(n-1, k-1) + (n-1)\,c(n-1, k)`$.
  O segundo tipo tem uma forma fechada, $`S(n, k) = \frac{1}{k!}\sum_j (-1)^{k-j}\binom kj j^n`$, e também têm as torres de Hanói, a
  sequência de Fibonacci e as outras de `recurrence`.
- **Funções geradoras.** Os termos viram os coeficientes de uma série só, e a regra vira uma equação para ela. Para Fibonacci,
  $F(x) = x/(1 - x - x^2)$, e a divisão longa dos dois polinômios dá os termos.
- **Indução.** Uma base e um passo demonstram uma identidade para todo $n$. Um programa confere quantos casos se queira e não
  demonstra nenhum dos outros: as regiões de um círculo cortado pelas cordas de $n$ pontos são 1, 2, 4, 8, 16 e depois 31.
- **Euclides.** $\gcd(a, b) = \gcd(b, a \bmod b)$. Escrever cada resto como $xa + yb$ dá $\gcd(a, b) = xa + yb$, e quando isso é 1,
  $x$ é o inverso de $a$ módulo $b$.
- **Potências.** Um quadrado por bit do expoente, e um produto por 1.
- **RSA.** Com $n = pq$ e $ed \equiv 1 \pmod{(p-1)(q-1)}$, $m^{ed} \equiv m \pmod n$ para todo $m$. O dono da chave calcula as duas
  metades módulo $p$ e módulo $q$ e as junta com o teorema chinês do resto, por cerca de um quarto do trabalho.

### Onde encontra outros trabalhos

- Os triângulos de [stirling-triangles](../../computer-organization/stirling-triangles/README.pt-BR.md), em assembly RISC-V com
  inteiros sem sinal de 64 bits, são comparados com os deste trabalho linha por linha: todos os triângulos gravados, até a linha 21
  do primeiro tipo e a 26 do segundo. As linhas seguintes não cabem lá, e aqui nada as para.
- Os primos das chaves sorteadas vêm de `random_prime` de
  [randomised-algorithms](../../probability-and-statistics/randomised-algorithms/README.pt-BR.md), que sorteia números até um passar
  no teste de Miller-Rabin, com bases fixas que são provadas para este tamanho.
- Os sete casos de [security/rsa](../../security/rsa/README.pt-BR.md) cujo módulo é o produto de dois primos também são quebrados
  aqui, com as mesmas mensagens, e o caso sem inverso é recusado pelo mesmo motivo.

## Testes

`tests/run-tests.sh` roda três checagens: `ruff format --check`, `ruff check` com as regras de `ruff.toml`, e os 76 testes de
`tests/` com unittest, cada um com o nome do que mostra:

- `test_counting.py`: as listas contra o `itertools`, para até 6 itens e na mesma ordem; cada fórmula contra o comprimento de uma
  lista; as identidades do texto para $n$ até 20;
- `test_recurrences.py`: os números de Stirling contra todas as divisões de até 8 coisas e todas as permutações de até 7, contra as
  formas fechadas até a linha 40, e contra as saídas e as linhas publicadas de `stirling-triangles`; cada recorrência contra a forma
  fechada dela e contra o que ela conta; as funções geradoras;
- `test_induction.py`: as três identidades para todo $n$ até 25, os passos das demonstrações delas, uma identidade errada que é
  apanhada, e as regiões de um círculo contadas de três maneiras, uma delas com coordenadas;
- `test_modular.py`: o mdc contra todos os divisores e o inverso contra todos os números, para módulos até 120; potências e inversos
  contra o Python, com 200 a 300 dígitos; os piores pares para Euclides; RSA com todas as chaves de primos de 3 a 23, com 300 chaves
  sorteadas, e com os casos de `security/rsa`;
- `test_note.py`: os números, as tabelas e os gráficos dos dois textos de conceitos e deste README, nas duas línguas;
- `test_cli.py`: a interface de ponta a ponta, os relatórios contra `tests/expected/`, as mensagens para valores errados, as cores e
  a demo.

```sh
./run mathematics-for-computing/discrete-mathematics test
```

As chaves sorteadas dos testes têm sementes fixas, exceto as de `rsa --random` sem semente, que têm de devolver a mensagem sejam
quais forem os primos.

## Limitações

- O RSA é para ler. Ele não tem preenchimento, os primos têm no máximo 24 bits quando são sorteados e 40 quando são digitados,
  muitas vezes usa $e = 3$, e as potências levam um tempo que depende da chave. O texto lista
  [o que falta](../notes/modular-arithmetic.pt-BR.md#o-que-falta) e mostra quanto custa cada falta. Para qualquer coisa que importe,
  use uma biblioteca que outras pessoas examinaram.
- Os programas conferem identidades, e as demonstrações estão no texto, escritas à mão. Nada aqui confere uma demonstração.
- As listas param em 1.000 linhas, os triângulos em 30, as recorrências em 100 termos e as identidades em $n = 40$. As funções não
  têm nenhum desses limites.
- O primeiro tipo dos números de Stirling tem formas fechadas aqui só para as colunas 1 a 3.
- O trabalho de uma decifração é contado em produtos, cada um com o quadrado do tamanho como custo, e não é cronometrado. O Python
  multiplica números grandes com um método mais rápido, e as reduções também custam.
- `power_steps` e `extended_rows` guardam cada passo para mostrá-lo. As funções que só precisam da resposta também as usam, e gastam
  mais memória do que poderiam.

## Além do que foi pedido

- **Funções geradoras** para Fibonacci, Hanói, Catalan e as colunas do segundo tipo, com a divisão longa de séries que faz de cada
  uma uma recorrência de novo (`series.py`).
- **A decifração em metades**, com o teorema chinês do resto, e o trabalho dos dois caminhos: `run rsa`.
- **O que um RSA pequeno entrega**, com números: os fatores, a mensagem adivinhada, o produto de dois textos cifrados, e a chave que
  sai de uma metade errada.
- **Um palpite falso** que concorda com os cinco primeiros casos: `run check chords`.
- **Formas fechadas exatas** onde a fórmula tem um $\sqrt 5$ ou um $e$, e o primeiro $n$ em que o ponto flutuante falha.
- **Um termo sem os anteriores**, para qualquer recorrência linear, elevando polinômios ao quadrado: `linear_term`.
- **A forma fechada do merge sort**, a partir dos bits dos números abaixo de $n$.
- **Uma demo roteirizada** em oito cenas, cada uma conferida: `demo`.

## Referências

- GRAHAM, R. L.; KNUTH, D. E.; PATASHNIK, O. Matemática concreta: fundamentos para a ciência da computação. 2. ed. LTC, 1995.
- ROSEN, K. H. Matemática discreta e suas aplicações. 6. ed. McGraw-Hill, 2009.
- GERSTING, J. L. Fundamentos matemáticos para a ciência da computação: um tratamento moderno de matemática discreta. 5. ed. LTC, 2004.
- LIPSCHUTZ, S.; LIPSON, M. Matemática discreta. 2. ed. Bookman, 2004.
- RIVEST, R. L.; SHAMIR, A.; ADLEMAN, L. A method for obtaining digital signatures and public-key cryptosystems. Communications of
  the ACM, 21(2), 120-126, 1978.
- QUISQUATER, J.-J.; COUVREUR, C. Fast decipherment algorithm for RSA public-key cryptosystem. Electronics Letters, 18(21), 905-907, 1982.
- RFC 8017. PKCS #1: RSA cryptography specifications version 2.2. 2016.

Onde e quando cada item foi conferido, e os outros artigos dos textos, estão nas
[referências de matemática para computação](../../docs/references/mathematics-for-computing.md).
