"""Randomised algorithms, each one with an experiment that checks what its analysis promises.

- quicksort: the sort with a pivot chosen at random, its number of comparisons, and how far its mean may go;
- miller_rabin: the primality test, its liars, and primes drawn from an interval;
- rsa: keys of the size that security/rsa/rsa.c reads, made with those primes;
- bloom: the Bloom filter, its hash functions and its formulas;
- reservoir: a uniform sample of a stream whose length nobody knows;
- laws: exact laws that need arrays, with NumPy;
- exhaustive: every outcome of a small randomised run, with its probability, and no chance at all;
- chance: tolerances that are computed from the probability of rejecting a right program;
- report, cli, demo and plots: the terminal interface and the charts.

The algorithms use the standard library only. The exact laws need NumPy.
"""
