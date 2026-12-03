"""Portuguese speech synthesis offline: a formant synthesiser from scratch, and four tools compared on one set.

phones         Portuguese spelling to phones, by rules
formants       Bip-Bop, the synthesiser: a source and five resonances
data           the voices in data/ and the sentences
engines        Bip-Bop, Piper, the model of Coqui and pyttsx3 behind one interface
check          whether a file holds speech at all
batch          the sentences by one tool, as WAV files; the scripts of scripts/ use it
compare        the files of all the tools: check, speed and what the recognisers understand
report         the comparison as tables
listening      the blind listening protocol
pictures       the spectrograms of the same sentence by each voice
cli, demo      the terminal interface and the scripted session
"""
