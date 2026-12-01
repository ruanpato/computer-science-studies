"""Linear regression three ways, from scratch with NumPy, compared with scikit-learn.

- closed_form: least squares by the normal equations (Cholesky) and by QR, and Ridge in closed form, with the
  routines of mathematics-for-computing/linear-algebra;
- descent: batch, mini-batch and stochastic gradient descent, with a learning-rate schedule, for least
  squares and Ridge;
- lasso: Lasso by cyclic coordinate descent, with the duality gap, and its path;
- gradient_check: the gradient against central finite differences;
- data: the datasets, the split and the feature scalers;
- experiments: the comparison with scikit-learn, the paths, feature scaling and batch timing;
- cli, demo and plots: the terminal interface and the charts.

Other works import the solvers from here, with this folder and mathematics-for-computing/linear-algebra on
the path, for example `from regression import normal_equation, ridge, lasso, descend`.
"""

from regression.closed_form import LinearModel, normal_equation, ridge, ridge_path
from regression.descent import Schedule, descend, loss_and_gradient
from regression.lasso import alpha_max, lasso, lasso_path

__all__ = [
    "LinearModel",
    "Schedule",
    "alpha_max",
    "descend",
    "lasso",
    "lasso_path",
    "loss_and_gradient",
    "normal_equation",
    "ridge",
    "ridge_path",
]
