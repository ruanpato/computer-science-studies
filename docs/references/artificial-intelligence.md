# Artificial intelligence: references

The books come from the bibliography of the course on artificial intelligence. Each ISBN-13 was found in
the record named under "Checked", for the edition given, and its check digit was computed again. Where a
record gives another year than the bibliography, the table says so.

## Books

| Key | Reference | ISBN-13 | Checked | Used for |
|---|---|---|---|---|
| `coppin2010` | COPPIN, B. Inteligência artificial. LTC, 2010. | 978-85-216-1729-7 | 2026-11-30, [Google Books](https://books.google.com.br/books/about/Intelig%C3%AAncia_Artificial.html?id=Z3UURQAACAAJ) (LTC, 2010, 664 pages, this ISBN; no edition given) | neurons, perceptrons, multilayer networks and backpropagation: [neural networks](../../artificial-intelligence/notes/neural-networks.md) |
| `luger2008` | LUGER, G. F. Artificial intelligence: structures and strategies for complex problem solving. 6. ed. Addison-Wesley, 2008. | 978-0-321-54589-3 | 2026-11-30, [Pearson](https://www.pearson.com/store/isbn-redirect/9780321545893?pgm=true) (6th edition, published by Pearson on 26 February 2008, © 2009, this ISBN) | connectionist learning, the perceptron and backpropagation: [neural networks](../../artificial-intelligence/notes/neural-networks.md) |
| `russell2010` | RUSSELL, S.; NORVIG, P. Artificial intelligence: a modern approach. 3. ed. Prentice Hall, 2010. | 978-0-13-604259-4 | 2026-11-30, [InformIT](https://informit.com/store/artificial-intelligence-a-modern-approach-9780136042594) (3rd edition, Pearson, published 1 December 2009, © 2010, this ISBN); the bibliography gives 2009 | neural networks, gradient descent and backpropagation: [neural networks](../../artificial-intelligence/notes/neural-networks.md) |

## Papers

| Key | Reference | DOI | Checked | Used for |
|---|---|---|---|---|
| `rumelhart1986` | RUMELHART, D. E.; HINTON, G. E.; WILLIAMS, R. J. Learning representations by back-propagating errors. Nature, 323(6088), 533-536, 1986. | 10.1038/323533a0 | 2026-11-30, [NASA ADS](https://ui.adsabs.harvard.edu/abs/1986Natur.323..533R/abstract) (Nature 323, 533-536, 1986, this DOI) | backpropagation in networks with hidden units: [neural networks](../../artificial-intelligence/notes/neural-networks.md) |

## Standards, manuals and documentation

| Key | Reference | URL and version | Checked | Used for |
|---|---|---|---|---|
| `sklearn-mlp` | scikit-learn developers. MLPClassifier and "Neural network models (supervised)". | <https://scikit-learn.org/stable/modules/generated/sklearn.neural_network.MLPClassifier.html> and <https://scikit-learn.org/stable/modules/neural_networks_supervised.html>, version 1.9.1 (the stable documentation on that date) | 2026-11-30 | the 'sgd' solver, momentum, `coefs_`, `intercepts_` and `loss_curve_`, and the cross-entropy loss: the comparison of [neural-networks](../../artificial-intelligence/neural-networks/README.md) |

## Datasets

Datasets are listed in [`docs/datasets.md`](../datasets.md), with licence and checksum. The works of this
area use invented data that their code draws from a fixed seed, and the 8x8 digits installed with scikit-learn,
so none is fetched.

## Not verified yet

- BITTENCOURT, G. Inteligência Artificial: ferramentas e teorias. 3. ed. Florianópolis: Editora da UFSC, 2006.
