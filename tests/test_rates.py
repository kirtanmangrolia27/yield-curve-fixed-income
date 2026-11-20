import numpy as np
from rates.curve import bootstrap_zero, ZeroCurve, nelson_siegel, fit_nelson_siegel
from rates import bonds as B


def test_flat_par_curve_bootstraps_flat():
    m = np.array([0.5, 1, 2, 5, 10, 30]); y = np.full(6, 0.05)
    t, z = bootstrap_zero(m, y)
    assert np.allclose(z, 2 * np.log(1.025), atol=1e-10)     # 5% semiannual = 4.9385% continuous


def test_par_bonds_price_to_100_on_bootstrapped_curve():
    m = np.array([0.5, 1, 2, 3, 5, 7, 10, 20, 30]); y = np.array([4.4, 4.6, 4.8, 4.85, 4.9, 5.0, 5.1, 5.4, 5.4]) / 100
    c = ZeroCurve(*bootstrap_zero(m, y))
    for mat, cpn in zip([2, 5, 10, 30], [0.048, 0.049, 0.051, 0.054]):
        assert abs(B.price_from_curve(c, mat, cpn) - 100) < 1e-8


def test_ytm_roundtrip_and_par():
    assert abs(B.price_from_yield(0.05, 10, 0.05) - 100) < 1e-10
    assert abs(B.ytm(95.0, 10, 0.05) - 0.0566) < 5e-4


def test_duration_convexity_vs_finite_difference():
    y, h = 0.05, 1e-5
    r = B.risk(y, 10, 0.05)
    pu, pd_ = B.price_from_yield(y + h, 10, 0.05), B.price_from_yield(y - h, 10, 0.05)
    assert abs(r["modified"] - (pd_ - pu) / (2 * h * r["price"])) < 1e-6
    assert abs(r["convexity"] - (pu + pd_ - 2 * r["price"]) / (h ** 2 * r["price"])) < 1e-2
    assert abs(B.risk(y, 5, 0.0)["macaulay"] - 5) < 1e-12        # zero-coupon: Macaulay = maturity


def test_krds_sum_to_effective_duration():
    m = np.array([0.5, 1, 2, 5, 10, 30]); c = ZeroCurve(*bootstrap_zero(m, np.full(6, 0.05)))
    krd = sum(B.key_rate_durations(c, 10, 0.05).values())
    p0 = B.price_from_curve(c, 10, 0.05); h = 1e-4
    eff = (B.price_from_curve(c.shifted(lambda t: -h + 0 * t), 10, 0.05) - B.price_from_curve(c.shifted(lambda t: h + 0 * t), 10, 0.05)) / (2 * h * p0)
    assert abs(krd - eff) < 1e-3


def test_nelson_siegel_recovers_parameters():
    t = np.linspace(0.25, 30, 40)
    p, rmse = fit_nelson_siegel(t, nelson_siegel(t, 0.05, -0.02, 0.01, 2.0))
    assert rmse < 1e-6
