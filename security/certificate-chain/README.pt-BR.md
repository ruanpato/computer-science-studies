[English](README.md) · **Português**

# Uma autoridade certificadora de teste e um verificador de cadeias

Dois scripts fazem uma pequena autoridade certificadora com o OpenSSL: uma raiz, uma intermediária e o certificado
de um servidor. O `chain`, um verificador em Python, lê esses certificados byte a byte, segue as assinaturas até a
raiz e diz por que aceita ou recusa cada um. Trinta certificados bons e ruins recebem a mesma pergunta do
`openssl verify`.

É para estudo. As chaves não têm senha e o verificador faz só uma parte do que um de verdade tem de fazer, então não
use nenhum dos dois para proteger nada. Nada daqui entra nos certificados em que o seu sistema ou o seu navegador
confiam, e não ponha a raiz de teste neles: quem tem a chave dela poderia então se passar por qualquer site no seu
computador.

| | |
|---|---|
| Área | [Segurança](../README.pt-BR.md) |
| Linguagem e ferramentas | shell e OpenSSL para os certificados; Python 3.14 para o verificador, com a biblioteca padrão e a potência modular da [matemática discreta](../../mathematics-for-computing/discrete-mathematics/README.pt-BR.md); Ruff |
| Roda em | `python` |

## O que pede

Fazer uma autoridade de teste e descobrir se dá para confiar num certificado:

- criar uma raiz, uma intermediária e o certificado de um servidor com o OpenSSL, com todas as chaves feitas na hora
  de rodar;
- explicar cada passo: o par de chaves, o pedido de assinatura, a assinatura, as extensões e a cadeia;
- escrever um verificador em Python que confere as assinaturas, as datas, quem pode assinar por outros e o caminho
  até uma raiz confiável;
- mostrar certificados que têm de ser recusados: vencido, do emissor errado, mudado depois da assinatura, e assinado
  por quem não é autoridade;
- explicar os campos de um certificado e como certificados, autoridades e confiança se encaixam.

## Conteúdo

| Arquivo | O que tem |
|---|---|
| [openssl/make-chain.sh](openssl/make-chain.sh) | a autoridade, com um comando para cada passo |
| [openssl/make-cases.sh](openssl/make-cases.sh) | os outros certificados e as listas de revogados |
| [openssl/extensions.cnf](openssl/extensions.cnf), [openssl/revocation.cnf](openssl/revocation.cnf) | o que cada tipo de certificado pode fazer, e como as listas são feitas |
| [chain/der.py](chain/der.py) | o leitor de DER, a codificação dos certificados |
| [chain/certificate.py](chain/certificate.py) | os campos de um certificado e de uma lista |
| [chain/signature.py](chain/signature.py) | a conferência de uma assinatura RSA |
| [chain/verify.py](chain/verify.py) | o caminho até uma raiz, e tudo o que cada passo tem de cumprir |
| [chain/cases.py](chain/cases.py) | os trinta casos, e a mesma pergunta para o `openssl` |
| [chain/https.py](chain/https.py) | um servidor com o certificado de teste, e clientes |
| [chain/cli.py](chain/cli.py), [chain/report.py](chain/report.py), [chain/demo.py](chain/demo.py) | os comandos, o que eles mostram, e a sessão roteirizada |
| [tests/](tests/) | os testes |

## Como rodar

### Num contêiner

Da raiz do repositório (veja o [guia para rodar](../../docs/running.pt-BR.md) na primeira vez):

