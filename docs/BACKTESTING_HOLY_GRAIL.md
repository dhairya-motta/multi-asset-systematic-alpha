# The Zero-Illusion Backtesting Playbook ("Anti-Hype Holy Grail")

> **Why this file exists:** Every time a backtest shows a gorgeous `2.0` Sharpe and then collapses 2–3 weeks into live/demo testing, **99% of the time the failure happened because the backtest skipped real-world broker mechanics.** This is the complete, start-to-finish standard from Level 0 fundamentals to broker-grade verification so we **never** fool ourselves with inflated numbers again.

---

## 1. What Backtesting Is & The 3 Non-Negotiable Pillars

Backtesting tests codified trading rules on historical market data to estimate expectancy, drawdown, and robustness *before* risking capital (and before paying `$455` prop-firm fees). Every valid test requires three things:

1. **A Simulation Engine / Trading Platform:** Python for rapid research & Monte Carlo stress-testing, **followed ALWAYS by your actual broker's platform (`MetaTrader 5 Strategy Tester`)** before touching a live or demo account.
2. **A Completely Codified Rule Set:** Zero discretion — exact entry trigger, bar timing, stop-loss, take-profit, max hold, sizing formula, session hours, and portfolio interaction rules (`Rule B` anti-hedge, daily equity circuit breaker).
3. **Clean, Honest Historical Data:** Multi-year `1-minute` data covering bull markets (`2017, 2020–21, 2023–25`), crashes (`2020 COVID`, `2025`), and choppy bear/high-rate chop (`2015, 2018, 2022`).

### Single-Market vs. Portfolio Backtesting
- **Single-Market Backtesting:** Tests whether an edge works on one instrument (`XAUUSD`, `NAS100`, etc.) across standalone parameters and market structure.
- **Portfolio Backtesting:** Combines uncorrelated or semi-correlated systems across asset classes (US/EU/APAC Indices + Gold + FX) **simultaneously**, enforcing exact overlapping open positions, shared margin, cross-asset anti-hedge constraints (`Rule B`), and shared portfolio drawdown limits (`4%` daily / `8%` static).

---

## 2. Step-by-Step Workflow (Level 0 → Production)

### Step 1 — Data Hygiene First (Never Trust Raw CSV/Parquet Blindly)
- **Check price continuity & contract/index rollovers:** Inspect `min`, `max`, and largest `1m` jumps per year. *(Real incident we caught: public `HistData GRXEUR` had EuroStoxx-50 prices `3,052–4,490` spliced inside `DAX 13,000–16,000` across `2020–2023`, which corrupted raw backtests until repaired with FXOpen UTC M1 feeds.)*
- **Separate Futures/24h Data from Broker CFD Sessions:** Continuous 24h feeds omit daily broker maintenance breaks (`00:00–01:00`). On `ICMarkets` MT5, `JP225` and `DE40` session-break gaps generated **`+56%` more EMA signals** (`162` JPX vs `104` in Python; `242` DAX vs `166` in Python), turning `JPX 30m` from `+$20.5k` (`PF 1.75`) in Python into near-breakeven (`+$1.4k`, `PF 1.03`) after swaps.
- **Match Server Clock (`UTC` vs `UTC+2/+3`):** Daily (`D1`) and `4-Hour` (`H4`) candle boundaries shift by `1–2h` on `UTC+2/+3` prop servers. *(Real impact we measured: `E8 NQ 4H BB25` dropped from `+83.4R` at `UTC` down to `+29.3R` at `UTC+2`.)* Always verify sensitivity to bar-close timezone!

### Step 2 — Execution Mechanics Without Lookahead
- **Strict `Next-Bar Open` Entry:** Signal computed strictly on closed bar `[i - 1]`; entry filled on open of bar `[i]` (`EntryBar + 1`) — never `close[i]` on the same bar whose indicator you just read.
- **Sub-Bar (`1-Minute`) SL/TP Resolution:** Never guess on `1H/4H/D1` bars whether `TP` or `SL` hit first when both lie inside one candle. Resolve every trade inside `1m` bars (assuming **worst-case `SL` first** if both trigger in the same `1m` bar!).
- **Conservative Fills:**
  - Cap `TP` at exact limit price (zero fake positive gap slippage).
  - Penalize `SL` on adverse market-open gaps (fill at worse open, not exact stop price!).
  - Require pullbacks to actually **cross through** limit price (not merely touch) when modeling passive limit fills (`E1 Gold Daily`).
- **Process Portfolio Equity in Chronological Close Order (`exit_dt`)**, never concatenating engine equity curves back-to-back.

### Step 3 — Model **ALL 5** Real-World Costs (The #1 Profit-Inflation Trap)
Most backtests look twice as strong as reality because they model #1 and ignore #3–#5:

