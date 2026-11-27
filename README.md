# Yield Curve and Fixed Income Risk

US Treasury curve analytics on FRED data: bootstrapping zero rates, a Nelson-Siegel fit, forward rates, bond duration / convexity / DV01, key-rate durations, bullet-vs-barbell scenario analysis, and PCA of 26 years of daily curve moves.

## Why it matters
Rates desks, fixed income portfolio managers, bank treasury (ALM) teams and insurers all manage interest-rate risk with these tools. Duration and DV01 measure exposure to a parallel shift. Key-rate durations and curve scenarios show exposure to the curve *changing shape*. PCA shows that three factors (level, slope, curvature) explain almost all curve moves, which is why risk systems use them.

## Key results (curve of 2026-11-18, run on 2026-11-27)
- **Curve:** 3m 4.34%, 2y 4.80%, 10y 5.07%, 30y 5.41%. The 2s10s spread is +27bp and 3m10y is +73bp (upward sloping).
- **Nelson-Siegel:** β0 = 5.82% (long-run level), β1 = −1.47% (slope), τ = 5.79. It fits the zero curve within 8.3bp RMSE.
- **Forwards:** 1y1y 4.93%, 2y1y 4.87%, 5y5y 5.24%, 10y20y 5.62%.
- **10y par bond:** modified duration 7.77, convexity 73.3, DV01 $0.078 per $100. For a +100bp move on $100mm, duration alone predicts −$7.77mm, duration + convexity −$7.40mm, and a full reprice gives −$7.41mm.
- **Bullet vs barbell** ($100mm each, same DV01 of $77.7k):

| Scenario P&L | Bullet (100% 10y) | Barbell (54% 2y / 46% 30y) |
|---|---|---|
| Convexity | 73.3 | 152.3 |
| Parallel +100bp | −$7.60mm | −$7.17mm |
| Parallel −100bp | +$8.33mm | +$8.71mm |
| Bear steepener (30y +100bp) | −$2.01mm | −$4.38mm |
| Bull flattener (30y −100bp) | +$2.06mm | +$5.54mm |
| Bear flattener (2y +100bp) | −$5.73mm | −$2.89mm |

  The barbell has twice the convexity, so it does better in large parallel moves. But it carries more curve risk: a bear steepener costs it more than twice what it costs the bullet.
- **PCA of 6,722 daily curve changes since 2000:** level explains 87.9% of the variance, slope 9.4% and curvature 1.3% (98.6% together). This is the textbook three-factor result.

![Treasury curve and 2s10s history](output/yield_curve.png)

## Methodology
- **Data:** 11 constant-maturity Treasury par yields (1m to 30y), daily since 2000, from [FRED](https://fred.stlouisfed.org/categories/115) (DGS1MO … DGS30).
- **Bootstrapping:** par yields are interpolated to a semiannual grid. Zero rates and discount factors are solved one tenor at a time, so each par bond prices to 100.
- **Nelson-Siegel:** least-squares fit of level, slope and curvature factors with decay parameter τ.
- **Bond analytics:** price off the zero curve, YTM, Macaulay and modified duration, convexity and DV01.
- **Key-rate durations:** triangular 1bp bumps at the 0.5, 2, 5, 10, 20 and 30-year points. They sum to effective duration.
- **Scenarios:** the bullet and the barbell are matched on DV01. Each is fully repriced under parallel, steepener and flattener shocks.
- **PCA:** eigen-decomposition of the covariance of daily changes in the 2y–30y yields.

## Project structure
```
run.py               curve build, bond analytics, scenarios, PCA, outputs
rates/data.py        FRED download and cache
rates/curve.py       bootstrapping, Nelson-Siegel, forwards
rates/bonds.py       pricing, duration, convexity, DV01, key-rate durations
tests/test_rates.py  6 tests
output/              rates_report.xlsx and yield_curve.png
```

## How to run
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python run.py     # writes output/rates_report.xlsx and output/yield_curve.png
pytest -q         # 6 tests
```

## Tech stack
Python 3.11+, NumPy, SciPy (optimization, interpolation), pandas, requests (FRED), matplotlib, openpyxl.

## Limitations and next steps
- Constant-maturity yields are smoothed par yields, not traded bond prices. The bootstrap uses linear interpolation between tenors.
- Bonds are option-free, with no credit spread.
- Next steps: Svensson fit, bootstrap from actual Treasury prices, and a scenario P&L based on the PCA factors.
