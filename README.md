# Trading strategies tested

I'm NDC4, a manual stock trader learning to use automated trading systems, built around clear rules and market techniques, to develop alpha (returns that beat the market). Over the past few weeks I have tested a lot of trading ideas with code. Most of them failed once I added trading costs and compared them with simply holding an index fund. This repo collects what I learned about testing a strategy honestly, the results of some of the tests that failed, and a few small Python tools I now use before I trust a backtest.

Nothing here is a recommendation to buy or sell anything. It is a record of tests, including the ones that didn't work.

## What's next

I'll update this page as new results come in, good or bad.

More results are on the way. A six-month forward test is scheduled to run from January through June 2027. The rules were locked before it starts, and it runs on new market data with paper money, not real money. I'll share what I can once it wraps up in June.

## What I learned

1. **Write the rules down before you run the test.** If the rules can change after you see the result, the result doesn't tell you much. Most of my tests were preregistered: rules, dates, costs and the pass bar were written first. One early intraday grid was not, and I count that against it.
2. **Count every trial, including the failures.** The best of 100 tries will look good by luck. I keep a running count of every variant I test.
3. **Pick in-sample only, and open the out-of-sample period once.** In one test of factor-ETF blends, the in-sample pick (best in-sample Sharpe, 0.72 vs SPY 0.65) failed out of sample: Sharpe 1.12 vs SPY 1.17.
4. **Include costs, and be careful with fills.** Costs were the biggest single reason my intraday tests failed. In the 15-minute opening range breakout (ORB) test below, costs were about 0.47R per trade. In my replication of a published 5-minute ORB, the fill assumption alone decided whether the signal looked good.
5. **Compare with simply holding SPY (and QQQ).** Several ideas made money or cut drawdowns and still lost to buy-and-hold. Holding SPY overnight had an out-of-sample Sharpe of 1.27 before costs, better than SPY's 1.17, but at 5 bps per side it lost 12.6% a year.
6. **Adjust for how many things you tried.** The deflated Sharpe ratio (Bailey and López de Prado, 2014) asks whether a Sharpe ratio is better than the best you'd expect from that many trials with no real edge.
7. **Check that the code follows the rules before you look at results.** A small test that the signal only uses past data, and only changes when the rules say it can, catches lookahead bugs early.
8. **Watch out for ideas found in the full sample.** One follow-up ORB idea came from looking at all the data, 2016-2026, so its "out-of-sample" years were not really unseen. It failed anyway.

More detail: [docs/testing-honestly.md](docs/testing-honestly.md).

## Some tests that failed

All of my own results below are backtests of long share positions, after costs, unless noted. R is the profit or loss divided by the planned risk on the trade.

| Test | Period shown | Result | SPY, same period |
|---|---|---|---|
| 15-minute ORB on pre-market gappers | Out of sample, Jan 2023 - Dec 11, 2026 | 718 trades, -0.50R per trade, profit factor 0.21 | CAGR 18.18%, Sharpe 1.17 |
| Gap-up ORB, held to the close | Out of sample, Jan 2023 - Dec 11, 2026 | 244 trades, -0.41R per trade, profit factor 0.61, CAGR -11.30% | CAGR 18.18%, Sharpe 1.17 |
| Published 5-minute "stocks in play" ORB, long only | Out of sample, 2024 - Dec 11, 2026 | 4,099 trades, -2.48R per trade, profit factor 0.14 | CAGR 15.62%, Sharpe 0.98 |
| VAA-G4 (Keller and Keuning, 2017), as tracked by Tactfolio | Dec 2004 - Dec 2026 | 9.8% a year | 10.6% a year |
| VAA-G4, since publication | Aug 2017 - Dec 2026 | 5.1% a year | 14.1% a year |

![Average result per trade by year for the 15-minute ORB](charts/orb_yearly_r.png)

![VAA-G4 vs SPY](charts/vaa_g4_vs_spy.png)

Each test has limits: the stock universe, the data, the cost model and the fill rules all matter. The details, and what each failure does and does not show, are in [docs/what-failed.md](docs/what-failed.md).

## Code

Small, dependency-light tools, written for this repo:

- `backtest_tools/deflated_sharpe.py`: probabilistic and deflated Sharpe ratio.
- `backtest_tools/lookahead.py`: a lookahead check (recompute the signal on data cut off at each date and see if it changes) and a check that a signal only changes when its schedule allows.
- `backtest_tools/toy_backtest.py`: a tiny cost-aware backtest on **synthetic** prices, with a deliberately broken "peeking" signal to show what lookahead does.

```bash
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
python -m pytest -q          # run the tests
python examples/run_examples.py
python examples/make_charts.py   # redraws the charts from data/
```

The example output is in [docs/example-output.txt](docs/example-output.txt).

## Data

`data/` holds only small summary tables of results: yearly average R from my ORB backtest, and two VAA-G4 vs SPY figures published by Tactfolio. No market price data is included.

## Not financial advice

This is my own research log, shared as-is. It is not financial advice, and past results, backtested or not, do not predict future returns.

## License

The code is under the [MIT License](LICENSE).
