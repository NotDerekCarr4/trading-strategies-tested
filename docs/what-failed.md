# What failed, and by how much

These are backtests, not live results. My own tests use long share positions only, held intraday. R is the profit or loss on a trade divided by the planned risk on that trade (the distance from entry to the initial stop). Profit factor (PF) is gross profits divided by gross losses.

## 1. 15-minute opening range breakout on pre-market gappers

**What was tested.** Each morning, a pre-market scanner picked stocks gapping at least 6% with pre-market relative volume of at least 5 times normal. The opening range was the first 15 minutes. A long entry needed a close above the opening range high, above VWAP, with breakout volume at least 2.0 times its time-of-day baseline, between 9:45 and 11:00 ET. Positions were closed the same day. The version that counted used a time-of-day volume baseline and no reward-to-risk filter.

**Data and periods.** Minute bars for every trading day from Jan 2016 to Dec 11, 2026 (2,752 of 2,752 days). In-sample: 2016-2022. Out-of-sample: Jan 2023 - Dec 11, 2026. This grid was not preregistered.

**Costs.** Half-spread of 10, 25 or 50 bps per side by liquidity and price tier, plus 0.02% slippage. Breakout fills were the worse of the next 1-minute bar's open or the trigger plus half the trigger bar's range. Sizing used a fixed simulated $25,000.

**Results, version that counted, after costs:**

| Period | Trades | Average per trade | PF | Sharpe | Profitable months |
|---|---|---|---|---|---|
| In-sample, 2016-2022 | 916 | -0.51R | 0.21 | -5.80 | 3.6% |
| Out-of-sample, 2023 - Dec 11, 2026 | 718 | -0.50R | 0.21 | -6.46 | 2.1% |

Before costs, the same version was only slightly negative out of sample: 849 trades, -0.036R per trade, PF 0.85, CAGR -4.0%. Costs averaged about 0.47R per trade and turned a small loss into a very large one. SPY total return over the out-of-sample period: CAGR 18.18%, Sharpe 1.17.

Every variant in the grid lost money after costs, in-sample and out-of-sample.

![Average result per trade by year](../charts/orb_yearly_r.png)

**Limits.**
- The scanner was built with short trades in mind and let gap-down stocks through. 49% of the ORB trades (807 of 1,634 over the full period) were on gap-down names.
- A later diagnosis found that the entries on gap-up names did better than the pool, but the exits gave it back: the median holding time was 3 minutes, and 55% of trades ended on a close back inside the opening range. Held to the close instead, gap-up ORB entries averaged +0.63R before costs, but that was an exploratory check, not a tested strategy.
- There was no historical news data, so the test could not separate stocks with news from stocks without it.
- This says these rules, on this universe, with these costs and exits, lost money. It does not say every opening range breakout loses.

## 2. Gap-up ORB, held to the close

**What was tested.** A preregistered follow-up: gap-up stocks only (gap of at least +4%, strict scanner), price at least $20 at entry, the same 15-minute ORB entry, the same initial stop, but no breakeven move, no partial exits and no early exits. Exit at the stop or at the close (flattened at 15:45 ET).

**Caveat written down before the run.** The idea came from the diagnosis of the full 2016-2026 sample, so the 2023-2026 out-of-sample period was not clean for it.

**Results, after costs:**

| Period | Trades | Average per trade | PF | CAGR |
|---|---|---|---|---|
| In-sample, 2016-2022 | 353 | -0.34R | 0.64 | -9.58% |
| Out-of-sample, 2023 - Dec 11, 2026 | 244 | -0.41R | 0.61 | -11.30% |

Before costs, out of sample: 245 trades, -0.05R per trade, PF 0.95. A random-entry control on the same days, with the same costs, averaged -0.41R per trade out of sample (20 random seeds, range -0.52R to -0.34R), so the strategy did no better than random entries. SPY out of sample: CAGR 18.18%, Sharpe 1.17.

## 3. A published 5-minute ORB: "stocks in play"

