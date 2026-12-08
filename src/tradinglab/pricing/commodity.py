"""Mean-reverting spot model for energy commodities, fitted to a forward curve.

One-factor Schwartz-type model: the log spot is the log forward plus an
Ornstein-Uhlenbeck deviation,

    ln S_t = ln F(0, t) + X_t - 1/2 Var(X_t),     dX_t = -a X_t dt + sigma dW_t,  X_0 = 0,

so E[S_t] = F(0, t): the model reprices today's forward curve by construction
(seasonality and contango or backwardation all live in F), while ``a`` and
``sigma`` describe how fast shocks die out and how big they are. Power and gas
spot prices revert quickly (half-lives of days to weeks), hence a in the tens.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

__all__ = ["OUSpotModel", "ou_covariance", "ou_variance", "simulate_ou"]


def ou_variance(a: float, sigma: float, t):
    """Var(X_t) for an OU process started at 0: sigma^2 (1 - e^{-2at}) / (2a)."""
    raise NotImplementedError("TODO")


def ou_covariance(a1: float, s1: float, a2: float, s2: float, rho: float, t):
    """Cov(X1_t, X2_t) for two OU processes driven by correlated Brownian motions."""
    raise NotImplementedError("TODO")


@dataclass(frozen=True)
class OUSpotModel:
    """Spot model calibrated to a forward curve.

    times    delivery times in years (one per delivery day)
    forwards F(0, t) for each delivery time
    a        mean-reversion speed (per year)
    sigma    volatility of the OU factor (per sqrt(year))
    """

    times: np.ndarray
    forwards: np.ndarray
    a: float
    sigma: float

    def __post_init__(self):
        object.__setattr__(self, "times", np.asarray(self.times, dtype=float))
        object.__setattr__(self, "forwards", np.asarray(self.forwards, dtype=float))
        if self.times.shape != self.forwards.shape:
            raise ValueError("times and forwards must have the same shape")

    @property
    def var(self) -> np.ndarray:
        """Var(X_t) at each delivery time."""
        raise NotImplementedError("TODO")

    def spot(self, x, idx=None):
        """Map OU factor values x to spot prices (at all dates, or at date index idx)."""
        raise NotImplementedError("TODO")

    def simulate(self, n_paths: int, seed=None, antithetic: bool = True) -> np.ndarray:
        """Simulate the OU factor at each delivery time, shape (n_paths, n_dates)."""
        raise NotImplementedError("TODO")


def simulate_ou(a, sigma, times, n_paths, seed=None, antithetic=True, normals=None):
    """Exact simulation of an OU process started at 0 on an increasing time grid."""
    raise NotImplementedError("TODO")
