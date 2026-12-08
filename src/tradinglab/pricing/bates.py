"""Bates (1996) model: Heston stochastic volatility plus Merton log-normal jumps.

    dS_t / S_{t-} = (r - q - lambda * kbar) dt + sqrt(v_t) dW^S_t + (J - 1) dN_t
    dv_t          = kappa (theta - v_t) dt + xi sqrt(v_t) dW^v_t

N is a Poisson process with intensity ``lam`` and ln J ~ N(mu_j, sigma_j^2), so
kbar = E[J - 1] = exp(mu_j + sigma_j^2 / 2) - 1. The drift correction keeps the
discounted stock a martingale. Jumps are independent of the diffusion, so the
characteristic function factorises: phi_Bates = phi_Heston * phi_jumps.

Jumps fatten the short-dated wings of the smile, which a pure diffusion such as
Heston struggles to produce (think of gap risk around earnings, or power price spikes).
"""

from __future__ import annotations

from dataclasses import dataclass

from . import heston as _heston

__all__ = ["JumpParams", "bates_call", "bates_cf", "bates_mc", "bates_put", "jump_log_cf", "merton_call"]


@dataclass(frozen=True)
class JumpParams:
    """Merton jump parameters: intensity (jumps per year), mean and std of log jump size."""

    lam: float
    mu_j: float
    sigma_j: float

    @property
    def kbar(self) -> float:
        raise NotImplementedError("TODO")


def jump_log_cf(u, T: float, j: JumpParams):
    """log of the characteristic function of the compensated compound Poisson part."""
    raise NotImplementedError("TODO")


def bates_cf(u, S: float, T: float, r: float, q: float, p: _heston.HestonParams, j: JumpParams):
    """Characteristic function of ln S_T under Bates."""
    raise NotImplementedError("TODO")


def bates_call(S: float, K, T: float, r: float, p: _heston.HestonParams, j: JumpParams, q: float = 0.0):
    """European call under Bates, by Fourier inversion."""
    raise NotImplementedError("TODO")


def bates_put(S: float, K, T: float, r: float, p: _heston.HestonParams, j: JumpParams, q: float = 0.0):
    """European put under Bates (put-call parity)."""
    raise NotImplementedError("TODO")


def bates_mc(
    S, K, T, r, p: _heston.HestonParams, j: JumpParams, q=0.0, n_steps=252, n_paths=100000, seed=None
):
    """Monte Carlo European call under Bates. Returns (price, standard error).

    The diffusion is simulated with the drift shifted by -lambda * kbar; the jump
    part is added at maturity since, being independent, only its total matters.
    """
    raise NotImplementedError("TODO")


def merton_call(S, K, T, r, sigma, j: JumpParams, q=0.0, n_terms=60):
    """Merton (1976) jump-diffusion call as a Poisson-weighted sum of Black-Scholes prices.

    Used to check Bates in the limit of constant variance (xi -> 0, v0 = theta = sigma^2).
    """
    raise NotImplementedError("TODO")
