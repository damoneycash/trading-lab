import numpy as np
import pytest

from tradinglab.pricing import black76_price, bs_greeks, bs_price, implied_vol

S, K, T, r, q, SIGMA = 100.0, 95.0, 0.75, 0.03, 0.01, 0.25


def test_reference_value():
    # Hull, Options Futures and Other Derivatives, Example 15.6: S=42, K=40, T=0.5, r=10%, vol=20%
    assert bs_price(42, 40, 0.5, 0.10, 0.20) == pytest.approx(4.76, abs=5e-3)
    assert bs_price(42, 40, 0.5, 0.10, 0.20, option="put") == pytest.approx(0.81, abs=5e-3)


def test_put_call_parity():
    c = bs_price(S, K, T, r, SIGMA, q)
    p = bs_price(S, K, T, r, SIGMA, q, option="put")
    assert c - p == pytest.approx(S * np.exp(-q * T) - K * np.exp(-r * T), abs=1e-12)


def test_black76_matches_bsm_on_forward():
    F = S * np.exp((r - q) * T)
    assert black76_price(F, K, T, r, SIGMA) == pytest.approx(bs_price(S, K, T, r, SIGMA, q), abs=1e-12)


def test_zero_vol_gives_discounted_intrinsic():
    assert bs_price(S, K, T, r, 0.0, q) == pytest.approx(S * np.exp(-q * T) - K * np.exp(-r * T))


def test_vectorised():
    strikes = np.linspace(60, 140, 9)
    prices = bs_price(S, strikes, T, r, SIGMA, q)
    assert prices.shape == strikes.shape
    assert np.all(np.diff(prices) < 0)  # calls decrease in strike


@pytest.mark.parametrize("option", ["call", "put"])
def test_greeks_match_finite_differences(option):
    g = bs_greeks(S, K, T, r, SIGMA, q, option)
    h = 1e-4

    def f(**kw):
        args = {"S": S, "K": K, "T": T, "r": r, "sigma": SIGMA, "q": q} | kw
        return bs_price(option=option, **args)

    assert g.delta == pytest.approx((f(S=S + h) - f(S=S - h)) / (2 * h), rel=1e-6)
    assert g.gamma == pytest.approx((f(S=S + h) - 2 * f() + f(S=S - h)) / h**2, rel=1e-4)
    assert g.vega == pytest.approx((f(sigma=SIGMA + h) - f(sigma=SIGMA - h)) / (2 * h), rel=1e-6)
    assert g.rho == pytest.approx((f(r=r + h) - f(r=r - h)) / (2 * h), rel=1e-6)
    assert g.theta == pytest.approx(-(f(T=T + h) - f(T=T - h)) / (2 * h), rel=1e-6)


def test_implied_vol_round_trip():
    vols = np.array([0.05, 0.2, 0.8])
    prices = bs_price(S, K, T, r, vols, q)
    assert implied_vol(prices, S, K, T, r, q) == pytest.approx(vols, abs=1e-8)


def test_implied_vol_out_of_bounds_is_nan():
    assert np.isnan(implied_vol(S * 2, S, K, T, r, q))
