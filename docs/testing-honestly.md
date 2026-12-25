# Testing honestly

These are the habits I settled on. None of them is new; they come from well-known work on backtest overfitting. What changed for me was actually following them on every test.

## 1. Preregister the rules

Before running a test I write down:

- the exact entry, exit, sizing and universe rules;
- the in-sample and out-of-sample dates;
- the cost and fill assumptions;
- the pass bar;
- how many trials the test adds to the running count.

Then the file is locked. If I change a rule later, that is a new trial, and I write down why.

One exception in my records: the first 10-year intraday grid (the 15-minute ORB test in [what-failed.md](what-failed.md)) had no preregistration file. Its rules came from the task description. The later tests were preregistered.

## 2. Count every trial

Every variant counts, including the ones that lose. If you try many versions and report only the best, the best one is partly luck. The trial count feeds the deflated Sharpe ratio below.

## 3. Select in-sample, open out-of-sample once

I split the history into an earlier in-sample period and a later out-of-sample period. Variants are compared and picked on the in-sample period only. The out-of-sample period is then run once, and the result stands.

An example from my factor-ETF blend test (10 blends, daily data):

- The in-sample pick was a 50/50 blend of SPY and a 5-ETF trend-timing rule, with the best in-sample Sharpe: 0.72 vs SPY 0.65 (2014-2022).
- Out of sample (2023 - Dec 11, 2026) it had Sharpe 1.12 vs SPY 1.17, so it failed.
- A different blend, 50% SPY / 50% USMV, met the written pass rule out of sample (Sharpe 1.18 vs 1.17, max drawdown -13.7% vs -18.8%), but it was only second best in-sample, so it was not the pick. Its edge over SPY on Sharpe was 0.016, and it returned 14.5% a year vs SPY's 18.3%.

The lesson I took: the rule has to be "pick in-sample, then check", not "look at out-of-sample and keep whatever passed".

## 4. Include costs, and model fills conservatively

Costs decide many short-term results.

- In the 15-minute ORB test, the counted version lost about 0.04R per trade before costs out of sample, and 0.50R per trade after costs. Costs averaged about 0.47R per trade.
- Holding SPY overnight, every night, had an out-of-sample Sharpe of 1.27 before costs (SPY buy-and-hold: 1.17). After 5 bps per side it lost 12.6% a year.

My intraday cost model charged a half-spread of 10, 25 or 50 bps per side depending on liquidity and price, plus 0.02% slippage, and I also ran a harsh case with both doubled. For breakout entries I used a conservative fill: the worse of the next 1-minute bar's open, or the trigger price plus half of the trigger bar's range.

Fills matter as much as costs when stops are tight. In my replication of the published 5-minute ORB, the same trades averaged about +0.26R before costs when measured from the planned trigger price, and about -1.0R before costs with the conservative fill. The stop was 10% of the 14-day ATR, a median of about 0.36% of price, so half a one-minute bar's range was large compared with the risk.

## 5. Compare with buy-and-hold

A strategy that makes money can still be worse than doing nothing. I compare every result with SPY buy-and-hold (total return) over the same dates, on both CAGR and Sharpe, and with QQQ buy-and-hold as well. Trend and timing rules often cut drawdowns while giving up return; that can be useful, but it is not the same as beating the index.

## 6. Deflate the Sharpe ratio for the number of trials

The deflated Sharpe ratio asks: given how many trials were run, and how spread out their Sharpe ratios were, what is the probability that the true Sharpe ratio is above the best you'd expect from luck alone?

Source: David H. Bailey and Marcos López de Prado, "The Deflated Sharpe Ratio: Correcting for Selection Bias, Backtest Overfitting and Non-Normality", Journal of Portfolio Management, 2014. [PDF on David Bailey's site](https://www.davidhbailey.com/dhbpapers/deflated-sharpe.pdf).

`backtest_tools/deflated_sharpe.py` implements it. In my tests I applied it to the excess return over SPY.

Why the excess return, and not the strategy's own returns? Tested against zero, almost any strategy that makes money looks significant. When I ran it that way on ten blends of SPY with factor ETFs, every blend scored about 0.99, which tells you nothing. My goal was to beat SPY, so the question to test is whether the return *over SPY* is better than luck.

## 7. Check the code against the rules before looking at results

Before computing any performance, I run small checks:

- **Lookahead:** compute the signal on the full data, then recompute it on data cut off at date t. If the value at t changes, it used later data. Centered rolling windows, full-sample normalization and shifted signals fail this check.
- **Schedule:** if a rule may only change at certain times (for example, the last trading day of a week or month), check that the signal never changes at other times.

`backtest_tools/lookahead.py` has both checks, and the examples run them on synthetic data.

**Why I started doing this.** One test used a weekly rule: pick a defensive fund at the end of each week and hold it until the next. My study notes described it that way. But when I later built a tracker to follow the rule going forward, the tracker only matched the backtest if it re-picked the defensive fund every day. The code had been doing that all along. 36 of the strategy's 130 trades were decided on days when the rule said nothing should change, mostly switches between two bond funds. Fixing it changed the in-sample result from 13.54% a year to 13.97%, and didn't change the pass/fail verdict. I kept the original result as the official one and recorded the weekly version as a correction. The lesson: notes describing what the code does are not evidence. A test is. Since then, every study starts with tests that the code follows the written rules, and the results summary opens with a PASS or FAIL line for them.

## 8. Don't treat a period as out-of-sample if the idea came from it

The gap-up ORB held to the close was suggested by a diagnostic that looked at the full 2016-2026 sample. So its 2023-2026 "out-of-sample" result was not a clean test. I noted that before running it. It failed in both periods anyway.
