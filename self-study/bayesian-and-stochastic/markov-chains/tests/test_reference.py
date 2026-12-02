"""The comparison with SciPy on the same data: eigenvectors for the stationary distribution and PageRank, and
scipy.stats for the distributions and the tests of the Poisson process.

SciPy has no function named PageRank. The reference is its definition: the left eigenvector of eigenvalue 1 of the
whole matrix, from LAPACK (scipy.linalg.eig), and for a larger graph from ARPACK (scipy.sparse.linalg.eigs), which
only multiplies by a sparse matrix.
"""

import math
import unittest

import numpy as np

try:
    from scipy import linalg, sparse, stats
    from scipy.sparse.linalg import LinearOperator, eigs
except ImportError:
    raise unittest.SkipTest(
        "SciPy is not installed; the container image has it"
    ) from None

from test_chain import random_chain
from test_pagerank import random_graph

from markov import poisson
from markov.chain import chain_names, classes, load_chain
from markov.pagerank import graph_names, load_graph, make_graph, pagerank, surfer
from markov.stationary import by_linear_solve


def leading_eigenvector(matrix: np.ndarray) -> np.ndarray:
    values, left = linalg.eig(matrix, left=True, right=False)
    vector = left[:, np.argmin(np.abs(values - 1))].real
    return vector / vector.sum()


class Eigenvectors(unittest.TestCase):
    def test_the_stationary_distribution_is_the_left_eigenvector(self) -> None:
        """The chains of the folder and 200 random ones, when they have one closed class, to 1e-10."""
        rng = np.random.default_rng(13)
        chains = [load_chain(name) for name in chain_names()]
        chains += [random_chain(rng) for _ in range(200)]
        compared = 0
        for chain in chains:
            if sum(closed for _, closed in classes(chain.transition)) == 1:
                compared += 1
                pi = by_linear_solve(chain.transition)
                reference = leading_eigenvector(chain.transition)
                np.testing.assert_allclose(pi, reference, atol=1e-10)
        self.assertGreater(compared, 100)

    def test_pagerank_on_small_graphs(self) -> None:
        """The two graphs of the folder and 200 random ones, with four damping factors, to 1e-10."""
        rng = np.random.default_rng(14)
        graphs = [load_graph(name) for name in graph_names()]
        graphs += [random_graph(rng) for _ in range(200)]
        for graph in graphs:
            for damping in (0.3, 0.5, 0.85, 0.95):
                reference = leading_eigenvector(surfer(graph, damping).transition)
                scores = pagerank(graph, damping, tolerance=1e-13).scores
                np.testing.assert_allclose(scores, reference, atol=1e-10)

    def test_pagerank_on_a_larger_graph(self) -> None:
        """3,000 pages whose links prefer the first ones, 5% of them without links: ARPACK never sees the whole matrix,
        and neither does the iteration."""
        rng = np.random.default_rng(15)
        n = 3000
        links = []
        for page in range(n):
            count = 0 if rng.random() < 0.05 else rng.integers(1, 20)
            targets = (n * rng.random(count) ** 3).astype(int)
            links.append((str(page), [str(t) for t in targets]))
        graph = make_graph(links)
        moves = sparse.csr_array(
            (1 / graph.out_links[graph.sources], (graph.sources, graph.targets)),
            shape=(n, n),
        )
        dangling = graph.out_links == 0

        def step(x: np.ndarray) -> np.ndarray:
            x = np.ravel(x)
            lost = 0.85 * x[dangling].sum() + 0.15 * x.sum()
            return 0.85 * (moves.T @ x) + lost / n

        operator = LinearOperator((n, n), matvec=step, dtype=float)
        values, vectors = eigs(operator, k=1, v0=np.ones(n), tol=1e-13)
        self.assertAlmostEqual(abs(values[0]), 1.0, places=10)
        vector = vectors[:, 0].real
        scores = pagerank(graph, tolerance=1e-14).scores
        np.testing.assert_allclose(scores, vector / vector.sum(), atol=1e-11)


class Statistics(unittest.TestCase):
    def test_the_distributions(self) -> None:
        k = np.arange(121)
        for mean in (0.3, 4.0, 60.0):
            reference = stats.poisson.pmf(k, mean)
            np.testing.assert_allclose(poisson.poisson_pmf(mean, 120), reference)
        gaps = np.linspace(0, 5, 50)
        reference = stats.expon.cdf(gaps, scale=1 / 2.5)
        np.testing.assert_allclose(poisson.exponential_cdf(2.5, gaps), reference)

    def test_the_kolmogorov_smirnov_test(self) -> None:
        rng = np.random.default_rng(16)
        for size in (5, 100, 3000):
            gaps = rng.exponential(0.25, size)
            ours = poisson.ks_distance(poisson.exponential_cdf(4.0, np.sort(gaps)))
            reference = stats.kstest(gaps, "expon", args=(0, 0.25), method="asymp")
            self.assertAlmostEqual(ours, reference.statistic, places=12)
        for x in (0.1, 0.19, 0.2, 0.5, 1.0, 1.6, 3.0):
            reference = stats.kstwobign.sf(x)
            self.assertAlmostEqual(poisson.ks_p_value(x / 10, 100), reference, places=9)

    def test_the_chi_square_test(self) -> None:
        rng = np.random.default_rng(17)
        seen, expected = poisson.grouped(np.bincount(rng.poisson(4.0, 500)), 4.0)
        reference = stats.chisquare(seen, expected)
        value = poisson.chi_square(seen, expected)
        self.assertAlmostEqual(value, reference.statistic, places=10)
        tail = poisson.chi_square_tail(value, len(seen) - 1)
        self.assertAlmostEqual(tail, reference.pvalue, places=12)
        for freedom in (1, 2, 3, 10, 31):
            for value in (0.01, 1.0, 9.0, 60.0):
                tail = poisson.chi_square_tail(value, freedom)
                reference = stats.chi2.sf(value, freedom)
                self.assertTrue(math.isclose(tail, reference, rel_tol=1e-10))


if __name__ == "__main__":
    unittest.main()
