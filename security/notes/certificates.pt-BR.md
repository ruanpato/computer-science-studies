[English](certificates.md) · **Português**

# Certificados e confiança

Uma chave pública deixa desconhecidos conversarem em segredo e conferirem assinaturas, desde que cada um tenha a
chave certa do outro. Um certificado é o jeito de uma chave chegar junto com um nome que alguém conferiu. Este texto
explica o que é assinado nele, como um certificado leva a outro até uma raiz, e por que uma assinatura certa é só
uma das coisas a conferir. O conjunto de autoridades, certificados e regras se chama **infraestrutura de chaves
públicas**, PKI na sigla em inglês.

**Antes de ler:** a chave pública e a privada do [RSA](rsa.pt-BR.md), e potências módulo $n$, nesse texto ou em
[aritmética modular](../../mathematics-for-computing/notes/modular-arithmetic.pt-BR.md).
**Neste repositório:** [uma autoridade de teste e um verificador de cadeias](../certificate-chain/README.pt-BR.md),
com os certificados deste texto.

## A chave errada

Uma formiga quer encomendar um bolo em `party.test`. O servidor manda a chave pública, a formiga cifra o pedido com
ela, e só o servidor consegue ler. Mas chaves não têm rosto. Alguém no meio do caminho pode mandar outra chave no
lugar, ler o pedido, cifrar de novo com a chave do servidor e passar adiante. A matemática funcionou o tempo todo,
com a chave errada.

A formiga precisa de alguém que conheça o servidor, em quem ela já confie, e que diga por escrito: *esta chave é
deste nome*. Esse escrito é o certificado, esse alguém é uma **autoridade certificadora**, e o que impede a
falsificação é uma assinatura.

## Uma assinatura

### Como funciona

No RSA, $d$ desfaz $e$ e $e$ desfaz $d$. Quem tem o expoente privado $d$ assina, e todos verificam:

1. faça o **resumo** $h$ da mensagem, um número de tamanho fixo que depende dela inteira;
2. a assinatura é $s = h^d \bmod n$, que precisa de $d$;
3. quem verifica calcula o resumo de novo, e compara com $`s^e \bmod n`$, que só precisa da chave pública.

### Exemplo resolvido

