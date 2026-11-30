"""Iterative Fibonacci: reads an integer n and prints the first n numbers of the sequence"""

sequence = [0, 1]

count = int(input())

while len(sequence) < count:
    sequence.append(sequence[len(sequence) - 1] + sequence[len(sequence) - 2])

for i in range(0, count):
    print(sequence[i], end=" ")
