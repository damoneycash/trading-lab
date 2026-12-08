"""Strips of daily options, and a gas-fired power plant valued as a strip of daily spark-spread calls.

Tolling / spark-spread view of a gas plant
------------------------------------------
A combined-cycle gas turbine (CCGT) with capacity ``capacity_mw`` and heat rate
``heat_rate`` (MWh of gas burnt per MWh of power) earns, on delivery day d,

    capacity_mw * hours * max(P_d - heat_rate * G_d - carbon_cost - vom, 0)

because the operator only runs the plant when power sells for more than the
cost of the gas, the CO2 allowances and the variable O&M. Ignoring start-up
costs, ramp rates and minimum run times, the plant is therefore a strip of daily
call options on the clean spark spread. Its value splits into

* intrinsic value: the spread payoff on today's forward curves (what you lock in
  by hedging forward now), and
* extrinsic (time) value: the extra optionality from being able to switch the
  plant on and off as prices move. It grows with volatility and falls with the
  power-gas correlation.

Each daily spread option is priced with Kirk's (1995) approximation, using the
total variances and covariance implied by two correlated mean-reverting spot
models. A Monte Carlo engine on the same model checks the approximation.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .commodity import OUSpotModel

__all__ = [
    "GasPlant",
    "PlantValuation",
    "daily_call_strip",
    "gas_plant_mc",
    "gas_plant_value",
    "kirk_spread_call",
]


def daily_call_strip(model: OUSpotModel, strike: float, volume: float = 1.0, r: float = 0.0):
    """Value of one call per delivery day on the spot price (Black-76 on each day).

    Under the OU spot model, S_t is log-normal with mean F(0, t) and log-variance
    Var(X_t), so each daily call is a Black-76 call with total variance Var(X_t).
    Returns the per-day values (sum them for the strip).
    """
    raise NotImplementedError("TODO")


def kirk_spread_call(F1, F2, K, var1, var2, cov12, df=1.0):
    """Kirk's approximation for a call on F1 - F2 - K, written with total (co)variances.

    The sum F2 + K is treated as log-normal with volatility scaled by w = F2 / (F2 + K):

        s^2 = var1 - 2 w cov12 + w^2 var2
        C   = df * [F1 N(d1) - (F2 + K) N(d2)],  d1 = (ln(F1 / (F2 + K)) + s^2 / 2) / s

    It is exact (Margrabe's formula) when K = 0 and very accurate for the
    moderate strikes of spark and dark spreads.
    """
    raise NotImplementedError("TODO")


@dataclass(frozen=True)
class GasPlant:
    """Physical and cost characteristics of a gas-fired plant.

    capacity_mw    installed capacity (MW)
    heat_rate      MWh of gas per MWh of power (about 1.8-2.0 for a modern CCGT,
                   i.e. 50-55% efficiency)
    vom            variable operation and maintenance cost (EUR/MWh of power)
    carbon_price   CO2 allowance forward price (EUR/t), treated as deterministic
    emission_rate  tonnes of CO2 per MWh of power (about 0.35-0.40 for a CCGT)
    hours          running hours per delivery day
    """

    capacity_mw: float = 400.0
    heat_rate: float = 1.9
    vom: float = 3.0
    carbon_price: float = 70.0
    emission_rate: float = 0.37
    hours: float = 24.0

    @property
    def fixed_cost(self) -> float:
        """Cost per MWh of power that does not depend on the gas price."""
        raise NotImplementedError("TODO")

    @property
    def daily_mwh(self) -> float:
        raise NotImplementedError("TODO")


@dataclass(frozen=True)
class PlantValuation:
    """Per-day results of the gas plant valuation (EUR)."""

    daily_value: np.ndarray
    daily_intrinsic: np.ndarray

    @property
    def total(self) -> float:
        raise NotImplementedError("TODO")

    @property
    def intrinsic(self) -> float:
        raise NotImplementedError("TODO")

    @property
    def extrinsic(self) -> float:
        raise NotImplementedError("TODO")


def gas_plant_value(plant: GasPlant, power: OUSpotModel, gas: OUSpotModel, rho: float, r: float = 0.0):
    """Value a gas plant as a strip of daily clean-spark-spread calls (Kirk's formula).

    ``power`` and ``gas`` must share the same delivery times. ``rho`` is the
    correlation between the power and gas spot shocks.
    """
    raise NotImplementedError("TODO")


def gas_plant_mc(
    plant: GasPlant,
    power: OUSpotModel,
    gas: OUSpotModel,
    rho: float,
    r: float = 0.0,
    n_paths: int = 50000,
    seed=None,
):
    """Monte Carlo value of the plant on the same two-factor model. Returns (value, std error)."""
    raise NotImplementedError("TODO")
