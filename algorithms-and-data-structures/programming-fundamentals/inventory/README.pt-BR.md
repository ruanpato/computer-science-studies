[English](README.md) · **Português**

# Inventário

Um programa de terminal que guarda os itens de um depósito: o que há, quantos, onde e por quanto. Ele junta as
listas de [funções](../c-exercises/functions/README.pt-BR.md) e de
[structs](../c-exercises/structs/README.pt-BR.md) num programa de três arquivos-fonte, e o seu depósito de
exemplo é de um vilão com meias esquerdas demais.

| | |
|---|---|
| Área | [Fundamentos de programação](../README.pt-BR.md) |
| Linguagem e ferramentas | C11; GCC, Make e Valgrind |
| Roda em | `c-cpp` |

## O que pede

Um programa com um menu que guarda registros e responde a perguntas sobre eles.

- Cada item tem um código, um nome, uma quantidade, um mínimo, um preço e um lugar, que é uma prateleira e uma
  posição.
- O menu lista os itens, inclui, procura e remove, dá entrada e saída de unidades, ordena por código, nome ou
  valor, e mostra os que estão abaixo do mínimo.
- Dois itens nunca têm o mesmo código nem o mesmo lugar, e ninguém tira mais unidades do que há.
- Os itens podem ser salvos num arquivo de texto e lidos de volta.

## Como rodar

### Em container

Na raiz do repositório (veja o [guia de execução](../../../docs/running.pt-BR.md) para a primeira
configuração):

```sh
./run algorithms-and-data-structures/programming-fundamentals run inventory/lair.txt     # o menu, com os itens de exemplo
./run algorithms-and-data-structures/programming-fundamentals run                        # o menu, sem nada dentro
./run algorithms-and-data-structures/programming-fundamentals demo                       # toca uma sessão roteirizada, sem entrada
./run algorithms-and-data-structures/programming-fundamentals test                       # compila e testa a área
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos. O caminho do arquivo é relativo à pasta da
área, e a opção 9 escreve no arquivo que foi dado: use uma cópia para manter o `lair.txt` como está.

### Nativo

Em `algorithms-and-data-structures/programming-fundamentals`:

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | `gcc` e `make` do gerenciador de pacotes | `make build/inventory/inventory && build/inventory/inventory inventory/lair.txt` |
| macOS | Xcode Command Line Tools (`xcode-select --install`) | `make build/inventory/inventory && build/inventory/inventory inventory/lair.txt` |
| Windows | WSL, com os requisitos do Linux | `make build/inventory/inventory && build/inventory/inventory inventory/lair.txt` |

Os comandos nativos foram conferidos no Linux, dentro do container, e não no macOS nem no Windows.

`--no-color` e a variável `NO_COLOR` desligam as cores, e `--help` mostra o uso.

### Exemplo

Aqui é o `printf` que digita: o que está acabando, e uma tentativa de tirar dois botões de um estoque de um.

```text
$ make -s build/inventory/inventory && printf '8\n5\n4\n2\n0\n' | build/inventory/inventory inventory/lair.txt
Read inventory/lair.txt.

8 items, worth 6531.50
  1 list     2 add     3 find           4 receive units   5 withdraw units
  6 remove   7 sort    8 running low    9 save            0 quit
Option: 8
Code  Name                            Place    Units  Minimum      Price          Value
   2  Banana peel, slippery side up   A2           3       10       0.40           1.20  low
   5  Cue card for monologues         A3          40       60       0.15           6.00  low
   8  Instant coffee, 1 kg            D1           2        6      32.75          65.50  low

8 items, worth 6531.50
  1 list     2 add     3 find           4 receive units   5 withdraw units
  6 remove   7 sort    8 running low    9 save            0 quit
Option: 5
Code: 4
Self-destruct button, units now: 1
How many units? 2
There are not that many units. Nothing was taken out.

8 items, worth 6531.50
  1 list     2 add     3 find           4 receive units   5 withdraw units
  6 remove   7 sort    8 running low    9 save            0 quit
