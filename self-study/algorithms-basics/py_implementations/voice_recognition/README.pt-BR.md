[English](README.md) · **Português**

# Comandos de voz para o divisor de tropas

O plano de uma interface de voz para o [divisor de tropas](../../../troop-splitter/README.pt-BR.md): o usuário
pergunta em voz alta quantas tropas um comandante tem, e o programa responde em voz alta. Esta pasta guarda
só o plano; o código que foi escrito para ele se perdeu e não está neste repositório. Os
[estudos de fala](../../../speech/README.pt-BR.md#como-este-estudo-começou) contam o que veio antes e depois dele.

| | |
|---|---|
| Área | [Estudo por conta própria](../../../README.pt-BR.md) |
| Linguagem e ferramentas | Python; o plano cita as bibliotecas abaixo |
| Roda em | nada a rodar |

## O que pede

Dividir $n$ tipos de tropa, cada um em $m$ níveis, entre $o$ comandantes de um jogo de estratégia, e deixar
o usuário ouvir o resultado.

- dividir as tropas por uma de várias regras, escolhida pelo usuário;
- ouvir uma pergunta como "quantos arqueiros de nível 1 o primeiro comandante tem" e reconhecê-la;
- responder em voz alta com o número, para um tipo de tropa ou para o total de um comandante.

O plano cita o SpeechRecognition e o PyAudio para ouvir, e o gTTS, o pyttsx3 e o playsound para falar.

## Como rodar

Não há nada a rodar: a pasta não tem código nem `work.toml`. A divisão em si está no
[divisor de tropas](../../../troop-splitter/README.pt-BR.md), que lê o número de comandantes do teclado.

## Conceitos

A regra de divisão que existe, quociente e resto, está explicada em
[subconjuntos, sequências e partilhas](../../../notes/subsets-sequences-and-shares.pt-BR.md#partilhar-pela-divisão-inteira).

## Limitações

- O código da interface de voz se perdeu: não há aqui o reconhecimento, a fala nem a escolha da regra de divisão.
