"""Swing option valuation: dynamic programming on a grid, and Least-Squares Monte Carlo.

A swing contract (very common in gas supply) gives the holder ``n_rights`` rights
to buy ``volume`` units at the fixed price ``strike`` on any of the N delivery
days, at most one right per day, with a take-or-pay floor of ``min_rights``
exercises over the life of the deal. Each exercise on day t pays

    volume * (S_t - strike)

and, unlike a strip of calls, using a right today means one less tomorrow: the
holder must compare today's payoff with the option value of keeping the right.
This makes the swing a multiple-exercise American-style option, priced by
backward induction on the pair (time, rights used).

Two engines are provided:

* ``swing_dp``: backward induction on a grid of the OU factor, with conditional
  expectations computed by Gauss-Hermite quadrature. Deterministic and accurate
  for this one-factor model; used as the benchmark.
* ``swing_lsmc``: Longstaff-Schwartz regression Monte Carlo (Meinshausen and
  Hambly, 2004). It estimates the exercise policy on training paths and then
  prices it on fresh, independent paths, which gives an unbiased estimate of a
  feasible policy, i.e. a lower bound for the true value. LSMC extends to
  multi-factor models where grids become impractical.

Both engines use the ``OUSpotModel`` of ``tradinglab.pricing.commodity``.
"""

from __future__ import annotations

from dataclasses import dataclass

from .commodity import OUSpotModel

__all__ = ["SwingResult", "swing_dp", "swing_lsmc"]


def swing_dp(
    model: OUSpotModel,
    strike: float,
    n_rights: int,
    min_rights: int = 0,
    volume: float = 1.0,
    r: float = 0.0,
    n_grid: int = 301,
    n_quad: int = 32,
    width: float = 6.0,
) -> float:
    """Swing value by backward induction on a grid of the OU factor."""
    raise NotImplementedError("TODO")


@dataclass(frozen=True)
class SwingResult:
    price: float
    std_error: float
    in_sample: float
    mean_exercises: float


def swing_lsmc(
    model: OUSpotModel,
    strike: float,
    n_rights: int,
    min_rights: int = 0,
    volume: float = 1.0,
    r: float = 0.0,
    n_paths: int = 20000,
    degree: int = 3,
    seed=None,
) -> SwingResult:
    """Swing value by Longstaff-Schwartz regression Monte Carlo."""
    raise NotImplementedError("TODO")