```sh
./run security/certificate-chain test             # faz uma autoridade nova e roda os testes
./run security/certificate-chain demo             # uma sessão roteirizada, em sete cenas
./run security/certificate-chain run cases        # todos os casos, com o openssl ao lado
./run security/certificate-chain run https        # um servidor e três clientes, no contêiner
./run security/certificate-chain run show build/pki/party.crt
./run security/certificate-chain shell            # abre um shell na imagem python
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. A compilação faz os certificados em `build/pki`,
que o Git ignora, e os guarda enquanto os scripts não mudam. O `run make --again` faz outros.

### Nativamente

| Sistema | O que precisa | Compilar e rodar |
|---|---|---|
| Linux | Python 3.13 ou mais novo, e OpenSSL 3.4 ou mais novo; `ruff` para os testes | `python3 -m chain make`, `python3 -m chain cases` e `sh tests/run-tests.sh` |
| macOS | o mesmo, de um gerenciador de pacotes: o `openssl` do sistema é o LibreSSL | os mesmos comandos |
| Windows | WSL, com o que o Linux precisa | os comandos do Linux |

Os comandos foram conferidos no Linux, dentro do contêiner, com Python 3.14.10 e OpenSSL 3.5.9, e não no macOS nem no
Windows.

### Comandos

| Comando | O que faz |
|---|---|
| `make` | faz a autoridade e os casos, a não ser que já estejam lá |
| `show ARQUIVO` | os campos dos certificados, ou da lista de revogados |
| `der ARQUIVO` | cada elemento de um certificado, com o lugar, o tamanho e o valor |
| `signature ARQUIVO EMISSOR` | a assinatura elevada ao expoente público, ao lado do bloco que ela tem de dar |
| `verify ARQUIVO --root RAIZ` | verifica um certificado; o status é 0 quando é aceito, 1 quando é recusado e 2 para um arquivo que não dá para ler |
| `cases` | os trinta casos, com o `openssl verify` ao lado do `chain` |
| `https` | um servidor em 127.0.0.1 e três clientes |

O `verify` também aceita `--untrusted` (certificados que podem ajudar a achar um caminho), `--host`, `--purpose`,
`--list` (listas de certificados revogados) e `--at` (uma data no lugar de hoje). O `--no-color` e a variável
`NO_COLOR` desligam as cores.

### Exemplo

O arquivo do servidor tem o certificado dele e o da intermediária. Quem lê tem a raiz.

```text
$ python -m chain verify build/pki/party-chain.crt --root build/pki/root.crt --host cake.party.test
0  O=Anthill, CN=party.test
   ok  signed by O=Anthill, CN=Anthill Kitchen
   ok  valid from 2026-01-01 to 2036-01-01
   ok  made for party.test, *.party.test, 127.0.0.1
1  O=Anthill, CN=Anthill Kitchen
   ok  signed by O=Anthill, CN=Anthill Root
   ok  valid from 2026-01-01 to 2046-01-01
   ok  an authority, with at most 0 under it
2  O=Anthill, CN=Anthill Root
   ok  one of the trusted roots
   ok  valid from 2026-01-01 to 2056-01-01
   ok  an authority

Accepted.
```

Depois o servidor assina um certificado com a própria chave. Todas as assinaturas estão certas, e isso não basta:

```text
$ python -m chain verify build/pki/by-server.crt --root build/pki/root.crt --untrusted build/pki/party-chain.crt
0  O=Anthill, CN=sweets.party.test
   ok  signed by O=Anthill, CN=party.test
   ok  valid from 2026-01-01 to 2036-01-01
1  O=Anthill, CN=party.test
   ok  signed by O=Anthill, CN=Anthill Kitchen
   ok  valid from 2026-01-01 to 2036-01-01
   no  signed a certificate, and is not an authority (basicConstraints)
   no  signed a certificate, and keyUsage has no keyCertSign
2  O=Anthill, CN=Anthill Kitchen
   ok  signed by O=Anthill, CN=Anthill Root
   ok  valid from 2026-01-01 to 2046-01-01
   no  allows 0 authorities under it (pathlen), and has 1
3  O=Anthill, CN=Anthill Root
   ok  one of the trusted roots
   ok  valid from 2026-01-01 to 2056-01-01
   ok  an authority

Refused: the issuer is not an authority; the issuer may not sign certificates; too many authorities under one.
```

## A autoridade, passo a passo

O [make-chain.sh](openssl/make-chain.sh) tem os comandos inteiros. Neste passo a passo, `PKI` é a pasta e as datas
ficam com o script.

**1. Um par de chaves para cada um.** O arquivo tem a chave privada, e quem tem a privada consegue calcular a
pública. Uma autoridade de verdade guarda a chave privada num aparelho que assina e nunca a mostra.

```sh
openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:2048 -out "$PKI/root.key"
openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:2048 -out "$PKI/kitchen.key"
openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:2048 -out "$PKI/party.key"
```

**2. A raiz.** É um certificado que a própria chave assinou. A assinatura só mostra que a raiz tem aquela chave. A raiz é
confiável porque quem lê decidiu assim, antes de chegar qualquer certificado.

```sh
openssl req -x509 -new -key "$PKI/root.key" -subj "/O=Anthill/CN=Anthill Root" \
    -config openssl/extensions.cnf -extensions root -out "$PKI/root.crt"
