"""k-means, principal component analysis and mixtures of Gaussians from scratch, compared with scikit-learn.

- kmeans: Lloyd's two steps, the k-means++ start and restarts;
- selection: the elbow, the silhouette, and the agreement of a grouping with a known one;
- svd: the singular value decomposition by Jacobi rotations;
- pca: the principal components, through the covariance matrix and through the SVD;
- mixture: the E and the M steps, the fit that follows the log-likelihood, and the BIC;
- markov: a mixture read as a hidden Markov model, with the forward-backward algorithm of that work;
- data: lost socks, bees and fog, made from seeds, and the digits of the classifiers work;
- reference: the comparison with scikit-learn;
- experiments: the starts of k-means, the number of groups, and the digits without their labels;
- siblings: the path to the neighbouring works;
- draw, cli, demo and plots: the pictures made of letters, the terminal interface and the charts.

Other works import the models from here, for example `from clusters import GaussianMixture`.
"""

from clusters.kmeans import KMeans
from clusters.mixture import GaussianMixture
from clusters.pca import PCA

__all__ = ["PCA", "GaussianMixture", "KMeans"]
