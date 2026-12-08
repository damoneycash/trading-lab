import numpy as np
import pytest

from tradinglab.pricing import bs_price, call_from_cf, merton_call, put_from_cf
from tradinglab.pricing.bates import JumpParams, jump_log_cf

S, T, r, q, SIGMA = 100.0, 0.5, 0.03, 0.01, 0.3
STRIKES = np.array([70.0, 90.0, 100.0, 110.0, 140.0])


def bs_cf(u):
    mu = np.log(S) + (r - q - 0.5 * SIGMA**2) * T
    return np.exp(1j * u * mu - 0.5 * u**2 * SIGMA**2 * T)


def test_fourier_reproduces_black_scholes():
    assert call_from_cf(bs_cf, S, STRIKES, T, r, q) == pytest.approx(
        bs_price(S, STRIKES, T, r, SIGMA, q), abs=1e-8
    )
    assert put_from_cf(bs_cf, S, STRIKES, T, r, q) == pytest.approx(
        bs_price(S, STRIKES, T, r, SIGMA, q, option="put"), abs=1e-8
    )


def test_fourier_reproduces_merton_series():
    j = JumpParams(lam=1.0, mu_j=-0.05, sigma_j=0.2)

    def cf(u):
        return bs_cf(u) * np.exp(jump_log_cf(u, T, j))

    assert call_from_cf(cf, S, STRIKES, T, r, q) == pytest.approx(
        merton_call(S, STRIKES, T, r, SIGMA, j, q), abs=1e-7
    )
