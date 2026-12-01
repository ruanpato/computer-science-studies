"""Text classification with bag-of-words and TF-IDF features, multinomial Naive Bayes and logistic regression.

- text: tokens, n-grams and the mark on negated words;
- features: the bag of words and TF-IDF as sparse matrices;
- models: the classifier, with the models of self-study/machine-learning/logistic-and-naive-bayes or of
  scikit-learn;
- data: the UCI Sentiment Labelled Sentences and the sample reviews;
- evaluate: the held-out split, cross-validation, the baseline and the comparisons;
- explain and errors: the weights of the terms and the analysis of the mistakes;
- cli and demo: the terminal interface.

OpenBLAS, which NumPy calls for dot products, starts one thread per processor by default; in a container on
a machine with many processors one dot product of a vector of 17,000 numbers took 21 ms instead of 0.005
ms. One thread is set here, before NumPy is imported, unless the variable is already set.
"""

import os

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