```

**3. Um pedido de assinatura.** A cozinha põe no pedido o nome e a chave pública, e assina os dois com a chave
privada. Com isso a autoridade sabe que quem pede tem a chave privada, que não sai da cozinha. O
`openssl req -in "$PKI/kitchen.csr" -noout -text -verify` mostra o pedido.

```sh
openssl req -new -key "$PKI/kitchen.key" -subj "/O=Anthill/CN=Anthill Kitchen" \
    -config openssl/extensions.cnf -out "$PKI/kitchen.csr"
```

**4. A assinatura da autoridade.** Antes deste passo, uma autoridade de verdade confere se o nome é de quem pede.
Depois ela põe o próprio nome como emissor, um número de série, as datas e as extensões, e assina tudo. As extensões
vêm do arquivo da autoridade: um pedido que quisesse ser autoridade não viraria uma.

```sh
openssl x509 -req -in "$PKI/kitchen.csr" -CA "$PKI/root.crt" -CAkey "$PKI/root.key" \
    -extfile openssl/extensions.cnf -extensions intermediate -out "$PKI/kitchen.crt"
```

**5. O servidor.** Ele pede do mesmo jeito, e a cozinha assina. A raiz só é necessária para assinar e para tomar de
volta intermediárias, então a chave dela pode ficar longe de qualquer rede.

```sh
openssl req -new -key "$PKI/party.key" -subj "/O=Anthill/CN=party.test" \
    -config openssl/extensions.cnf -out "$PKI/party.csr"
openssl x509 -req -in "$PKI/party.csr" -CA "$PKI/kitchen.crt" -CAkey "$PKI/kitchen.key" \
    -extfile openssl/extensions.cnf -extensions server -out "$PKI/party.crt"
