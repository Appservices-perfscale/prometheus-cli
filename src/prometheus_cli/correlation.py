import math

import numpy as np


def _t_cdf(t: float, df: int) -> float:
    """Approximate Student's t-distribution CDF using regularized incomplete beta."""
    if df <= 0:
        return 0.5
    x = df / (df + t * t)
    a = df / 2.0
    b = 0.5
    if t >= 0:
        return 1.0 - 0.5 * _regularized_beta(x, a, b)
    return 0.5 * _regularized_beta(x, a, b)


def _regularized_beta(x: float, a: float, b: float, max_iter: int = 200) -> float:
    """Regularized incomplete beta function via continued fraction (Lentz)."""
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0

    ln_beta = math.lgamma(a) + math.lgamma(b) - math.lgamma(a + b)
    front = math.exp(a * math.log(x) + b * math.log(1.0 - x) - ln_beta) / a

    f = 1.0
    c = 1.0
    d = 1.0 - (a + b) * x / (a + 1.0)
    if abs(d) < 1e-30:
        d = 1e-30
    d = 1.0 / d
    f = d

    for m in range(1, max_iter + 1):
        m2 = 2 * m

        num = m * (b - m) * x / ((a + m2 - 1) * (a + m2))
        d = 1.0 + num * d
        if abs(d) < 1e-30:
            d = 1e-30
        c = 1.0 + num / c
        if abs(c) < 1e-30:
            c = 1e-30
        d = 1.0 / d
        f *= d * c

        num = -(a + m) * (a + b + m) * x / ((a + m2) * (a + m2 + 1))
        d = 1.0 + num * d
        if abs(d) < 1e-30:
            d = 1e-30
        c = 1.0 + num / c
        if abs(c) < 1e-30:
            c = 1e-30
        d = 1.0 / d
        delta = d * c
        f *= delta

        if abs(delta - 1.0) < 1e-10:
            break

    return front * f


def pearson(x: list[float], y: list[float]) -> tuple[float, float]:
    n = len(x)
    if n < 3:
        raise ValueError("need at least 3 data points for Pearson correlation")

    ax = np.array(x)
    ay = np.array(y)

    mx = ax.mean()
    my = ay.mean()
    dx = ax - mx
    dy = ay - my

    sx = float(np.sqrt((dx * dx).sum()))
    sy = float(np.sqrt((dy * dy).sum()))

    if sx == 0.0 or sy == 0.0:
        return 0.0, 1.0

    r = float((dx * dy).sum() / (sx * sy))
    r = max(-1.0, min(1.0, r))

    if abs(r) >= 1.0:
        return r, 0.0

    t_stat = r * math.sqrt((n - 2) / (1.0 - r * r))
    p_value = 2.0 * (1.0 - _t_cdf(abs(t_stat), n - 2))
    p_value = max(0.0, min(1.0, p_value))

    return r, p_value


def cross_correlate(
    x: list[float],
    y: list[float],
    max_lag: int,
) -> tuple[int, float]:
    best_lag = 0
    best_r: float | None = None

    for lag in range(-max_lag, max_lag + 1):
        if lag < 0:
            xs = x[: len(x) + lag]
            ys = y[-lag:]
        elif lag > 0:
            xs = x[lag:]
            ys = y[: len(y) - lag]
        else:
            xs = list(x)
            ys = list(y)

        min_len = min(len(xs), len(ys))
        if min_len < 3:
            continue

        xs = xs[:min_len]
        ys = ys[:min_len]

        try:
            r, _ = pearson(list(xs), list(ys))
        except ValueError:
            continue

        if best_r is None or abs(r) > abs(best_r):
            best_r = r
            best_lag = lag

    if best_r is None:
        return 0, 0.0

    return best_lag, best_r
