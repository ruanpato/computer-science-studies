[English](README.md) · **Português**

# Os algoritmos aleatorizados ao lado do C

Duas pontes entre o pacote em Python da [pasta acima](../README.pt-BR.md) e o C. Chaves feitas com primos sorteados passam pelo
programa de RSA de [security/rsa](../../../security/rsa/README.pt-BR.md), do jeito que ele é, nas duas direções. E `bloom.c`, 53
linhas que foram escritas a partir do formato do filtro de Bloom, chega aos mesmos hashes, às mesmas posições e aos mesmos bytes.

| | |
|---|---|
| Área | [Probabilidade e estatística](../../README.pt-BR.md) |
| Linguagem e ferramentas | C (C11), GCC com os sanitizers dele, clang-format; Python 3.12 ou mais novo, só com a biblioteca padrão |
| Roda em | `c-cpp` |

É um trabalho à parte porque precisa de um compilador de C, e a imagem do trabalho em Python não tem nenhum.

## O que pede

- primos do tamanho que o programa de RSA deste repositório aceita, sem mudar esse programa;
- uma mensagem que é cifrada com eles, e volta por ele;
- os mesmos bits para as mesmas chaves, em outra linguagem.

## Como rodar

### Num contêiner

Da raiz do repositório (veja o [guia de execução](../../../docs/running.pt-BR.md) para a primeira configuração):

```sh
./run probability-and-statistics/randomised-algorithms/c-checks test       # compila os dois programas e roda as 4 checagens
./run probability-and-statistics/randomised-algorithms/c-checks shell      # um shell na imagem c-cpp
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. Não há `run` nem `demo`: a interface é a da pasta acima.

### Nativamente

| Sistema | Requisitos | Comandos, a partir desta pasta |
|---|---|---|
| Linux | GCC, clang-format 19 ou mais novo e Python 3.12 ou mais novo | `sh run-checks.sh` |
| macOS | os mesmos, com o GCC do Homebrew no lugar de `gcc` | os mesmos |
| Windows | WSL, com os pacotes do Linux | os mesmos |

As checagens rodaram no contêiner, com GCC 14 e Python 3.13. Nada rodou nativamente.

### Exemplo

Depois de `test`, dentro do contêiner (`shell`):

```text
$ build/bloom 32 3 pastel coxinha pamonha brigadeiro
132d2c2fc4af358c 12 27 10
582e3812be178d4c 12 31 18
bd07c60df20574fc 28 9 22
5eb4dcfbb4326143 3 30 25
08 16 44 da
```

Cada linha tem o hash misturado de uma chave e as posições dela, e a última tem os bytes do filtro.

## Conceitos

- **O intervalo dos primos.** `rsa.c` lê $n$ como um `int`, e então $n = pq < 2^{31}$. Primos de $2^{15}$ a 46.340, que é
  $\lfloor \sqrt{2^{31}} \rfloor$, sempre cabem, e o módulo sempre tem 31 bits.
- **Um programa, duas direções.** `rsa.c` calcula $x^{e'} \bmod n$, onde $e'$ é o inverso do expoente que ele lê. Com $(n, e, c)$
  ele decifra. Com $(n, d, m)$, o inverso de $d$ é $e$, e ele cifra.
- **Aritmética módulo $2^{64}$.** O hash do filtro multiplica números de 64 bits e fica com a metade de baixo. Em C é isso que
  `uint64_t` faz, e o Python precisa de uma máscara.

O texto dos dois trabalhos é [Algoritmos aleatorizados](../../notes/randomised-algorithms.pt-BR.md).

## Testes

`run-checks.sh` roda quatro checagens:

- `format`: `bloom.c` segue o `.clang-format` do repositório;
- `build`: `security/rsa/rsa.c` e `bloom.c` compilam com `-Wall -Wextra -Wpedantic -Werror`, e também com os sanitizers de endereço
  e de comportamento indefinido;
- `rsa`: 300 chaves da semente 2026, cada uma com uma mensagem sorteada, e o menor e o maior par de primos do intervalo com as
  mensagens 0, 1 e $n - 1$: 306 casos. O Python cifra e o C decifra, e depois o C cifra e tem de achar o número do Python. Cada caso
  roda na compilação simples e na que tem os sanitizers;
- `bloom`: o filtro do exemplo e 200 filtros de 1 a 1.999 bits e de 1 a 11 posições, com chaves que têm acentos e espaços.

```sh
./run probability-and-statistics/randomised-algorithms/c-checks test
```

## Limitações

- `bloom.c` põe chaves e imprime. Ele não pergunta por uma chave, e as chaves vêm da linha de comando, então não podem ter o byte 0.
- A mensagem é um número inteiro abaixo de $n$, sem preenchimento.
- As chaves são quebradas pelo programa que as lê: é isso que `rsa.c` faz, por divisão.

## Referências

- RFC 9923. The FNV non-cryptographic hash algorithm. 2026.

Onde e quando ela foi conferida está nas
[referências de probabilidade e estatística](../../../docs/references/probability-and-statistics.md).
