# Pricing models: the maths

Notation: $S_t$ spot, $F(0,t)$ forward for delivery at $t$, $K$ strike, $T$ maturity, $r$ risk-free rate, $q$ dividend or convenience yield, $N$ the standard normal CDF. All prices are under the risk-neutral measure.

---

## 1. Black-Scholes-Merton

The spot follows a geometric Brownian motion

$$dS_t = (r-q)\,S_t\,dt + \sigma S_t\,dW_t ,$$

so $\ln S_T$ is normal and the European call is

$$C = S e^{-qT} N(d_1) - K e^{-rT} N(d_2), \qquad d_{1,2} = \frac{\ln(S/K) + (r-q \pm \tfrac12 \sigma^2)T}{\sigma\sqrt T}.$$

Put-call parity: $C - P = S e^{-qT} - K e^{-rT}$.

**Black-76.** For options on futures (the standard for power and gas), replace $S e^{(r-q)T}$ by the futures price $F$:

$$C = e^{-rT}\big[F N(d_1) - K N(d_2)\big], \qquad d_{1,2} = \frac{\ln(F/K) \pm \tfrac12 \sigma^2 T}{\sigma\sqrt T}.$$

**Greeks** (call):

$$\Delta = e^{-qT}N(d_1), \quad \Gamma = \frac{e^{-qT} n(d_1)}{S\sigma\sqrt T}, \quad \mathcal V = S e^{-qT} n(d_1)\sqrt T, \quad \rho = K T e^{-rT} N(d_2),$$

$$\Theta = -\frac{S e^{-qT} n(d_1)\,\sigma}{2\sqrt T} - rKe^{-rT}N(d_2) + qSe^{-qT}N(d_1).$$

**Implied volatility** solves $C_{BS}(\sigma) = C_{\text{market}}$; $C_{BS}$ is increasing in $\sigma$, so Brent's method on $[10^{-6}, 5]$ always converges when the price is within no-arbitrage bounds.

---

## 2. Fourier pricing from a characteristic function

If $\varphi(u) = \mathbb E\big[e^{iu \ln S_T}\big]$ is known, the Gil-Pelaez inversion gives

$$C = S e^{-qT} P_1 - K e^{-rT} P_2, \qquad P_j = \frac12 + \frac1\pi \int_0^\infty \operatorname{Re}\!\left[\frac{e^{-iu\ln K} f_j(u)}{iu}\right] du,$$

with $f_2(u) = \varphi(u)$ and $f_1(u) = \varphi(u-i)/\varphi(-i)$, where $\varphi(-i) = \mathbb E[S_T] = S e^{(r-q)T}$. The code merges both terms into one integral:

$$C = \tfrac12\big(Se^{-qT} - Ke^{-rT}\big) + \frac{e^{-rT}}{\pi}\int_0^\infty \operatorname{Re}\!\left[\frac{e^{-iu\ln K}\big(\varphi(u-i) - K\varphi(u)\big)}{iu}\right] du .$$

Any model with a closed-form $\varphi$ plugs into the same routine.

---

## 3. Heston (1993)

Full derivations: **[heston_model.pdf](heston_model.pdf)** (LaTeX source: [heston_model.tex](heston_model.tex)). Worked example: [notebook 02](../notebooks/02_heston.ipynb).

$$dS_t=(r-q)S_t\,dt+\sqrt{v_t}\,S_t\,dW^{(1)}_t,\qquad dv_t=\kappa(\theta-v_t)\,dt+\xi\sqrt{v_t}\,dW^{(2)}_t,\qquad d\langle W^{(1)},W^{(2)}\rangle_t=\rho\,dt.$$

The model is affine, so $\ln\varphi_T(u) = \ln \mathbb E\big[e^{iu\ln(S_T/S_0)}\big] = C(T) + D(T)\,v_0$ with, in the "little Heston trap" form (Albrecher et al., 2007),

