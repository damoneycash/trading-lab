# trading-lab

[![tests](https://github.com/damoneycash/trading-lab/actions/workflows/tests.yml/badge.svg)](https://github.com/damoneycash/trading-lab/actions/workflows/tests.yml)
![python](https://img.shields.io/badge/python-3.10%2B-blue)
![license](https://img.shields.io/badge/license-MIT-green)

Pricing, energy and machine-learning tools for trading, across classic asset classes and **energy markets** (power, gas, carbon).

Every model is written from scratch in NumPy / SciPy, documented with its maths, and **tested against an independent method** (closed form vs Fourier vs Monte Carlo vs dynamic programming), so each number can be trusted.

> **Status: work in progress.** The architecture, interfaces, maths and tests are in place; the pricers are being implemented one by one. `pytest -rs` lists what is left: a test whose function is not written yet is reported as skipped.

## Pricing library

| Module | What it prices | Method | Cross-checked against | Status |
| --- | --- | --- | --- | --- |
| [`black_scholes`](src/tradinglab/pricing/black_scholes.py) | European options, Greeks, implied vol, Black-76 on futures | Closed form, Brent root finding | Textbook values, put-call parity, finite differences | To do |
| [`fourier`](src/tradinglab/pricing/fourier.py) | Any model with a known characteristic function | Gil-Pelaez inversion | Black-Scholes and Merton closed forms | Done |
| [`heston`](src/tradinglab/pricing/heston.py) | European options under stochastic volatility | Characteristic function + Fourier, Monte Carlo | Reference values, Monte Carlo, Black-Scholes limit ([note](docs/heston_model.pdf), [notebook](notebooks/02_heston.ipynb)) | Done |
| [`bates`](src/tradinglab/pricing/bates.py) | Heston + Merton jumps (Bates 1996) | Characteristic function + Fourier | Heston (no jumps), Merton series (flat vol), Monte Carlo | To do |
| [`commodity`](src/tradinglab/pricing/commodity.py) | Mean-reverting spot model fitted to a forward curve | Exact Ornstein-Uhlenbeck simulation | Forward curve repricing | To do |
| [`daily_strip`](src/tradinglab/pricing/daily_strip.py) | Strips of daily options; a **gas-fired plant** as daily spark-spread calls | Black-76 per day, Kirk's approximation | Margrabe (zero strike), two-factor Monte Carlo | To do |
| [`swing`](src/tradinglab/pricing/swing.py) | Gas swing contracts with take-or-pay | Grid dynamic programming, Least-Squares Monte Carlo | Strip of calls, forward strip, DP vs LSMC | To do |

The maths behind each model is in **[docs/pricing.md](docs/pricing.md)**, with a full write-up of Heston in **[docs/heston_model.pdf](docs/heston_model.pdf)**.

## Market analysis toolkit

[`market-analysis/`](market-analysis/) holds Excel/VBA and Python dashboards used for discretionary macro trading: Black-Scholes-Merton scenario sheet, central-bank rate-hike probabilities, COT positioning, cross-country macro comparison and an FX flow network (`Flows.py`). Some sheets connect to LSEG Workspace.

## Suggested order

1. `black_scholes`: the building block everything else is checked against.
2. `fourier` and `heston` (done), then `bates`: one generic inversion routine, then models that only provide a characteristic function.
3. `commodity`: the energy spot model used by the last two.
4. `daily_strip`: a strip of daily calls, then the gas plant as a strip of spread calls.
5. `swing`: dynamic programming first (the benchmark), then LSMC.

Each step has its notebook in [`notebooks/`](notebooks/) (maths and plots to produce) and its tests in [`tests/`](tests/).

## Quick start

```bash
git clone https://github.com/damoneycash/trading-lab.git
cd trading-lab
pip install -e ".[dev]"
pytest
```

```bash
pytest -rs        # what passes, and what is still to implement
```

## Repository layout

```
trading-lab/
├── src/tradinglab/
│   ├── pricing/          # option pricing: vanilla, stochastic vol, jumps, energy structures
│   ├── data/             # (planned) API clients: weather, power, gas, positioning, macro
│   ├── energy/           # (planned) forecasting, storage, fundamentals
│   └── plotting.py       # shared chart style
├── market-analysis/      # Excel/VBA + Python macro dashboards: rates, COT, FX flows, BSM
├── notebooks/            # worked examples with plots
├── tests/                # pytest suite = specification, run on every push by GitHub Actions
└── docs/                 # maths write-up and figures
```

Coming next in this repo: energy price forecasting, storage valuation, volatility surfaces, and ML signal research.

## References

- F. Black, M. Scholes (1973), *The Pricing of Options and Corporate Liabilities*.
- S. Heston (1993), *A Closed-Form Solution for Options with Stochastic Volatility*.
- D. Bates (1996), *Jumps and Stochastic Volatility: Exchange Rate Processes Implicit in Deutsche Mark Options*.
- H. Albrecher, P. Mayer, W. Schoutens, J. Tistaert (2007), *The Little Heston Trap*.
- E. Kirk (1995), *Correlation in the Energy Markets*.
- F. Longstaff, E. Schwartz (2001), *Valuing American Options by Simulation: A Simple Least-Squares Approach*.
- N. Meinshausen, B. Hambly (2004), *Monte Carlo Methods for the Valuation of Multiple-Exercise Options*.
- E. Schwartz (1997), *The Stochastic Behavior of Commodity Prices*.
