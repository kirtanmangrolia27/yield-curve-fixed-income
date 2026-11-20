"""Fixed-rate bond analytics: price off a curve, YTM, duration, convexity, DV01, key-rate durations."""
import numpy as np
from scipy.optimize import brentq


def cashflows(maturity, coupon, freq=2, face=100.0):
    n = int(round(maturity * freq))
    t = np.arange(1, n + 1) / freq
    cf = np.full(n, face * coupon / freq); cf[-1] += face
    return t, cf


def price_from_curve(curve, maturity, coupon, freq=2):
    t, cf = cashflows(maturity, coupon, freq)
    return float((cf * curve.df(t)).sum())


def price_from_yield(y, maturity, coupon, freq=2):
    t, cf = cashflows(maturity, coupon, freq)
    return float((cf / (1 + y / freq) ** (t * freq)).sum())


def ytm(price, maturity, coupon, freq=2):
    return brentq(lambda y: price_from_yield(y, maturity, coupon, freq) - price, -0.05, 1.0)


def risk(y, maturity, coupon, freq=2):
    t, cf = cashflows(maturity, coupon, freq)
    disc = (1 + y / freq) ** (t * freq)
    p = (cf / disc).sum()
    mac = (t * cf / disc).sum() / p
    mod = mac / (1 + y / freq)
    conv = (cf * t * (t + 1 / freq) / disc).sum() / (p * (1 + y / freq) ** 2)
    return {"price": p, "macaulay": mac, "modified": mod, "convexity": conv, "dv01": mod * p / 10_000}


def key_rate_durations(curve, maturity, coupon, keys=(0.5, 2, 5, 10, 20, 30), bp=1.0):
    """Bump the zero curve by 1bp with a triangular shape around each key tenor; sum of KRDs ≈ effective duration."""
    p0 = price_from_curve(curve, maturity, coupon)
    keys = list(keys); out = {}
    for i, k in enumerate(keys):
        lo = keys[i - 1] if i > 0 else 0.0
        hi = keys[i + 1] if i < len(keys) - 1 else 100.0

        def bump(t, k=k, lo=lo, hi=hi):
            up = np.clip((t - lo) / (k - lo), 0, 1) if k > lo else (t <= k).astype(float)
            down = np.clip((hi - t) / (hi - k), 0, 1)
            shape = np.where(t <= k, up, down)
            if i == 0: shape = np.where(t <= k, 1.0, shape)
            if i == len(keys) - 1: shape = np.where(t >= k, 1.0, shape)
            return shape * bp / 10_000
        pu = price_from_curve(curve.shifted(bump), maturity, coupon)
        pd_ = price_from_curve(curve.shifted(lambda t, b=bump: -b(t)), maturity, coupon)
        out[f"{k:g}y"] = (pd_ - pu) / (2 * p0 * bp / 10_000)
    return out