```

**6. A cadeia.** Um servidor manda o certificado dele e os das intermediárias. Não precisa mandar a raiz: uma raiz
que viesse com o resto não provaria nada.

```sh
cat "$PKI/party.crt" "$PKI/kitchen.crt" > "$PKI/party-chain.crt"
openssl verify -CAfile "$PKI/root.crt" -untrusted "$PKI/kitchen.crt" "$PKI/party.crt"
```

## Os campos de um certificado

O `show build/pki/party.crt` mostra todos. Os nomes são os do padrão, a RFC 5280.

| Campo | O que diz | No certificado da festa |
|---|---|---|
| `version` | a 3 é a que tem extensões | 3 |
| `serialNumber` | separa este dos outros do mesmo emissor; uma lista de revogados tem estes números | um número aleatório de 160 bits |
| `signature` | o algoritmo da assinatura. Está de novo fora da parte assinada, e os dois têm de ser iguais | `sha256WithRSAEncryption` |
| `issuer` | quem assinou. Tem de ser o `subject` do próximo certificado da cadeia | `O=Anthill, CN=Anthill Kitchen` |
| `validity` | o primeiro e o último segundo em que pode ser usado | de 2026 a 2036. Um de verdade dura semanas ou meses |
| `subject` | de quem é o certificado | `O=Anthill, CN=party.test` |
| `subjectPublicKeyInfo` | a chave pública do dono | RSA, com $n$ de 2048 bits e $e = 65537$ |
| extensões | o resto, cada uma com um nome e um valor. Quem não conhece uma *crítica* tem de recusar o certificado | a tabela abaixo |
| assinatura do emissor | o único campo fora da parte assinada, além do algoritmo | 256 bytes |

| Extensão | O que diz | No certificado da festa |
|---|---|---|
| `basicConstraints` | se o dono é uma autoridade, e quantas intermediárias pode haver embaixo dela (`pathlen`) | não é autoridade; a cozinha é, com `pathlen:0` |
| `keyUsage` | o que a chave pode fazer: assinar dados, assinar certificados (`keyCertSign`), assinar listas de revogados (`cRLSign`) | `digitalSignature`, de que o início de uma conexão TLS precisa |
| `extendedKeyUsage` | para que serve o certificado | `serverAuth`: um servidor TLS |
| `subjectAltName` | os nomes do servidor. Hoje um cliente olha aqui, e não no `CN` | `party.test`, `*.party.test` e `127.0.0.1` |
| `subjectKeyIdentifier` | um nome curto para a chave do dono | o SHA-1 da chave, que aqui é um nome e não protege nada |
| `authorityKeyIdentifier` | o mesmo para a chave do emissor, para quando dois certificados têm o mesmo nome | o da cozinha |

## O que o verificador confere

1. **Os bytes.** Cada tamanho, etiqueta e número tem uma forma certa, e tudo o que é lido é esperado. Um erro diz
   onde está.
2. **O caminho.** Do certificado, ele tenta quem tem o nome do emissor, confere a assinatura e continua de lá até
   uma raiz confiável. Pode haver vários caminhos. Ele tenta no máximo 100 assinaturas e 10 certificados.
3. **As assinaturas.** RSA de 2048 a 8192 bits com SHA-256, SHA-384 ou SHA-512. Ele refaz o bloco inteiro e compara.
4. **Cada certificado do caminho.** As datas, as extensões críticas e, quando se pede, a finalidade e a revogação.
5. **Cada emissor.** O `basicConstraints` diz que é uma autoridade, o `keyUsage`, quando existe, deixa assinar
   certificados, e não há embaixo dele mais intermediárias do que o `pathlen` permite.
6. **O nome**, quando se pede: tem de estar no `subjectAltName`. Uma estrela é uma parte inteira do nome.

## Os casos, ao lado do `openssl verify`

O `cases` faz aos dois a mesma pergunta, na mesma data. Eles concordam em 23 dos 30:

- aceitos: a cadeia boa, com e sem um host, uma finalidade e listas de revogados, e uma extensão desconhecida que
  não é crítica;
- recusados: vencido, ainda não válido, com um emissor vencido, sem a intermediária, de uma raiz que não é
  confiável, de uma raiz com o nome da confiável e outra chave, com uma letra mudada, assinado por um servidor,
  embaixo de uma intermediária que não permite nenhuma, de um emissor sem `keyCertSign` ou sem `basicConstraints`,
  com uma extensão crítica desconhecida, para outro host, para outra finalidade, revogado, com um emissor revogado,
  com uma lista velha e sem uma lista.

Nos outros sete, cada um tem o seu motivo:

| Caso | `openssl verify` | `chain` | Por quê |
|---|---|---|---|
| `sha1` | aceita | recusa | o `openssl` só olha a força das chaves e dos resumos com `-auth_level`; com 2 ele também recusa |
| `short-key` | aceita | recusa | o mesmo, para uma chave de 1024 bits |
| `common-name` | aceita | recusa | o `openssl` olha o `CN` quando o `subjectAltName` não tem um nome de host. A RFC 9525 não olha |
| `unsaid-root` | aceita | recusa | a raiz confiável tem `keyCertSign` e não tem `basicConstraints`. O `openssl` aceita isso de uma raiz, e de mais ninguém |
| `constrained` | aceita | recusa | o `openssl` conhece `nameConstraints`. O `chain` não, e a extensão é crítica |
| `other-letters` | aceita | recusa | o nome do emissor está em maiúsculas. A RFC 5280 pede para ignorar isso, e o `chain` compara os bytes |
| `trusted-intermediate` | recusa | aceita | quem lê confia na cozinha e não tem a raiz. O `openssl` quer uma raiz que se assine, a não ser que receba `-partial_chain` |

## Conceitos

- **Um certificado** diz que um nome e uma chave pública andam juntos, com a assinatura de quem conferiu.
- **Uma cadeia.** Quem confia na raiz pode confiar na chave da cozinha, porque a raiz a assinou, e depois na chave
  do servidor. Cada passo precisa de uma assinatura certa e de um emissor que podia assinar.
- **Uma assinatura RSA.** O emissor eleva ao expoente privado um bloco com o resumo do certificado, e qualquer um
  eleva a assinatura $s$ ao público: $`s^e \bmod n`$ tem de ser o mesmo bloco. O `chain` faz isso com a potência da
  [matemática discreta](../../mathematics-for-computing/discrete-mathematics/README.pt-BR.md), a mesma que abre as
  mensagens das [chaves RSA pequenas](../rsa/README.pt-BR.md) desta área.
- **DER.** Um certificado é feito de elementos dentro de elementos, cada um com uma etiqueta, um tamanho e um
  conteúdo. Há um jeito só de escrever cada valor, porque a assinatura é sobre os bytes.
- **Recusar o que não se conhece.** Um verificador que pula o que não entende aceita o que a autoridade não queria.

A explicação completa está em [certificados e confiança](../notes/certificates.pt-BR.md).

## Testes

O `tests/run-tests.sh` roda o Ruff e depois o `unittest`, sobre uma autoridade feita para a ocasião numa pasta
temporária:

- o leitor de DER, com cada forma que ele tem de recusar, e os mesmos elementos do `openssl asn1parse` em todos os
  arquivos;
- os campos, ao lado dos do `openssl x509`, e 20.000 certificados e listas estragados: cada um é lido ou recusado
  com um lugar, e nenhum outro erro sai;
- as assinaturas do `openssl dgst`, e blocos quase certos, assinados com a chave do servidor de teste;
- os trinta casos, e as opções do `openssl` que acabam com três das diferenças;
- cada bit de um certificado: com qualquer um deles mudado, ele não é aceito;
- 150 cadeias de dois a cinco certificados, feitas de sementes fixas com erros em qualquer lugar: o `openssl` e o
  `chain` aceitam as mesmas, e o que o `openssl` acha de errado está entre o que o `chain` acha;
- autoridades que se assinaram em círculo, e quarenta com o mesmo nome: há uma resposta, e é não;
- os comandos, o servidor HTTPS com clientes que têm de recusá-lo, a demonstração, as sessões deste arquivo e do
  texto de conceitos;
- que nenhuma chave e nenhum certificado está entre os arquivos do trabalho.

```sh
./run security/certificate-chain test
```

Uma falha mostra o caso, ou a semente da cadeia, com o que os dois disseram.

## Limitações

- Só são conferidas assinaturas RSA do tipo PKCS #1 v1.5. O dono pode ter qualquer chave, e um emissor não: com
  ECDSA, Ed25519 ou RSA-PSS ele é recusado.
- `nameConstraints`, as políticas e os nomes em outros alfabetos da RFC 5280 não estão implementados. Os
  certificados que os têm como críticos são recusados.
- Um caminho com mais de 10 certificados é recusado, e o motivo diz isso. O `openssl verify` aceita os de 11 e de 12
  dos testes.
- Os nomes são comparados byte a byte, e o host tem de estar em ASCII.
- As listas de revogados têm de ser dadas: nada é buscado na rede, e não há OCSP. Listas em partes ou só com
  mudanças são recusadas.
- As contas levam um tempo que depende dos números. Aqui isso não importa, porque tudo numa verificação é público.
- O certificado do servidor acaba em 2036, e depois dessa data os clientes do `https` o recusam. Os outros testes
  têm uma data fixa.
- A autoridade não tem senha nas chaves, não confere quem pede e não guarda registro do que assinou.

## Além do pedido

- Listas de certificados revogados, na autoridade e no verificador:
  `python -m chain verify build/pki/revoked.crt --root build/pki/root.crt --untrusted build/pki/kitchen.crt --list build/pki/kitchen.crl --list build/pki/root.crl`.
- Um servidor HTTPS local com o certificado de teste, um cliente que lê a página e dois que a recusam:
  `python -m chain https`.
- O leitor de DER, no lugar de uma biblioteca: `python -m chain der build/pki/party.crt`.
- A assinatura à mão: `python -m chain signature build/pki/party.crt build/pki/kitchen.crt`.
- O host, a finalidade do certificado, as extensões críticas, as chaves e os resumos fracos, e as 150 cadeias
  aleatórias.

## Referências

- COOPER, D. et al. Internet X.509 Public Key Infrastructure Certificate and Certificate Revocation List (CRL) Profile.
  RFC 5280, 2008.
- MORIARTY, K. (ed.) et al. PKCS #1: RSA Cryptography Specifications Version 2.2. RFC 8017, 2016.
- SAINT-ANDRE, P.; SALZ, R. Service Identity in TLS. RFC 9525, 2023.
- NYSTROM, M.; KALISKI, B. PKCS #10: Certification Request Syntax Specification Version 1.7. RFC 2986, 2000.
- PAAR, C.; PELZL, J. Understanding Cryptography: A Textbook for Students and Practitioners. 1. ed. Springer, 2010.
- OPENSSL. Documentação da versão 3.5: `openssl-req`, `openssl-x509`, `openssl-ca`, `openssl-verify` e o formato das
  extensões.

Onde e quando cada item foi conferido está nas [referências de segurança](../../docs/references/security.md).
