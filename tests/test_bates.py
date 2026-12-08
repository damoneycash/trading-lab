"""Bates = Heston x Merton jumps. Needs the Heston module."""

import numpy as np
import pytest

from tradinglab.pricing import heston
from tradinglab.pricing.bates import JumpParams, bates_call, bates_mc, bates_put, merton_call

S, T, r, q = 100.0, 1.0, 0.02, 0.0
STRIKES = np.array([80.0, 100.0, 120.0])
JUMPS = JumpParams(lam=0.5, mu_j=-0.10, sigma_j=0.15)
PARAMS = heston.HestonParams(v0=0.04, kappa=1.5, theta=0.04, xi=0.5, rho=-0.7)


def test_no_jumps_is_heston():
    no_jumps = JumpParams(lam=0.0, mu_j=-0.1, sigma_j=0.15)
    assert bates_call(S, STRIKES, T, r, PARAMS, no_jumps) == pytest.approx(
        heston.heston_call(S, STRIKES, T, r, PARAMS), abs=1e-8
    )


def test_constant_variance_is_merton():
    # xi -> 0 and v0 = theta: the variance stays put and Bates collapses to Merton (1976).
    flat = heston.HestonParams(v0=0.04, kappa=1.5, theta=0.04, xi=1e-4, rho=0.0)
    assert bates_call(S, STRIKES, T, r, flat, JUMPS) == pytest.approx(
        merton_call(S, STRIKES, T, r, 0.2, JUMPS), abs=1e-5
    )


def test_put_call_parity():
    c = bates_call(S, STRIKES, T, r, PARAMS, JUMPS, q)
    p = bates_put(S, STRIKES, T, r, PARAMS, JUMPS, q)
    assert c - p == pytest.approx(S * np.exp(-q * T) - STRIKES * np.exp(-r * T), abs=1e-8)


def test_matches_monte_carlo():
    price, se = bates_mc(S, 100.0, T, r, PARAMS, JUMPS, n_steps=200, n_paths=200_000, seed=7)
    assert bates_call(S, 100.0, T, r, PARAMS, JUMPS) == pytest.approx(price, abs=4 * se + 0.02)