$$b=\kappa-\rho\xi iu,\quad d=\sqrt{b^2+\xi^2(u^2+iu)},\quad g=\frac{b-d}{b+d},\quad D=\frac{b-d}{\xi^2}\,\frac{1-e^{-dT}}{1-g\,e^{-dT}},$$

$$C=(r-q)\,iuT+\frac{\kappa\theta}{\xi^2}\Big[(b-d)T-2\ln\frac{1-g\,e^{-dT}}{1-g}\Big].$$

Calls are priced with the Fourier routine of section 2. The Monte Carlo check uses a full-truncation Euler scheme (Lord et al., 2010). The Feller condition $2\kappa\theta\ge\xi^2$ keeps the variance away from zero.

---

## 4. Bates (1996): Heston plus jumps

$$\frac{dS_t}{S_{t^-}} = (r - q - \lambda \bar k)\,dt + \sqrt{v_t}\,dW^S_t + (J-1)\,dN_t ,$$

with Heston variance $v_t$, a Poisson process $N_t$ of intensity $\lambda$, log-normal jump sizes $\ln J \sim \mathcal N(\mu_J, \delta^2)$, and $\bar k = \mathbb E[J-1] = e^{\mu_J + \delta^2/2} - 1$ so that the discounted price is a martingale.

Jumps are independent of the diffusion, so the characteristic function factorises:

$$\varphi_{\text{Bates}}(u) = \varphi_{\text{Heston}}(u)\cdot \exp\!\Big(\lambda T\big(e^{iu\mu_J - \frac12 u^2\delta^2} - 1\big) - iu\,\lambda \bar k T\Big).$$

**Checks.** $\lambda = 0$ gives Heston back. With constant variance ($\xi \to 0$, $v_0 = \theta = \sigma^2$) Bates becomes Merton (1976), a Poisson mixture of Black-Scholes prices:

$$C_{\text{Merton}} = \sum_{n\ge 0} e^{-\lambda' T}\frac{(\lambda' T)^n}{n!}\, C_{BS}(S, K, T, r_n, \sigma_n),$$

$$\lambda' = \lambda(1+\bar k), \qquad \sigma_n^2 = \sigma^2 + \frac{n\delta^2}{T}, \qquad r_n = r - \lambda \bar k + \frac{n \ln(1+\bar k)}{T}.$$

---

## 5. Mean-reverting spot model for energy

Power and gas spot prices revert quickly to a seasonal level. The code uses a one-factor Schwartz-type model fitted exactly to today's forward curve:

$$\ln S_t = \ln F(0,t) + X_t - \tfrac12 \operatorname{Var}(X_t), \qquad dX_t = -aX_t\,dt + \sigma\,dW_t, \qquad X_0 = 0,$$

$$\operatorname{Var}(X_t) = \frac{\sigma^2}{2a}\big(1 - e^{-2at}\big), \qquad \mathbb E[S_t] = F(0,t).$$

Seasonality and the term structure live in $F(0,t)$; $a$ sets the half-life of shocks ($\ln 2 / a$) and $\sigma$ their size. For two correlated factors (power and gas),

$$\operatorname{Cov}(X^P_t, X^G_t) = \frac{\rho\,\sigma_P\sigma_G}{a_P + a_G}\big(1 - e^{-(a_P+a_G)t}\big).$$

The OU factor is simulated exactly: $X_{t+\Delta} = X_t e^{-a\Delta} + \sqrt{\operatorname{Var}(X_\Delta)}\,Z$.

---

## 6. Strip of daily calls

Under this model each daily spot $S_{t_d}$ is log-normal with mean $F(0,t_d)$ and log-variance $\operatorname{Var}(X_{t_d})$, so each daily call is a Black-76 call with total variance $\operatorname{Var}(X_{t_d})$:

$$V_{\text{strip}} = \sum_{d=1}^{N} e^{-rt_d}\Big[F_d\,N(d_1^{(d)}) - K\,N(d_2^{(d)})\Big], \qquad d_{1,2}^{(d)} = \frac{\ln(F_d/K) \pm \frac12 \operatorname{Var}(X_{t_d})}{\sqrt{\operatorname{Var}(X_{t_d})}}.$$

