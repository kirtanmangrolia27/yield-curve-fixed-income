# Yield Curve & Fixed Income Risk

US Treasury curve analytics on FRED data (11 constant-maturity tenors, daily since 2000):
- **Bootstrapping** zero rates and discount factors from par yields (semiannual grid)
- **Nelson-Siegel** fit (level / slope / curvature) and **forward rates** (1y1y, 2y1y, 5y5y, 10y20y)
- **Bond analytics:** price off the zero curve, YTM, Macaulay and modified duration, convexity, DV01
- **Key-rate durations** (triangular 1bp bumps at 0.5/2/5/10/20/30y), which sum to effective duration
- **Scenario analysis** on a $100mm book: duration-matched **bullet vs barbell** under parallel shifts, steepeners and flatteners; duration-only vs duration + convexity vs full revaluation
- **PCA** of 6,700+ daily curve changes into level, slope and curvature factors

```bash
pip install -r requirements.txt
python run.py     # writes output/rates_report.xlsx and output/yield_curve.png
pytest -q         # 6 tests
```

## Results (curve of 2026-11-18)
- Curve: 3m 4.34%, 2y 4.80%, 10y 5.07%, 30y 5.41%. 2s10s +27bp, 3m10y +73bp. Nelson-Siegel fits the zero curve within 8.3bp RMSE; 5y5y forward 5.24%.
- 10y par bond: modified duration 7.77, convexity 73.3, DV01 $0.078 per $100. For +100bp, duration alone predicts −$7.77mm on $100mm, duration + convexity −$7.40mm, full reprice −$7.41mm.
- **Bullet vs barbell** (same DV01 of $77.7k): the barbell (54% 2y / 46% 30y) has 2x the convexity (152 vs 73), so it loses less on +100bp (−$7.07mm vs −$7.41mm) and gains more on −100bp. But it carries curve risk: a bear steepener costs it $4.38mm vs $2.01mm for the bullet.
- **PCA:** level explains 87.9% of daily curve moves, slope 9.4%, curvature 1.3% (98.6% together), the textbook three-factor result.