1. **Bid-Ask Spread + Dynamic Spread Widening:** Especially during `22:00–00:59 UTC` rollover when spreads blow out `3x–10x`.
2. **ECN Commissions:** Round-trip `$/lot` on raw FX/Metals/CFD accounts.
3. **Overnight Financing / CFD Swaps (`-$24,972` Reality Check!):**
   - **Our hardest lesson:** Python modeled swaps *only* on `EURUSD` (`E7`) and assumed `$0` swap on Indices & Gold. On `ICMarketsSC-Demo` (`2025.01–2026.11`), real CFD overnight swaps cost **`-$24,972` across `848` trades (`41%` of MT5's `+$60,390` gross profit!)**: `DE40 -$10.31/d`, `USTEC -$7.13/d`, `JP225 -$4.24/d`, `US500 -$3.62/d`, `XAUUSD -$1.71/d` per `1.0x` risk unit (`$150/trade`), including **triple-swap days** and weekend carry.
   - Multi-week `8R–10R` holds (`up to 57 days`) bleed massive financing under today's `4–5%` interest rate regime. **Always** audit swap per day from your target broker's `Market Watch -> Specification -> Swap Long / Swap Short` BEFORE trusting any swing strategy!
4. **Live Broker Constraints (`StopsLevel`, `MinVol`, `Margin`, `Market Closed`):**
   - `TRADE_RETCODE_MARKET_CLOSED` (`10018`): Daily Gold (`01:00`) / Index rollover breaks reject orders; an EA must check `IsMarketSessionOpen()` and retry rather than silently skipping the day.
   - `1:25` Prop Index Leverage (`OrderCalcMargin`) + `SYMBOL_VOLUME_MIN` (`0.1` / `1.0` lot steps).
5. **Prop-Firm Continuous Floating Drawdown (`1H` / Tick MAE) & Circuit Breakers:**
   - Prop firms monitor **real-time floating equity**, NOT closed-trade balance! Our `Rule B Sweet (2.00/1.50)` dropped from **`72.1%` closed pass rate** down to **`53.7%` `1H`-continuous floating pass rate** (`Rule B Safe 1.50/1.25` held **`73.1%`**).
   - Forced daily equity flatten (`-$3,600`) protects against breaching `4%` daily loss, **but cuts open multi-R trend positions early**, which reduces realized `10R` win rate vs. un-flattened Python backtests.

### Step 4 — Optimization Without Overfitting (Beware of Curve-Fitting!)
As highlighted in the systematic trading literature (Andrea Unger / institutional plateau methodology):
- **Never pick the single highest peak in an optimizer.** Optimizing on past data only tells you what worked on *those specific historical ripples*; a fragile isolated spike (`+100R` surrounded by `-10R` neighbors) almost guarantees live collapse.
- **Require a Reason + a Full Parameter Plateau (`3-Way Validation`):**
  1. **Whole-Plateau In-Sample → Whole-Plateau Out-of-Sample:** Choose a strategy family for a structural reason (trend-following breakout vs. volatility snap-back mean-reversion), require the **entire parameter neighborhood (`3x3` or `7x7` grid)** to stay profitable in In-Sample (`IS`), **then verify the entire plateau stays green in Blind Out-of-Sample (`OOS`)** without re-optimizing parameters!
  2. **Parameter Jitter Test:** Randomly perturb every parameter (`EMA ±20–30%`, `SL/TP ±20%`) `40x`; **`90–100%` of jittered versions must remain profitable**.
  3. **Placebo / Monkey Tests (`p < 0.05`):** Shuffle trade entries or test `50/50` random coin-flips with the **exact same trade frequency, SL, TP, and risk weights**; your rule set must beat **`>= 95%`** of random monkeys (`p <= 0.05`), proving edge comes from timing/signals rather than asset drift alone.
  4. **Outlier & Leave-One-Out Stress:** Delete the Top `10–20` best trades and drop each engine one at a time — if profitability vanishes, it's luck, not a portfolio edge.
  5. **2x Spread/Friction Stress:** If the strategy dies under `1.5x–2x` spreads + swaps, reject it.

### Step 5 — The Mandatory Pre-Live Verification Gate (Never Skip!)

Before risking `$1` on a challenge or live account, **every system must pass ALL FOUR gates in order**:

```text
[1] Python 1m Backtest (Zero-Lookahead + Full Spreads + Real Broker Swaps + 1H Float MAE + Monkey/Plateau Tests)
        │
        ▼  (Must hold PF >= 1.20 & positive after swaps across IS + OOS + Forward)
[2] Target Broker MT5 Strategy Tester (Exact broker account/demo, Real Symbols, 1-min OHLC / Real Ticks)
        │
        ▼  (Compare trade count, WR%, gross PnL, swap%, retcode errors == 0 engine-by-engine vs Python!)
[3] Free Target Broker MT5 Demo Forward Test (2–4 Weeks Minimum)
        │
        ▼  (Reconcile every single live demo trade vs MT5 Tester on same 2–4 weeks for fill slippage & news guard)
[4] Capital Deployment (Eval / Small Live Risk -> Scale Only After Live Parity Confirmed)
```

---

## 3. Red-Flag Checklist (When to Kill or Fix a Strategy Immediately)
- **Daily Sharpe `> 1.5` on `> 300` trades/yr with swing holds?** Immediately suspect **missing overnight swaps, lookahead, zero/fixed spread, or survivorship/data-splice errors.**
- **Gross Profit looks great, Net After Swap drops `> 40%`?** The strategy holds too long for its profit factor (`10R` targets + `5%` CFD carry = negative carry bleed). Either cap max hold (`max_hold`), trade non-CFD futures, or **prune the swap-crushed engines**.
- **Trade count in MT5 Tester differs `> 20%` from Python?** Check **broker session breaks**, **`UTC` vs `UTC+2/+3` bar shift**, or **`ret=10018` market-closed rejections**.
- **`PF` collapses `1.5+` (Python) → `~1.0` (MT5) on one asset?** Do **not** rationalize it — inspect exact trade-by-trade diffs on that symbol and prune or fix it before going live.