---

## 7. Gas-fired power plant as a strip of spark-spread calls

A plant with capacity $\text{Cap}$ (MW), heat rate $HR$ (MWh of gas per MWh of power), emission factor $EF$ (tCO2/MWh), carbon price $c$ and variable cost $\text{VOM}$ runs on day $d$ only if the clean spark spread is positive:

$$\text{payoff}_d = \text{Cap}\cdot h \cdot \max\big(P_d - HR\cdot G_d - k,\ 0\big), \qquad k = c \cdot EF + \text{VOM}.$$

Ignoring start-up costs and ramp constraints, the plant is a strip of daily spread calls. Each one is priced with **Kirk's approximation**, which treats $HR\,G_d + k$ as log-normal:

$$C_d \approx e^{-rt_d}\Big[F^P_d N(d_1) - (HR\,F^G_d + k) N(d_2)\Big], \qquad d_{1,2} = \frac{\ln\!\big(F^P_d / (HR\,F^G_d + k)\big) \pm \frac12 s^2}{s},$$

$$s^2 = v_P - 2w\,c_{PG} + w^2 v_G, \qquad w = \frac{HR\,F^G_d}{HR\,F^G_d + k},$$

where $v_P$, $v_G$, $c_{PG}$ are the total variances and covariance of section 5 at $t_d$. With $k = 0$ this is exactly Margrabe's exchange option formula.

**Intrinsic vs extrinsic.** Intrinsic value $\sum_d e^{-rt_d}\,\text{Cap}\cdot h\cdot\max(F^P_d - HR\,F^G_d - k, 0)$ can be locked in today with forward hedges. The rest is the value of switching the plant on and off as prices move: it rises with volatility and falls as power and gas become more correlated.

---

## 8. Swing options

$N$ delivery days, $n$ rights of volume $q$ at strike $K$, at most one per day, at least $m$ in total (take-or-pay). With $k$ rights used before day $t$ and $X_t = x$, the discounted value $V_t(x,k)$ solves

$$V_t(x,k) = \max\Big(\mathbb E_t\big[V_{t+1}(X_{t+1},k)\big],\ \ e^{-rt}q\,(S_t - K) + \mathbb E_t\big[V_{t+1}(X_{t+1},k+1)\big]\Big),$$

where waiting is not allowed when $m - k \ge N - t + 1$ (all remaining days are needed to meet the floor), exercising is not allowed when $k = n$, and $V_{N+1} \equiv 0$.

**Grid dynamic programming.** $V_t(\cdot,k)$ lives on a grid of $X$; the conditional expectation uses the exact Gaussian transition of the OU factor, integrated with Gauss-Hermite quadrature and linear interpolation:

$$\mathbb E\big[f(X_{t+\Delta}) \mid X_t = x\big] \approx \sum_j w_j\, f\big(x e^{-a\Delta} + \sqrt{\operatorname{Var}(X_\Delta)}\, z_j\big).$$

**Least-Squares Monte Carlo** (Longstaff-Schwartz, extended to multiple exercise by Meinshausen-Hambly). On training paths, backward in time and for each $k$, regress the realised future cash flows on a polynomial basis of $X_t$ to estimate the continuation value $\hat C_t(x,k)$, and exercise when

$$e^{-rt}q\,(S_t - K) + \hat C_t(x,k+1) > \hat C_t(x,k).$$

The frozen policy is then run on independent paths, which gives an unbiased estimate of a feasible strategy, hence a lower bound for the true value. LSMC scales to multi-factor models where grids become impractical.

**Checks.** With $n = N$ and $m = 0$ the swing is the strip of daily calls (section 6). With $m = n = N$ it is a strip of forwards, $\sum_d e^{-rt_d}q\,(F_d - K)$. The value increases with $n$ and decreases with $m$.