Option: 0
Bye!
```

## Conceitos

- **Módulos.** `inventory.c` tem os registros e as regras, e não lê nem imprime; `storage.c` transforma itens em
  linhas e de volta; `main.c` conversa com quem usa. Cada cabeçalho diz o que o seu módulo oferece, e as funções
  que só um arquivo usa são `static`.

  ```mermaid
  flowchart LR
      main["main.c: menu, perguntas, tabelas"] --> storage["storage.c: texto e arquivos"]
      main --> inventory["inventory.c: registros e regras"]
      storage --> inventory
      tests["tests/inventory_test.c"] --> storage
      tests --> inventory
  ```

- **Registros aninhados.** `struct inventory` tem um vetor de 100 `struct item` e quantos estão em uso, e cada
  item tem uma `struct place`.
- **Resultados.** Uma operação devolve um `enum result` que diz o que aconteceu, e `describe()` o põe em
  palavras, então as regras ficam separadas das mensagens.
- **Ponteiros para funções.** A entrada e a saída de unidades fazem as mesmas perguntas: `change_units()` recebe
  como argumento a função a chamar.
- **Ordenação por inserção.** Cada item recua passando pelos que vêm depois dele, em $O(n^2)$ movimentos de
  registros inteiros; com até 100 itens, são no máximo $\frac{100 \cdot 99}{2} = 4950$ comparações.
- **Dinheiro em centavos.** Os preços são números inteiros de centavos: um `double` não tem 0,10 exato.

A explicação completa está em [Funções e registros](../../notes/functions-and-records.pt-BR.md).

## Testes

- `tests/inventory_test.c` testa as regras e o formato do arquivo sem o menu: um inventário cheio, códigos e
  lugares repetidos, unidades nos seus limites, preços e números inválidos, e um arquivo que é escrito e lido de
  volta.
- `tests/sessions.sh` digita entradas gravadas (`tests/*.in`) e compara a tela inteira com `tests/*.expected`.
  Cada sessão diz numa frase o que mostra. Ele também roda a demonstração.

Os dois rodam no Valgrind quando ele está instalado. Uma falha imprime a linha da conferência ou a diferença
entre as telas.

```sh
./run algorithms-and-data-structures/programming-fundamentals test
```

## Limitações

- Cabem até 100 itens, num vetor de tamanho fixo.
- Um nome tem até 30 bytes, então menos letras quando algumas têm acento. A busca e a ordenação por nome tratam
  uma letra acentuada como diferente da letra sem acento, e a maiúscula dela como diferente da minúscula.
- Um item não pode ser editado: para mudar o nome, o preço ou o lugar, remova-o e inclua-o de novo.
- Não há como desfazer, nem trava: dois programas com o mesmo arquivo escrevem um por cima do outro.
- Salvar escreve só os itens: os comentários que havia no arquivo se perdem.

## Além do enunciado

O próprio programa vai além das duas listas. Ele também tem:

- **Um arquivo fácil de ler.** Uma linha por item, como `3;12;4;89.90;B1;Cardboard shark`; uma linha errada é
  recusada pelo seu número. Experimente com `inventory/lair.txt`.
- **Um salvamento seguro.** O arquivo novo é escrito ao lado do antigo e depois toma o lugar dele, então um disco
  cheio não destrói o que havia.
- **Sessões que dá para ler.** Quando a entrada não vem de um teclado, o programa imprime o que lê, então uma
  sessão gravada parece uma que alguém digitou.
- **Uma demonstração que se confere.** `./run algorithms-and-data-structures/programming-fundamentals demo` para
  com um erro quando um passo não deixa o arquivo como deveria.

## Referências

- MANZANO, J. A. N. G.; OLIVEIRA, J. F. de. Algoritmos: lógica para desenvolvimento de programação de
  computadores. 22. ed. Érica, 2009.

Veja as [referências da área](../../../docs/references/algorithms-and-data-structures.md).
