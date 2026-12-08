import numpy as np
import pytest

from tradinglab.pricing import OUSpotModel, daily_call_strip, swing_dp, swing_lsmc

DAYS = 60
TIMES = np.arange(1, DAYS + 1) / 365
FORWARDS = 40 + 5 * np.sin(2 * np.pi * 12 * TIMES)  # seasonal gas forward curve, EUR/MWh
MODEL = OUSpotModel(TIMES, FORWARDS, a=20.0, sigma=1.5)
STRIKE, R = 40.0, 0.03


def test_full_rights_is_strip_of_calls():
    strip = daily_call_strip(MODEL, STRIKE, r=R).sum()
    assert swing_dp(MODEL, STRIKE, DAYS, r=R) == pytest.approx(strip, rel=3e-3)
    lsmc = swing_lsmc(MODEL, STRIKE, DAYS, r=R, n_paths=20_000, seed=1)
    assert lsmc.price == pytest.approx(strip, abs=4 * lsmc.std_error)


def test_take_or_pay_on_every_day_is_a_forward_strip():
    forward_strip = (np.exp(-R * TIMES) * (FORWARDS - STRIKE)).sum()
    assert swing_dp(MODEL, STRIKE, DAYS, min_rights=DAYS, r=R) == pytest.approx(forward_strip, abs=0.5)


def test_value_increases_with_rights_and_decreases_with_take_or_pay():
    values = [swing_dp(MODEL, STRIKE, n, r=R) for n in (1, 5, 20, DAYS)]
    assert np.all(np.diff(values) > 0)
    assert swing_dp(MODEL, STRIKE, 20, min_rights=15, r=R) < swing_dp(MODEL, STRIKE, 20, r=R)


def test_single_right_beats_best_european():
    best_european = daily_call_strip(MODEL, STRIKE, r=R).max()
    assert swing_dp(MODEL, STRIKE, 1, r=R) > best_european


@pytest.mark.parametrize("n_rights, min_rights", [(1, 0), (10, 0), (20, 15)])
def test_lsmc_agrees_with_grid(n_rights, min_rights):
    dp = swing_dp(MODEL, STRIKE, n_rights, min_rights, r=R)
    res = swing_lsmc(MODEL, STRIKE, n_rights, min_rights, r=R, n_paths=30_000, seed=2)
    # LSMC out-of-sample is a lower bound: allow ~1% of suboptimality plus noise.
    assert res.price <= dp + 4 * res.std_error
    assert res.price >= dp * 0.99 - 4 * res.std_error
    assert min_rights <= res.mean_exercises <= n_rights


def test_rejects_inconsistent_rights():
    with pytest.raises(ValueError):
        swing_dp(MODEL, STRIKE, n_rights=5, min_rights=6)
