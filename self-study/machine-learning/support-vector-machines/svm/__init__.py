"""Support vector machines from scratch with NumPy, compared with scikit-learn.

- objective: the primal, the dual, the subgradient, the best intercept, and the certificate of a solution;
- linear: the linear machine by subgradient descent on the hinge loss;
- kernels: the linear, the polynomial and the RBF kernel, and the map behind the polynomial one;
- smo: the dual by sequential minimal optimisation;
- machine: the machine with a kernel;
- data: the geese and the tomatoes of Vila Sossego, and the public datasets of the classifiers work;
- reference: the comparison with scikit-learn, with the problem each of its classes solves;
- experiments: the knobs C and gamma, the kernels side by side and the nested validation;
- page: the road as an HTML page with sliders;
- siblings: the path to the neighbouring works;
- cli, demo, draw and plots: the terminal interface and the charts.

Other works import the models from here, for example `from svm import KernelSVM`.
"""

from svm.kernels import Kernel
from svm.linear import LinearSVM
from svm.machine import KernelSVM
from svm.objective import certificate

__all__ = ["Kernel", "KernelSVM", "LinearSVM", "certificate"]
