"""Heston (1993) stochastic volatility model.

    dS_t = (r - q) S_t dt + sqrt(v_t) S_t dW^S_t
    dv_t = kappa (theta - v_t) dt + xi sqrt(v_t) dW^v_t,     d<W^S, W^v>_t = rho dt

Closed-form characteristic function ("little Heston trap" formulation of
Albrecher et al., 2007, which avoids the branch-cut discontinuity of the original
formula for long maturities) plus a Monte Carlo engine used as an independent check.

The maths is worked through in notebooks/02_heston.ipynb and docs/heston_model.pdf.
bates.py builds on heston_log_cf and heston_paths.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .fourier import call_from_cf

__all__ = [
    "HestonParams",
    "heston_call",
    "heston_cf",
    "heston_log_cf",
    "heston_mc",
    "heston_paths",
    "heston_put",
]


@dataclass(frozen=True)
class HestonParams:
    """Heston parameters.

    v0     initial variance
    kappa  speed of mean reversion of the variance
    theta  long-run variance
    xi     volatility of variance ("vol of vol")
    rho    correlation between spot and variance shocks
    """

    v0: float
    kappa: float
    theta: float
    xi: float
    rho: float

    @property
    def feller(self) -> bool:
        """True when 2 kappa theta >= xi^2, i.e. the variance cannot reach zero."""
        return 2 * self.kappa * self.theta >= self.xi**2


def heston_log_cf(u, T: float, r: float, q: float, p: HestonParams):
    """log of E[exp(iu (ln S_T - ln S_0))] under Heston."""
    u = np.asarray(u, dtype=complex)
    b = p.kappa - p.rho * p.xi * 1j * u
    d = np.sqrt(b**2 + p.xi**2 * (u**2 + 1j * u))
    g = (b - d) / (b + d)
    e = np.exp(-d * T)
    D = ((b - d) / p.xi**2) * ((1 - e) / (1 - g * e))
    C = (r - q) * 1j * u * T + (p.kappa * p.theta / p.xi**2) * (
        (b - d) * T - 2 * np.log((1 - g * e) / (1 - g))
    )
    return C + D * p.v0


def heston_cf(u, S: float, T: float, r: float, q: float, p: HestonParams):
    """Characteristic function of ln S_T: E[exp(iu ln S_T)]."""
    u = np.asarray(u, dtype=complex)
    return np.exp(1j * u * np.log(S) + heston_log_cf(u, T, r, q, p))


def heston_call(S: float, K, T: float, r: float, p: HestonParams, q: float = 0.0):
    """European call under Heston, by Fourier inversion of the characteristic function."""

    def phi(u):
        return heston_cf(u, S, T, r, q, p)

    return call_from_cf(phi, S, K, T, r, q)


def heston_put(S: float, K, T: float, r: float, p: HestonParams, q: float = 0.0):
    """European put under Heston (put-call parity)."""
    call = heston_call(S, K, T, r, p, q)
    return call - S * np.exp(-q * T) + np.asarray(K, dtype=float) * np.exp(-r * T)


def heston_paths(S, T, r, p: HestonParams, q=0.0, n_steps=252, n_paths=100000, seed=None):
    """Simulate ln S_T with a full-truncation Euler scheme (Lord et al., 2010).

    Returns a 1-D array of terminal log prices, one per path.
    """
    rng = np.random.default_rng(seed)
    dt = T / n_steps
    x = np.full(n_paths, np.log(S))
    v = np.full(n_paths, p.v0)
    for _ in range(n_steps):
        z1 = rng.standard_normal(n_paths)
        z_perp = rng.standard_normal(n_paths)
        z2 = p.rho * z1 + np.sqrt(1 - p.rho**2) * z_perp
        vp = np.maximum(v, 0.0)
        x = x + (r - q - 0.5 * vp) * dt + np.sqrt(vp * dt) * z1
        v = v + p.kappa * (p.theta - vp) * dt + p.xi * np.sqrt(vp * dt) * z2
    return x


def heston_mc(S, K, T, r, p: HestonParams, q=0.0, n_steps=252, n_paths=100000, seed=None):
    """Monte Carlo European call under Heston. Returns (price, standard error)."""
    log_s = heston_paths(S, T, r, p, q, n_steps, n_paths, seed)
    S_T = np.exp(log_s)
    K_arr = np.atleast_1d(np.asarray(K, dtype=float))
    payoff = np.exp(-r * T) * np.maximum(S_T[:, None] - K_arr, 0.0)
    price = payoff.mean(axis=0)
    stderr = payoff.std(axis=0) / np.sqrt(n_paths)
    return (price[0], stderr[0]) if np.ndim(K) == 0 else (price, stderr)
