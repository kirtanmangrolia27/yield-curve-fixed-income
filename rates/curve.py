"""Bootstrapping, Nelson-Siegel fitting, discount factors and forwards."""
import numpy as np
from scipy.optimize import least_squares


def bootstrap_zero(maturities, par_yields, freq=2):
    """Bootstrap continuously-compounded zero rates from semiannual par yields.
    Par yields are first interpolated onto a semiannual grid; each par bond must price at 100:
        100 = c/2 * sum(DF_i) + (100 + c/2) * DF_n  -> solve for DF_n."""
    m, y = np.asarray(maturities, float), np.asarray(par_yields, float)
    grid = np.arange(1, int(round(m.max() * freq)) + 1) / freq
    par = np.interp(grid, m, y)
    dfs = []
    for i, (t, c) in enumerate(zip(grid, par)):
        cpn = 100 * c / freq
        dfs.append((100 - cpn * sum(dfs)) / (100 + cpn))
    dfs = np.array(dfs)
    zeros = -np.log(dfs) / grid
    # bills under 6 months are zero-coupon: convert bond-equivalent yield to continuous directly
    short = m < 0.5
    t_short, z_short = m[short], np.log(1 + y[short] / freq) * freq
    return np.r_[t_short, grid], np.r_[z_short, zeros]


def nelson_siegel(t, b0, b1, b2, tau):
    x = t / tau
    f = (1 - np.exp(-x)) / x
    return b0 + b1 * f + b2 * (f - np.exp(-x))


def fit_nelson_siegel(t, z):
    t, z = np.asarray(t), np.asarray(z)
    res = least_squares(lambda p: nelson_siegel(t, *p) - z, x0=[z[-1], z[0] - z[-1], 0.0, 2.0],
                        bounds=([-0.05, -0.2, -0.3, 0.1], [0.2, 0.2, 0.3, 30]))
    return res.x, float(np.sqrt(np.mean(res.fun ** 2)))


class ZeroCurve:
    def __init__(self, t, z):
        self.t, self.z = np.asarray(t), np.asarray(z)

    def zero(self, t):
        return np.interp(t, self.t, self.z)

    def df(self, t):
        t = np.asarray(t, float)
        return np.exp(-self.zero(t) * t)

    def forward(self, t1, t2):
        """Continuously-compounded forward rate between t1 and t2."""
        return (self.zero(t2) * t2 - self.zero(t1) * t1) / (t2 - t1)

    def shifted(self, bump_fn):
        return ZeroCurve(self.t, self.z + bump_fn(self.t))
