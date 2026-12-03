"""Offline speech recognition of Portuguese, with the word error rate that compares the recognisers.

wer            the edit-distance alignment and the word error rate
numbers_pt     numbers spelled out in Portuguese
normalise      the text normalisation applied before comparing
audio          any WAV file as mono, 16 kHz and 16 bits
data           the models and the recordings in data/
recognisers    Vosk and Whisper behind one interface
evaluate       the comparison: running, scoring and the intervals of the rates
report         the comparison as tables
cli, demo      the terminal interface and the scripted session
"""
