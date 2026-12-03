**English** · [Português](README.pt-BR.md)

# Voice commands for the troop splitter

The plan of a voice interface for the [troop splitter](../../../troop-splitter/README.md): the user asks
aloud how many troops a commander has, and the program answers aloud. This folder holds only the plan;
the code that was written for it was lost and is not in this repository. The
[speech studies](../../../speech/README.md#how-this-study-began) tell what came before and after it.

| | |
|---|---|
| Area | [Self-study](../../../README.md) |
| Language and tools | Python; the plan names the libraries below |
| Runs in | nothing to run |

## What it asks

Share $n$ kinds of troops, each at $m$ levels, among $o$ commanders of a strategy game, and let the user
hear the result.

- split the troops by one of several rules, chosen by the user;
- listen to a question such as "how many level 1 archers does the first commander have" and recognise it;
- answer it aloud with the number, for one kind of troop or for the total of a commander.

The plan names SpeechRecognition and PyAudio to listen, and gTTS, pyttsx3 and playsound to speak.

## How to run

There is nothing to run: the folder has no code and no `work.toml`. The splitting itself is in the
[troop splitter](../../../troop-splitter/README.md), which reads the number of commanders from the keyboard.

## Concepts

The splitting rule that exists, quotient and remainder, is explained in
[subsets, sequences and fair shares](../../../notes/subsets-sequences-and-shares.md#sharing-by-integer-division).

## Limitations

- The code of the voice interface was lost: there is no recognition, no speech and no choice of splitting rule here.
