"""US Treasury curve: bootstrap, Nelson-Siegel, forwards, bond risk, key-rate durations,
bullet vs barbell scenario analysis, and PCA of curve moves.   python run.py"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.optimize import brentq

from rates.data import treasury_curve_history
from rates.curve import bootstrap_zero, fit_nelson_siegel, nelson_siegel, ZeroCurve
from rates import bonds as B

hist = treasury_curve_history()
today = hist.dropna().index[-1]
par = hist.loc[today]
t_z, z = bootstrap_zero(par.index.values, par.values)
curve = ZeroCurve(t_z, z)
(b0, b1, b2, tau), rmse = fit_nelson_siegel(t_z, z)
print(f"US Treasury curve {today.date()}")
tab = pd.DataFrame({"par yield": par, "zero (cont.)": curve.zero(par.index.values),
                    "Nelson-Siegel": nelson_siegel(par.index.values, b0, b1, b2, tau)})
print(tab.round(4).to_string())
print(f"Nelson-Siegel β0={b0:.4f} (long-run level) β1={b1:.4f} (slope) β2={b2:.4f} (curvature) τ={tau:.2f}; fit RMSE {rmse*1e4:.1f}bp")
fwd = {"1y1y": curve.forward(1, 2), "2y1y": curve.forward(2, 3), "5y5y": curve.forward(5, 10), "10y20y": curve.forward(10, 30)}
print("Forwards: " + ", ".join(f"{k} {v:.2%}" for k, v in fwd.items()))
print(f"2s10s spread {(par[10]-par[2])*1e4:.0f}bp, 3m10y {(par[10]-par[0.25])*1e4:.0f}bp")

# ---- bond analytics: par bonds at today's yields ----
rows, krd = {}, {}
for m in [2, 5, 10, 30]:
    c = par[float(m)]
    p_curve = B.price_from_curve(curve, m, c)
    y = B.ytm(p_curve, m, c)
    rows[f"{m}y {c:.3%}"] = {"price off zero curve": p_curve, "YTM": y, **B.risk(y, m, c)}
    krd[f"{m}y"] = B.key_rate_durations(curve, m, c)
bt = pd.DataFrame(rows).T
kt = pd.DataFrame(krd).T; kt["sum of KRDs"] = kt.sum(axis=1)
print("\nPar-coupon Treasuries\n" + bt.round(4).to_string())
print("\nKey-rate durations\n" + kt.round(3).to_string())

# ---- bullet vs barbell, duration matched, $100mm ----
N = 100e6
r2, r10, r30 = (B.risk(par[float(m)], m, par[float(m)]) for m in (2, 10, 30))
# barbell weights w2 + w30 = 1 with w2*D2 + w30*D30 = D10
w30 = (r10["modified"] - r2["modified"]) / (r30["modified"] - r2["modified"]); w2 = 1 - w30
books = {"Bullet (100% 10y)": {10: 1.0}, f"Barbell ({w2:.0%} 2y / {w30:.0%} 30y)": {2: w2, 30: w30}}
# curve scenarios shift continuously-compounded zero rates; twists are linear between the 2y and 30y points
scen = {"Parallel +100bp": lambda t: np.full_like(t, 0.01), "Parallel -100bp": lambda t: np.full_like(t, -0.01),
        "Bear steepener (2y +0 / 30y +100)": lambda t: np.interp(t, [0, 2, 30], [0, 0, 0.01]),
        "Bull flattener (2y 0 / 30y -100)": lambda t: np.interp(t, [0, 2, 30], [0, 0, -0.01]),
        "Bear flattener (2y +100 / 30y 0)": lambda t: np.interp(t, [0, 2, 30], [0.01, 0.01, 0])}
res = {}
for bname, wts in books.items():
    D = sum(w * B.risk(par[float(m)], m, par[float(m)])["modified"] for m, w in wts.items())
    C = sum(w * B.risk(par[float(m)], m, par[float(m)])["convexity"] for m, w in wts.items())
    row = {"modified duration": D, "convexity": C, "DV01 $": D * N / 1e4}
    for sname, f in scen.items():
        pnl = 0.0
        for m, w in wts.items():
            c = par[float(m)]
            p0 = B.price_from_curve(curve, m, c); p1 = B.price_from_curve(curve.shifted(f), m, c)
            pnl += w * N * (p1 / p0 - 1)
        row[f"{sname} P&L $"] = pnl
    dy = 0.01
    row["+100bp YTM full reprice $"] = sum(w * N * (B.price_from_yield(par[float(m)] + dy, m, par[float(m)]) / 100 - 1) for m, w in wts.items())
    row["+100bp duration-only est. $"] = -D * dy * N
    row["+100bp duration+convexity est. $"] = (-D * dy + 0.5 * C * dy ** 2) * N
    res[bname] = row
st = pd.DataFrame(res).T
print("\nBullet vs barbell ($100mm, same duration)\n" + st.round(1).T.to_string())

# ---- PCA of daily curve changes ----
tenors = [2.0, 3.0, 5.0, 7.0, 10.0, 20.0, 30.0]
chg = hist[tenors].dropna().diff().dropna() * 1e4
ev, evec = np.linalg.eigh(np.cov(chg.T))
order = ev.argsort()[::-1]; ev, evec = ev[order], evec[:, order]
expl = ev / ev.sum()
pcs = pd.DataFrame(evec[:, :3] * np.sign(evec[:, :3].sum(axis=0) + 1e-12), index=[f"{t:g}y" for t in tenors], columns=["PC1 level", "PC2 slope", "PC3 curvature"])
print(f"\nPCA of {len(chg):,} daily curve changes since {chg.index[0].date()}: variance explained "
      + ", ".join(f"PC{i+1} {e:.1%}" for i, e in enumerate(expl[:3])) + f" (total {expl[:3].sum():.1%})")
print(pcs.round(3).to_string())

with pd.ExcelWriter("output/rates_report.xlsx", engine="openpyxl") as xw:
    tab.to_excel(xw, sheet_name="Curve"); pd.Series(fwd).to_frame("forward").to_excel(xw, sheet_name="Forwards")
    pd.DataFrame({"t": t_z, "zero": z, "discount factor": curve.df(t_z)}).to_excel(xw, sheet_name="Bootstrapped zeros", index=False)
    bt.to_excel(xw, sheet_name="Bond analytics"); kt.to_excel(xw, sheet_name="Key-rate durations")
    st.T.to_excel(xw, sheet_name="Bullet vs barbell")
    pcs.to_excel(xw, sheet_name="PCA loadings"); pd.Series(expl, name="explained").to_excel(xw, sheet_name="PCA variance")

fig, ax = plt.subplots(1, 2, figsize=(11, 4))
for lag, ls in [(0, "-"), (252, "--"), (504, ":")]:
    d = hist.dropna().index[-1 - lag]
    ax[0].plot(hist.columns, hist.loc[d] * 100, ls, marker="o", ms=3, label=str(d.date()))
tt = np.linspace(0.1, 30, 200)
ax[0].plot(tt, nelson_siegel(tt, b0, b1, b2, tau) * 100, color="grey", lw=0.8, label="Nelson-Siegel zero fit")
ax[0].set_xlabel("Maturity (years)"); ax[0].set_ylabel("%"); ax[0].set_title("US Treasury curve"); ax[0].legend(fontsize=7)
s = (hist[10.0] - hist[2.0]).dropna() * 1e4
ax[1].plot(s.index, s, lw=0.7, color="#1F3864"); ax[1].axhline(0, color="red", lw=0.6)
ax[1].set_title("2s10s spread (bp): below zero = inverted"); fig.tight_layout(); fig.savefig("output/yield_curve.png", dpi=150)
print("\nWrote output/rates_report.xlsx and output/yield_curve.png")