**The paper.** Carlo Zarattini, Andrea Barbon and Andrew Aziz, "A Profitable Day Trading Strategy For The U.S. Equity Market" (first version Feb 16, 2024). [Paper page at Concretum Group](https://concretumgroup.com/a-profitable-day-trading-strategy-for-the-u-s-equity-market/). The paper studies more than 7,000 US stocks from 2016 to 2023 and reports strong results for a 5-minute ORB limited to the top 20 "stocks in play" by relative volume in the first 5 minutes.

**What I tested.** A preregistered replication of the paper's rules, in two versions: long and short as in the paper, and long only. Each day the universe was stocks opening above $5, with 14-day average volume of at least 1,000,000 shares and 14-day ATR above $0.50. The top 20 by first-5-minute relative volume were picked at 9:35. A long was entered on a buy stop at the 5-minute opening range high if the first 5-minute candle was up. The stop was 10% of the 14-day ATR, and positions were closed at the end of the day.

The paper's own sample is 2016-2023, which I used as in-sample. The true out-of-sample period was 2024 - Dec 11, 2026, opened once. I used the same conservative fill and cost model as above, and fixed $25,000 sizing without leverage for the main table.

**Results, long-only, after costs:**

| Period | Trades | Average per trade | PF | Win rate |
|---|---|---|---|---|
| In-sample, 2016-2023 | 10,441 | -2.51R | 0.13 | 5.5% |
| Out-of-sample, 2024 - Dec 11, 2026 | 4,099 | -2.48R | 0.14 | 5.0% |

The long-and-short version was similar: out of sample, 6,549 trades, -2.42R per trade, PF 0.15. With only the paper's commission of $0.0035 per share, the long-only version still averaged -1.22R per trade out of sample. Every year from 2016 to 2026 lost money. SPY total return, 2024 - Dec 11, 2026: CAGR 15.62%, Sharpe 0.98.

**Why it failed in my test.** Measured from the planned trigger price, the same trades averaged about +0.26R before costs, so at ideal fills the signal had a gross edge. With my conservative fill it averaged about -1.0R before costs. Because the stop is so tight (median about 0.36% of price in-sample), the fill penalty and the spread cost about 1R or more per trade.

**Limits.**
- This is a replication with my fill and cost assumptions, not a verdict on the paper. With paper-style fills and two execution choices taken from a [public reproduction](https://github.com/mk27mk/orb_paper_reproduction), my in-sample check got a Sharpe of 3.21, against 2.81 in the paper, but with higher volatility and drawdown than the paper reported. So the paper's edge showed up only under idealized fills.
- The daily data starts Jan 4, 2016, so the first tradable day was Jan 25, 2016. Renamed tickers are mapped to their current symbols.
- Costs are modeled, not measured from real fills.

## 4. VAA-G4, a published monthly allocation strategy

**The strategy.** Vigilant Asset Allocation (VAA) by Wouter Keller and JW Keuning (2017), "Breadth Momentum and Vigilant Asset Allocation (VAA): Winning More by Losing Less". The four-asset version, VAA-G4, is described by [Allocate Smartly](https://allocatesmartly.com/vigilant-asset-allocation-dr-wouter-keller-jw-keuning/) and [Tactfolio](https://tactfolio.com/strategies/vigilant-asset-allocation). At each month end it scores SPY, EFA, EEM and AGG on weighted momentum. If all four scores are positive it holds the strongest of the four; if any score is zero or negative it holds the strongest of LQD, IEF and SHY.

**Results.** I did not run my own VAA backtest. The figures below are Tactfolio's published tracking, a hypothetical backtest on daily ETF prices after trading costs, with prices through Dec 24, 2026:

| Period | VAA-G4 | SPY |
|---|---|---|
| Dec 2004 - Dec 2026, annual return | 9.8% | 10.6% |
| Dec 2004 - Dec 2026, worst drawdown | -20.8% | -55.2% |
| Dec 2004 - Dec 2026, Sharpe ratio | 0.76 | 0.63 |
| Since publication (Aug 2017), annual return | 5.1% | 14.1% |

![VAA-G4 vs SPY](../charts/vaa_g4_vs_spy.png)

**What this shows, and what it doesn't.** Over the full period VAA-G4 trailed SPY slightly on return, but had a much smaller worst drawdown and a higher Sharpe ratio. Since publication it has returned much less than SPY. Tactfolio notes that rising rates in 2022 hurt its bond fallback, and that it made little or nothing in strong stock years such as 2021, 2023 and 2024. So this is not a case of a strategy simply failing; it depends on whether you care more about return or about drawdowns, and on the period. These are third-party figures, and they move slightly as Tactfolio updates its data.
