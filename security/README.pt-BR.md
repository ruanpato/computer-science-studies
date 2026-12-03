[English](README.md) · **Português**

# Segurança

Codificação e criptografia na prática: um programa que quebra uma chave RSA pequena para ler uma mensagem, a
codificação de Huffman, uma cifra de substituição e o ataque que a quebra, uma autoridade certificadora de teste com
um verificador das suas cadeias, e um tutorial sobre assinar commits do Git com uma chave GPG.

Cada pasta abaixo é um trabalho, com o seu README e os seus testes, menos o tutorial, que é um texto para
seguir.

| Trabalho | O que mostra | Roda em |
|---|---|---|
| [rsa](rsa/README.pt-BR.md) | `rsa.c`: dada uma chave pública $(n, e)$ e um texto cifrado $c$, ele fatora $n$ para achar $\varphi(n)$, calcula o expoente privado $d$ como o inverso de $e$ módulo $\varphi(n)$ com o algoritmo de Euclides estendido, e imprime a mensagem $c^d \bmod n$. Com $n = 3233$, $e = 17$ e $c = 2790$ ele imprime 65 | `c-cpp` |
| [rsa/javascript](rsa/javascript/README.pt-BR.md) | `rsa.js`, o mesmo programa em JavaScript, conferido com os mesmos casos e arquivos esperados do `rsa.c` | `node` |
| [huffman-and-substitution](huffman-and-substitution/README.pt-BR.md) | a codificação de Huffman, com a árvore, a tabela de códigos, códigos canônicos e um arquivo comprimido que detecta danos, comparada com o `gzip`; e uma cifra de substituição monoalfabética, com chaves que são permutações do alfabeto. Um texto e o seu cifrado são comprimidos para o mesmo tamanho | `python` |
| [breaking-substitution](breaking-substitution/README.pt-BR.md) | um ataque que lê um texto em português cifrado com a cifra acima, sem a chave: um primeiro palpite pelas frequências das letras, subida de encosta nas frequências de pares e trios contadas em um corpus público, e uma medida de quantas vezes ele funciona para cada comprimento | `python` |
| [certificate-chain](certificate-chain/README.pt-BR.md) | uma raiz, uma intermediária e o certificado de um servidor, feitos com o OpenSSL na hora de rodar, e um verificador em Python que os lê byte a byte, confere as assinaturas RSA e as segue até a raiz. Trinta certificados bons e ruins, cada um com a resposta do `openssl verify` ao lado | `python` |
| [free-theme-tutorial/tutorial](free-theme-tutorial/tutorial/README.pt-BR.md) | um tutorial, em inglês e em português, sobre criar uma chave GPG Ed25519, adicionar a parte pública dela ao GitHub e assinar commits e tags com o Git | a sua máquina, com `gpg` e `git` |

Da raiz do repositório:

```sh
./run security/rsa test                                          # compila, confere e roda o rsa.c em cada caso
./run security/rsa/javascript test                               # confere o rsa.js e o roda nos mesmos casos
./run security/rsa run < security/rsa/tests/cases/textbook.in    # o rsa.c lê "n e c" da entrada: imprime 65
./run security/rsa/javascript run ../tests/cases/textbook.in     # o rsa.js lê o arquivo que recebe: imprime 65
./run security/huffman-and-substitution test                     # confere a codificação de Huffman e a cifra
./run security/huffman-and-substitution demo                     # oito cenas sobre as duas, cada uma conferida
./run security/breaking-substitution test                        # confere o ataque à cifra
./run security/breaking-substitution demo                        # uma mensagem lida sem a chave, em sete cenas
./run security/certificate-chain test                            # faz uma autoridade de teste e confere o verificador
./run security/certificate-chain demo                            # certificados bons e ruins, em sete cenas
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. O PowerShell não tem `<`, então mande a
entrada do `rsa.c` pelo pipe:

```powershell
Get-Content security\rsa\tests\cases\textbook.in | .\run.ps1 security/rsa run    # imprime 65
```

O README de cada trabalho dá os comandos nativos.

## Conceitos

| Texto | O que explica |
|---|---|
| [RSA](notes/rsa.pt-BR.md) | a geração das chaves, a função totiente de Euler e o algoritmo de Euclides estendido, a cifração e a decifração por eleva-e-multiplica e por que uma desfaz a outra, e por que um módulo pequeno entrega a chave privada, com um exemplo resolvido de cada passo |
| [Certificados e confiança](notes/certificates.pt-BR.md) | o que é assinado e por que um resumo não basta, os bytes do DER, como uma cadeia sobe até uma raiz, e tudo o que conferir além das assinaturas, com uma assinatura e o limite de intermediárias feitos à mão |
| [Codificação de Huffman](notes/huffman-coding.pt-BR.md) | códigos livres de prefixos, a árvore construída à mão, por que nenhum código por símbolo é mais curto, a entropia como limite, e os códigos canônicos que os arquivos guardam |
| [A cifra de substituição](notes/substitution-cipher.pt-BR.md) | a chave como uma permutação e a sua inversa, quantas chaves existem e por que isso não basta, e o que a cifra não esconde |
| [Análise de frequência](notes/frequency-analysis.pt-BR.md) | as frequências de letras e de pares, a pontuação de uma chave calculada à mão, a subida de encosta com reinícios, o ganho de uma troca, e de quanto texto um ataque precisa |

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
| Uma cifra para estudo, em [huffman-and-substitution](huffman-and-substitution/) | [8.7 Erros frequentes de implementação](https://github.com/ruanpato/cybersecurity-study-handbook/blob/main/pt-BR/HANDBOOK.md#87-erros-frequentes-de-implementação), entre eles usar uma cifra própria |
| Assinar commits com uma chave GPG, no [tutorial](free-theme-tutorial/tutorial/README.md) | [8.4 Integridade e autenticidade](https://github.com/ruanpato/cybersecurity-study-handbook/blob/main/pt-BR/HANDBOOK.md#84-integridade-e-autenticidade); [8.9 Exemplo trabalhado — assinaturas digitais](https://github.com/ruanpato/cybersecurity-study-handbook/blob/main/pt-BR/HANDBOOK.md#89-exemplo-trabalhado--assinaturas-digitais); [2.11 Git e controle de versão](https://github.com/ruanpato/cybersecurity-study-handbook/blob/main/pt-BR/HANDBOOK.md#211-git-e-controle-de-versão) |
