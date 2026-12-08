import numpy as np
import pytest

from tradinglab.pricing import (
    GasPlant,
    OUSpotModel,
    black76_price,
    daily_call_strip,
    gas_plant_mc,
    gas_plant_value,
    kirk_spread_call,
)

TIMES = np.arange(1, 91) / 365
POWER = OUSpotModel(TIMES, 95 + 10 * np.cos(2 * np.pi * TIMES), a=40.0, sigma=4.0)
GAS = OUSpotModel(TIMES, 35 + 3 * np.cos(2 * np.pi * TIMES), a=15.0, sigma=1.2)
PLANT = GasPlant()


def test_daily_strip_is_sum_of_black76():
    m = OUSpotModel(TIMES, np.full(TIMES.size, 50.0), a=0.0, sigma=0.5)  # a = 0: plain Black-76
    expected = black76_price(50.0, 55.0, TIMES, 0.02, 0.5)
    assert daily_call_strip(m, 55.0, r=0.02) == pytest.approx(expected, rel=1e-12)


def test_kirk_is_margrabe_with_zero_strike():
    F1, F2, v1, v2, rho = 100.0, 90.0, 0.09, 0.04, 0.5
    cov = rho * np.sqrt(v1 * v2)
    s = np.sqrt(v1 + v2 - 2 * cov)
    margrabe = black76_price(F1 / F2, 1.0, 1.0, 0.0, s) * F2
    assert kirk_spread_call(F1, F2, 0.0, v1, v2, cov) == pytest.approx(margrabe, rel=1e-12)


def test_plant_value_matches_monte_carlo():
    kirk = gas_plant_value(PLANT, POWER, GAS, rho=0.6, r=0.03)
    mc, se = gas_plant_mc(PLANT, POWER, GAS, rho=0.6, r=0.03, n_paths=40_000, seed=3)
    assert kirk.total == pytest.approx(mc, abs=4 * se + 2e-3 * mc)


def test_value_at_least_intrinsic_and_falls_with_correlation():
    low = gas_plant_value(PLANT, POWER, GAS, rho=0.2)
    high = gas_plant_value(PLANT, POWER, GAS, rho=0.9)
    assert low.total >= low.intrinsic >= 0
    assert np.all(low.daily_value >= low.daily_intrinsic - 1e-9)
    assert high.extrinsic < low.extrinsic
    assert high.intrinsic == pytest.approx(low.intrinsic)


def test_zero_vol_plant_is_intrinsic():
    p0 = OUSpotModel(TIMES, POWER.forwards, a=40.0, sigma=0.0)
    g0 = OUSpotModel(TIMES, GAS.forwards, a=15.0, sigma=0.0)
    v = gas_plant_value(PLANT, p0, g0, rho=0.5)
    assert v.extrinsic == pytest.approx(0.0, abs=1e-6)
