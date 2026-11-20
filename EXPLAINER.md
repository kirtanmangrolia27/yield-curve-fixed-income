# Yield curve & bonds – study guide

**Price and yield move opposite.** A bond's price is the present value of its coupons and principal. Higher rates mean lower PV.

**Par, zero, forward**
- *Par yield:* coupon that makes a bond price at 100 (what Treasury quotes).
- *Zero (spot) rate:* yield on a single cash flow at time t. **Bootstrapping** solves for zeros one maturity at a time: the 6-month zero comes straight from the bill, then each longer par bond must price at 100 using the zeros already solved.
- *Forward rate:* the rate locked in today for borrowing between two future dates. 5y5y is the market's view of 5-year rates five years from now (a Fed/inflation-expectations gauge).

**Risk measures**
- *Macaulay duration:* PV-weighted average time to cash flows (years). Zero-coupon bond: equals maturity.
- *Modified duration:* % price change per 1% yield change ≈ Macaulay/(1 + y/2). 10y here is 7.77, so +1% → about −7.8%.
- *DV01:* dollar change per 1bp. Traders hedge in DV01.
- *Convexity:* curvature. Price change ≈ −D·Δy + ½·C·Δy². Positive convexity helps both ways: you lose less when rates rise and gain more when they fall.
- *Key-rate durations:* duration split by tenor, so you can see exposure to curve twists, not just parallel moves.

**Bullet vs barbell (great interview story):** same duration, but the barbell has more convexity, so it wins on big parallel moves. It loses if the curve steepens, because its 30y leg gets hit. Investors "pay" for convexity with lower yield.

**PCA:** almost all curve movement is three shapes. Level (everything moves together), slope (short vs long), curvature (belly vs wings). Risk desks hedge to these factors.

**Curve shapes:** normal (upward), inverted (short > long; historically preceded recessions), flat, humped. 2s10s and 3m10y are the spreads people quote.

**Likely questions**
- *If rates rise 100bp, what happens to a 10-year Treasury?* About −7.5% (duration ~7.8, convexity helps a bit).
- *Which has higher duration, a 10y 2% coupon or 10y 6% coupon?* The 2% (more value comes at the end).
- *What is DV01 used for?* Hedge ratios: short futures so the portfolio's DV01 is zero.

**Limitations:** linear interpolation between tenors, constant-maturity yields rather than individual bond prices, no repo/financing.
