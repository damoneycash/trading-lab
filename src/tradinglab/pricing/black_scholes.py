"""Black-Scholes-Merton and Black-76 pricing, Greeks and implied volatility.

All functions are vectorised with NumPy: any argument may be a scalar or an array,
and the usual broadcasting rules apply.

Conventions
-----------
S      spot price
F      forward / futures price
K      strike
T      time to maturity in years
r      continuously compounded risk-free rate
q      continuous dividend yield (or convenience yield / foreign rate)
sigma  annualised volatility
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

__all__ = ["Greeks", "black76_price", "bs_greeks", "bs_price", "implied_vol"]


def bs_price(S, K, T, r, sigma, q=0.0, option: str = "call"):
    """Black-Scholes-Merton price of a European call or put.

    C = S e^{-qT} N(d1) - K e^{-rT} N(d2)
    P = K e^{-rT} N(-d2) - S e^{-qT} N(-d1)
    """
    raise NotImplementedError("TODO")


def black76_price(F, K, T, r, sigma, option: str = "call"):
    """Black (1976) price of a European option on a forward or futures contract.

    This is the market standard for options on energy futures (power, gas, oil).
    """
    raise NotImplementedError("TODO")


@dataclass(frozen=True)
class Greeks:
    """Black-Scholes sensitivities. Vega and rho are per unit change (1.00 = 100 vol points)."""

    price: np.ndarray
    delta: np.ndarray
    gamma: np.ndarray
    vega: np.ndarray
    theta: np.ndarray
    rho: np.ndarray


def bs_greeks(S, K, T, r, sigma, q=0.0, option: str = "call") -> Greeks:
    """Closed-form Black-Scholes-Merton Greeks (theta is per year)."""
    raise NotImplementedError("TODO")


def implied_vol(price, S, K, T, r, q=0.0, option: str = "call", lo=1e-06, hi=5.0):
    """Black-Scholes implied volatility by Brent root finding (scalar or array input)."""
    raise NotImplementedError("TODO")
