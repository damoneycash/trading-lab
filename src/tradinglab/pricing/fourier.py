"""Generic European option pricing from a characteristic function (Gil-Pelaez inversion).

Any model whose characteristic function of the log price is known in closed form
(Black-Scholes, Heston, Bates, Merton, variance gamma...) can be priced with the
same routine. Models only have to provide ``phi(u) = E[exp(i u ln S_T)]``.
"""

from __future__ import annotations

from collections.abc import Callable

import numpy as np
from scipy.integrate import quad

CharFn = Callable[[np.ndarray], np.ndarray]
__all__ = ["CharFn", "call_from_cf", "put_from_cf"]


def call_from_cf(phi: CharFn, S: float, K, T: float, r: float, q: float = 0.0, u_max: float = np.inf):
    """European call price from the characteristic function of ln S_T.

    Uses the single-integral form of the Gil-Pelaez / Heston (1993) formula:

        C = 1/2 (S e^{-qT} - K e^{-rT})
            + e^{-rT}/pi * int_0^inf Re[ e^{-iu ln K} (phi(u - i) - K phi(u)) / (iu) ] du

    which combines the two probabilities P1 and P2 of the textbook formula into one
    integral (fewer function calls, and the integrand is smooth at u = 0).
    """
    K_arr = np.atleast_1d(np.asarray(K, dtype=float))
    df = np.exp(-r * T)
    prices = np.empty_like(K_arr)
    for j, k in enumerate(K_arr):

        def integrand(u, k=k):
            val = np.exp(-1j * u * np.log(k)) * (phi(u - 1j) - k * phi(u)) / (1j * u)
            return val.real

        integral, _ = quad(integrand, 1e-10, u_max, limit=500)
        prices[j] = 0.5 * (S * np.exp(-q * T) - k * df) + df * integral / np.pi
    return prices[0] if np.ndim(K) == 0 else prices


def put_from_cf(phi: CharFn, S: float, K, T: float, r: float, q: float = 0.0):
    """European put by put-call parity: P = C - S e^{-qT} + K e^{-rT}."""
    call = call_from_cf(phi, S, K, T, r, q)
    return call - S * np.exp(-q * T) + np.asarray(K, dtype=float) * np.exp(-r * T)