A chave pequena do
[texto com o RSA](../../mathematics-for-computing/notes/modular-arithmetic.pt-BR.md#rsa-com-números-pequenos) tem
$n = 3233$, $e = 17$ e $d = 2753$. Seja o resumo a soma dos códigos das letras, um ruim que dá para fazer à mão:

| Mensagem | Resumo $h$ | Assinatura $h^{2753} \bmod 3233$ | De volta: $s^{17} \bmod 3233$ |
|---|---:|---:|---:|
| `party.test` | 1054 | 2133 | 1054 |
| `pasty.test` | 1055 | 1311 | 1055 |

Se alguém muda uma letra e deixa a assinatura, o resumo é 1055 e a assinatura continua dando 1054. Não são iguais, e
a mensagem é recusada. Para fazer 1311 seria preciso ter $d$.

Agora troque a ordem de duas letras: `patry.test` também tem o resumo 1054, então **a assinatura de `party.test`
serve para ele**. Uma assinatura vale o que vale o resumo, e este é muito ruim. Ninguém conhece duas mensagens com o
mesmo SHA-256. Duas com o mesmo SHA-1 são conhecidas, e por isso o `chain` recusa assinaturas com ele.

### O bloco

O resumo sozinho seria um número muito menor do que $n$, e as potências têm estrutura: o produto de duas assinaturas é a
assinatura do produto. Então o que se eleva a $d$ é um bloco do tamanho de $n$, com uma forma fixa:

```text
00 01 ff ff ff ... ff 00 | o nome do resumo, em DER | o resumo
```

Há um bloco certo para cada mensagem, e um só. O `is_valid`, em
[`signature.py`](../certificate-chain/chain/signature.py), faz esse bloco e compara tudo:

```python
return power(number, key.e, key.n).to_bytes(size) == padded(message, algorithm, size)
```

O outro jeito seria abrir o bloco, pular os `ff` e ler o resumo. Parece igual, e não é: um programa que não confere
que o resumo está bem no fim deixa espaço para bytes que alguém pode escolher, e com um $e$ pequeno isso pode bastar
para fazer uma assinatura sem $d$.

## Um certificado

### O que é assinado

Um certificado tem três partes: a assinada, o algoritmo e a assinatura. A parte assinada tem o nome de quem deu
(`issuer`), o nome do dono (`subject`), a chave do dono, duas datas, um número de série e as extensões. O
[trabalho](../certificate-chain/README.pt-BR.md#os-campos-de-um-certificado) tem uma tabela com cada campo.

Uma assinatura é sobre bytes, então todos têm de concordar com os bytes de um nome ou de uma data. O **DER** é esse
acordo. Cada elemento é uma etiqueta, um tamanho e um conteúdo, e o conteúdo pode ser mais elementos:

```text
30 11                          uma SEQUENCE, com 17 bytes
   06 03 55 04 03              um OBJECT, com 3: 2.5.4.3, o nome comum (CN)
   0c 0a 70 61 72 74 79 ...    uma UTF8STRING, com 10: "party.test"
```

Um conteúdo com 128 bytes ou mais tem um tamanho em vários bytes: `82 03 83` quer dizer que o tamanho está nos
próximos 2 bytes, e é 899. Ninguém pode escrever um tamanho com mais bytes do que precisa, e o mesmo vale para
números e valores lógicos. Com dois jeitos de escrever um valor, dois programas poderiam ler coisas diferentes nos
mesmos bytes assinados.

### Exemplo resolvido

O que identifica um objeto é uma lista de números numa árvore, como 2.5.4.3. Os dois primeiros dividem um byte,
$40 \cdot 2 + 5 = 85 = \mathtt{55}_{16}$, e cada um dos outros tem o seu: `55 04 03`. Um número acima de 127 ocupa
vários bytes, com 7 bits em cada um, e o primeiro bit diz que ainda há mais: 113549 é
$6 \cdot 128^2 + 119 \cdot 128 + 13$, e vira `86 f7 0d`.

## Uma cadeia

Há servidores demais para a formiga saber quem assina cada um. Ela começa com poucas **raízes**, que vieram com o
sistema. Uma raiz assina intermediárias, e uma intermediária assina servidores:

```mermaid
flowchart TB
    R["<b>Anthill Root</b><br>issuer: Anthill Root<br>a formiga já tem"]
    K["<b>Anthill Kitchen</b><br>issuer: Anthill Root<br>CA, pathlen 0"]
    P["<b>party.test</b><br>issuer: Anthill Kitchen<br>não é uma CA"]
    R -- "a chave da raiz<br>confere a assinatura de" --> K
    K -- "a chave da cozinha<br>confere a assinatura de" --> P
```

O servidor manda o certificado dele e o da cozinha. A formiga lê de baixo para cima, procurando quem tem o nome do
emissor, até chegar a uma raiz que ela tem. A confiança vai de cima para baixo: a formiga conhece a chave da raiz,
então consegue conferir a cozinha; depois conhece a chave da cozinha, e consegue conferir o servidor.

A raiz se assina, e isso não garante nada sobre ela: qualquer um pode fazer um certificado que diz "Anthill Root" e
assiná-lo. O que conta é que este, byte a byte, já estava com a formiga.

### Por que uma intermediária

A chave de uma autoridade que assina todo dia tem de estar perto da rede. Se alguém a leva, quem confia na
autoridade está em apuros. Com uma intermediária, a chave da raiz pode ficar num cofre, e só é necessária quando uma
intermediária é feita ou tomada de volta. Trocar uma intermediária é uma assinatura. Trocar uma raiz é mexer em
todos os computadores que a têm.

### Como achar o caminho

```text
verify(certificado):
    para cada caminho, do certificado por emissores com assinaturas certas, até uma raiz confiável:
        confere cada certificado do caminho
        se nada está errado: aceita
    recusa
```

Um nome pode ter vários certificados: uma intermediária que duas raízes assinaram, ou uma velha e a sucessora. Então
o primeiro caminho que não funciona não é o fim. Os certificados vêm de um desconhecido, que pode mandar dois que se
assinaram um ao outro, ou cem com o mesmo nome. O programa não usa um certificado duas vezes num caminho, e conta as
assinaturas que confere.

## Por que uma assinatura certa não basta

O certificado da festa tem uma chave, e qualquer chave pode assinar. Deixe o servidor assinar um certificado para
`sweets.party.test`, e mandá-lo com o dele e o da cozinha. Todas as assinaturas dessa cadeia estão certas. Se nada
mais contasse, quem tivesse um certificado para um nome poderia fazer um para qualquer outro nome do mundo.

Por isso um certificado também diz o que o dono pode fazer, e quem verifica tem de olhar:

| O que se pergunta | Onde está | O que dá errado sem isso |
|---|---|---|
| O emissor é uma autoridade? | `basicConstraints`, CA | um servidor assina por outros nomes |
| A chave dele pode assinar certificados? | `keyUsage`, `keyCertSign` | uma chave para outra coisa vira autoridade |
| Quantas pode haver embaixo? | `basicConstraints`, `pathlen` | uma autoridade para um fim faz outras |
| Está no prazo? | `validity` | uma chave perdida há anos ainda funciona |
| Foi tomado de volta? | uma lista que o emissor assina | o mesmo, para uma chave perdida ontem |
| É para este uso? | `extendedKeyUsage` | o certificado de um cliente se passa por servidor |
| É para este nome? | `subjectAltName` | qualquer certificado bom serve para qualquer site |
| Há mais alguma coisa? | uma extensão **crítica** | um limite que o verificador não conhece não é um limite |

A última linha é a que torna as outras possíveis no futuro. Alguém inventa um limite novo e o marca como crítico. Os
verificadores de antes não o conhecem, e recusam o certificado em vez de ignorar o limite.

### Exemplo resolvido: pathlen

O `pathlen` conta as intermediárias abaixo de uma autoridade, e não o último certificado, que não é uma delas. A
cozinha tem `pathlen:0`:

| Cadeia, do servidor para cima | Intermediárias embaixo da cozinha | |
|---|---:|---|
| `party.test` ← Kitchen ← Root | 0 | aceita |
| `party.test` ← Pantry ← Kitchen ← Root | 1, a despensa | recusada, porque 1 é mais do que 0 |

A despensa tem uma assinatura certa da cozinha, e diz que é uma autoridade. A cozinha é que não podia fazer uma.

### Revogação

Um certificado com a chave perdida vale até o último dia, a não ser que alguém diga o contrário. O emissor assina
uma lista dos números de série que tomou de volta, com uma data para a próxima lista. A data importa: sem ela,
alguém no meio do caminho poderia continuar entregando a lista do ano passado, em que o número não está. E quando
não há lista, quem verifica tem de escolher entre recusar um certificado bom e aceitar um que talvez tenha sido
tomado de volta. O `chain` recusa, quando se pediu que olhasse a revogação. A outra resposta para o mesmo problema é
fazer certificados que duram poucos dias.

## O que um certificado não diz

Ele diz que a autoridade conferiu que a chave é do nome. Não diz que `party.test` é honesto, que o bolo é bom, ou
que o servidor é bem cuidado. E tudo isso depende de cada raiz que o computador tem: qualquer uma delas pode assinar
por qualquer nome. É por isso que uma raiz de teste na lista de um sistema é um buraco de verdade.

## Erros comuns

- **Confiar na raiz que veio com a cadeia.** Todos podem mandar uma raiz. A que conta é a que já estava aqui.
- **Conferir as assinaturas e parar.** A cadeia do servidor que assina por outros é o exemplo: olhe o
  `basicConstraints` de cada emissor.
- **Comparar o nome com o `CN`.** Ele é um texto para pessoas. Os nomes de um servidor estão no `subjectAltName`.
- **Uma estrela que cobre demais.** `*.party.test` é `cake.party.test`, e não é `party.test` nem `big.cake.party.test`.
- **Pular uma extensão crítica desconhecida.** Um verificador que pula funciona em todo teste com certificados bons.
- **Desligar a verificação porque ela reclama.** A conexão fica cifrada para quem quer que responda. Dê ao programa
  a raiz de que ele precisa, só para aquela conexão.
- **Guardar a chave no repositório.** Uma chave que foi publicada uma vez é pública para sempre, mesmo que o próximo
  commit a tire.

## Para conferir

1. Com $n = 3233$ e $e = 17$, 2133 é uma assinatura de uma mensagem com o resumo 1055?
   ($`2133^{17} \bmod 3233 = 1054`$: não.)
2. Ache outro nome com o mesmo resumo de `party.test` no exemplo resolvido. Por que o SHA-256 não tem esse problema
   na prática?
3. A cozinha perde a chave. Quem tem de fazer o quê, e quais certificados param de funcionar?
4. Tire a conferência do `basicConstraints` de `check_authority` e rode os testes. Quais deles percebem?
5. Quem poderia ler o pedido da formiga se um ladrão tivesse a chave da raiz, e não a do servidor?

## Referências

Onde e quando cada item foi conferido está nas [referências de segurança](../../docs/references/security.md).

- COOPER, D. et al. Internet X.509 Public Key Infrastructure Certificate and Certificate Revocation List (CRL) Profile.
  RFC 5280, 2008. A seção 4 para os campos, a 5 para as listas, e a 6 para a verificação de um caminho.
- MORIARTY, K. (ed.) et al. PKCS #1: RSA Cryptography Specifications Version 2.2. RFC 8017, 2016. A seção 8.2 para
  este tipo de assinatura, e a 9.2 para o bloco.
- SAINT-ANDRE, P.; SALZ, R. Service Identity in TLS. RFC 9525, 2023. A seção 6 para a comparação de nomes.
- PAAR, C.; PELZL, J. Understanding Cryptography: A Textbook for Students and Practitioners. 1. ed. Springer, 2010.
  O capítulo 10, para assinaturas digitais.
