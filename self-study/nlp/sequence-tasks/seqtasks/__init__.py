"""Three tasks with known answers for the small transformer of self-study/nlp/transformer.

- tasks: the examples of copying, reversing and adding, made from a seed, with a part kept for the tests;
- models: the transformer with and without positions, and a recurrent network; the training and the accuracy;
- maps: where each head looks, beside the positions that decide the answer, and the model without one head;
- runs, cli, demo: files and the terminal interface.
"""

from seqtasks import siblings  # noqa: F401  (puts the transformer on the path)
