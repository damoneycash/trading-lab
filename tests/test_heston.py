import numpy as np
import pytest

from tradinglab.pricing import HestonParams, bs_price, heston_call, heston_mc, heston_put
from tradinglab.pricing.heston import heston_cf

S, T, r, q = 100.0, 1.0, 0.03, 0.01
STRIKES = np.array([80.0, 90.0, 100.0, 110.0, 120.0])
PARAMS = HestonParams(v0=0.04, kappa=2.0, theta=0.04, xi=0.5, rho=-0.7)


def test_reference_values():
    # Values quoted in notebooks/02_heston.ipynb for these parameters.
    expected = [22.9575, 14.9420, 8.2528, 3.5351, 1.0958]
    assert heston_call(S, STRIKES, T, r, PARAMS, q) == pytest.approx(expected, abs=1e-4)


def test_characteristic_function_sanity():
    assert heston_cf(0.0, S, T, r, q, PARAMS) == pytest.approx(1.0)
    assert heston_cf(-1j, S, T, r, q, PARAMS) == pytest.approx(S * np.exp((r - q) * T))  # martingale


def test_put_call_parity():
    c = heston_call(S, STRIKES, T, r, PARAMS, q)
    p = heston_put(S, STRIKES, T, r, PARAMS, q)
    assert c - p == pytest.approx(S * np.exp(-q * T) - STRIKES * np.exp(-r * T), abs=1e-8)


def test_feller():
    assert HestonParams(0.04, 2.0, 0.04, 0.3, -0.7).feller
    assert not PARAMS.feller


def test_vanishing_vol_of_vol_is_black_scholes():
    flat = HestonParams(v0=0.04, kappa=2.0, theta=0.04, xi=1e-4, rho=0.0)
    assert heston_call(S, STRIKES, T, r, flat, q) == pytest.approx(
        bs_price(S, STRIKES, T, r, 0.2, q), abs=1e-4
    )


def test_matches_monte_carlo():
    price, se = heston_mc(S, 100.0, T, r, PARAMS, q, n_steps=200, n_paths=200_000, seed=11)
    assert heston_call(S, 100.0, T, r, PARAMS, q) == pytest.approx(price, abs=4 * se + 0.03)
