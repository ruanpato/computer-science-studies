[English](README.md) · **Português**

# Segurança

Criptografia de chave pública na prática: um programa que quebra uma chave RSA pequena para ler uma
mensagem, e um tutorial sobre assinar commits do Git com uma chave GPG.

| Pasta | O que contém |
|---|---|
| [rsa](rsa/) | `rsa.c` e `javascript/rsa.js`, o mesmo programa em C e em JavaScript: dada uma chave pública $(n, e)$ e um texto cifrado $c$, ele fatora $n$ para achar $\varphi(n)$, calcula o expoente privado $d$ como o inverso de $e$ módulo $\varphi(n)$ com o algoritmo de Euclides estendido, e imprime a mensagem $c^d \bmod n$. Com $n = 3233$, $e = 17$ e $c = 2790$ ele imprime 65. |
| [free-theme-tutorial/tutorial](free-theme-tutorial/tutorial/README.md) | um tutorial, em inglês, sobre criar uma chave GPG Ed25519, adicionar a parte pública dela ao GitHub e assinar commits com o Git |

A `rsa` são dois trabalhos, que conferem os dois programas com os mesmos casos e arquivos esperados: `rsa`
compila o `rsa.c` com make e gcc, e `rsa/javascript` roda o `rsa.js` com Node.js, com prettier e eslint. Da
raiz do repositório:

```sh
./run security/rsa test                                                  # compila, confere e roda o rsa.c em cada caso
./run security/rsa/javascript test                                       # confere o rsa.js e o roda nos mesmos casos
./run security/rsa/javascript run ../tests/cases/textbook.in             # imprime 65
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. O `rsa.c` lê `n e c` da entrada
padrão, e o `rsa.js`, do arquivo dado como argumento. Nem a `rsa` nem o tutorial têm um README próprio
ainda.

## Conceitos

| Texto | O que explica |
|---|---|
| [RSA](notes/rsa.pt-BR.md) | a geração das chaves, a função totiente de Euler e o algoritmo de Euclides estendido, a cifração e a decifração por eleva-e-multiplica e por que uma desfaz a outra, e por que um módulo pequeno entrega a chave privada, com um exemplo resolvido de cada passo |

Os livros e manuais estão nas [referências de segurança](../docs/references/security.md).

## Para continuar: o handbook de cibersegurança

O [Cybersecurity Handbook & Study Roadmap](https://github.com/ruanpato/cybersecurity-study-handbook) é um
livro introdutório e um roteiro de estudo, em inglês e em português, que continua a partir daqui: ética e
um laboratório seguro, ciência da computação e programação para segurança, sistemas operacionais, redes,
segurança web, criptografia, identidade e acesso, defesa, ataque autorizado e carreira, com um catálogo de
laboratórios e projetos. O [capítulo de criptografia](https://github.com/ruanpato/cybersecurity-study-handbook/blob/main/pt-BR/HANDBOOK.md#capítulo-8--criptografia)
cobre os temas desta área:

| Tema aqui | Seção do handbook |
|---|---|
| Chaves RSA, o expoente privado e a decifração, em [rsa](rsa/) | [8.3 Simétrica × assimétrica](https://github.com/ruanpato/cybersecurity-study-handbook/blob/main/pt-BR/HANDBOOK.md#83-simétrica--assimétrica); [8.7 Erros frequentes de implementação](https://github.com/ruanpato/cybersecurity-study-handbook/blob/main/pt-BR/HANDBOOK.md#87-erros-frequentes-de-implementação), entre eles usar uma cifra própria; [8.8 Criptografia pós-quântica](https://github.com/ruanpato/cybersecurity-study-handbook/blob/main/pt-BR/HANDBOOK.md#88-criptografia-pós-quântica-pqc), sobre fatoração e RSA |
| Assinar commits com uma chave GPG, no [tutorial](free-theme-tutorial/tutorial/README.md) | [8.4 Integridade e autenticidade](https://github.com/ruanpato/cybersecurity-study-handbook/blob/main/pt-BR/HANDBOOK.md#84-integridade-e-autenticidade); [8.9 Exemplo trabalhado — assinaturas digitais](https://github.com/ruanpato/cybersecurity-study-handbook/blob/main/pt-BR/HANDBOOK.md#89-exemplo-trabalhado--assinaturas-digitais); [2.11 Git e controle de versão](https://github.com/ruanpato/cybersecurity-study-handbook/blob/main/pt-BR/HANDBOOK.md#211-git-e-controle-de-versão) |
