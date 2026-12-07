# Multi-Asset Systematic Alpha Portfolio (`Global Indices, Metals & G10 FX | 2015–Nov 2026`)

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Audited Trades](https://img.shields.io/badge/audited__trades-5%2C907-green.svg)]()
[![Portfolio Sharpe](https://img.shields.io/badge/daily__sharpe-1.99-brightgreen.svg)]()
[![Intraday DD Breaches](https://img.shields.io/badge/intraday__5pct__breaches-0-success.svg)]()
[![MQL5 Live Engine](https://img.shields.io/badge/MQL5__EA-v4.00__0__errors-blue.svg)]()
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

An institutional, zero-lookahead, friction-adjusted **10-engine systematic trading & risk-allocation framework** combining **7 Trend-Following & Liquidity-Manipulation engines** with **3 Volatility-Regime Mean-Reversion engines** across **6 international markets** — US Equity Indices (**`NQ`**, **`SPX500`**), European Equities (**`DE40 / DAX`**), Asia-Pacific Equities (**`JPXJPY / Nikkei 225`**), Precious Metals (**`XAUUSD / Gold`**), and G10 FX (**`EURUSD`**) — spanning **`2015-01-01` to `2026-11-13`** (`11.86` years, `5,907` audited trades, `+1,533.64 R`, stressed `+1,275.09 R`).

### Research & Execution Integrity Standards
- **Zero-Lookahead & Realistic Fill Mechanics:** All trades execute strictly on `entry_bar + 1` open (or untouched 50% limit midpoint for daily liquidity sweeps), process portfolio equity in **chronological close order (`exit_dt`)**, cap limit Take-Profits at target price (eliminating positive gap slippage), and penalize stop-outs for adverse opening gaps.
- **Full Transaction & Carry Cost Modeling:** Deducts native bid-ask spreads, ECN commissions (`$7/lot` Raw on FX), and triple-Wednesday overnight rollover swaps (`-0.70` pips/night Long, `-0.10` pips/night Short on `EURUSD`).
- **1-Minute Feed Data Repair (`DAX`):** Diagnosed and eliminated EuroStoxx-50 symbol contamination (`3,052–4,490`) inside public HistData `GRXEUR` (`2020-06-15 → 2023-12`) by splicing **clean FXOpen UTC M1 feeds (`2020-02 → 2026-06`)** with HistData (`NY → UTC`), reconstructing `3,401,755` continuous 1-minute bars across all `143/143` months.

---

## 1. Headline Risk-Adjusted Performance & Out-of-Sample Validation

### Unlevered & Levered Portfolio Compounding (`$100,000` Base Capital, `2015–Nov 2026`)

| Risk Tier (`Gold Manip / 9 EMA & MR Engines`) | Ending `$100k` Equity | CAGR | Max DD | Calmar | Daily Sharpe | Daily Sortino |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **`1.0×` Base Allocation** (`0.35% / 0.15%`) | **`$1,089,953`** | **`22.30%`** | **`-10.81%`** | `2.06` | **`1.99`** | `3.38` |
| **`1.0×` Stressed Friction** *(Heavy Live Spreads)* | **`$722,604`** | **`18.14%`** | `-12.99%` | — | — | — |
| **`1.5×` Scaled Allocation** (`0.525% / 0.225%`) | **`$3,452,960`** | **`34.78%`** | `-15.90%` | `2.19` | `1.99` | `3.39` |
| **`2.0×` Moderate Leverage** (`0.70% / 0.30%`) | `$10,645,919` | `48.20%` | `-20.77%` | `2.32` | `1.99` | `3.40` |
| **`3.0×` High Leverage** (`1.05% / 0.45%`) | `$93,377,586` | `77.96%` | `-30.02%` | `2.60` | `1.99` | `3.41` |
| **`4.0×` Max Leverage** (`1.40% / 0.60%`) | `$737,002,068` | `111.80%` | `-38.53%` | `2.90` | `2.00` | `3.43` |

### Chronological Regime Splits, Outlier Stress & Institutional VaR Normalization (`1.0× Base`)
- **Chronological Walk-Forward Regimes (`No Decay`):**
  - `In-Sample (2015–2020)` (`2,767` trades): **`19.81%` CAGR** | `-8.40%` Max DD | **`1.84` Sharpe**
  - `Blind OOS1 (2021–2024)` (`2,166` trades): **`19.58%` CAGR** | `-10.81%` Max DD | **`1.76` Sharpe**
  - `Blind Forward (2025–2026)` (`974` trades): **`36.83%` CAGR** | **`-4.60%` Max DD** | **`2.99` Sharpe**
- **Cross-Regime Sleeve Diversification (`+0.058` Corr):** Monthly return correlation between the `7` Trend/Manipulation engines and `3` Bollinger Mean-Reversion engines is **`+0.058`**. During negative Trend months (avg **`-1.85%/mo`**), the Mean-Reversion sleeve averaged **`+0.21%/mo`**, cutting max equity underwater duration from `420` → **`393` calendar days**.
- **Top-Outlier Removal:** Deleting the Top `20` largest winning trades retains **`$803,107` (`19.19%` CAGR, `1.79` Sharpe)**; dropping *any* single engine retains **`15.59%–21.70%` CAGR** and **`1.79–1.96` Sharpe**.
- **Darwinex `6.5%` Target VaR Normalization Benchmark:** `+989.95%` return, `-10.81%` Max DD, `2.75%` 95% Monthly VaR (`-1.82%` worst day) qualifies for a **`~2.37×`** DARWIN VaR allocation multiplier (outperforming live benchmark `ThalesResearch` at `~1.9×` VaR scale).

### Block-Bootstrap Monte Carlo (`10,000` Trade-Exact Paths, `$100k` Account)

| Risk Tier | Horizon | Median Equity (`P50`) | `P5 → P95` Equity | Median CAGR (`P5 → P95`) | Median Max DD (`P95` Tail) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **`1.0×` Base** | `1-Yr` (`12m`) | **`$121,263`** | `$103,270 → $144,044` | **`21.26%`** (`3.3% → 44.0%`) | `-5.41%` (`-9.81%`) |
| **`1.0×` Base** | `5-Yr` (`60m`) | **`$264,481`** | `$184,362 → $386,708` | **`21.47%`** (`13.0% → 31.1%`) | `-8.43%` (`-13.43%`) |
| **`1.0×` Base** | `11.83-Yr` (`142m`) | **`$1,010,578`** | `$578,945 → $1,789,806` | **`21.59%`** (`16.0% → 27.6%`) | **`-10.12%`** (`-15.22%`) |
| **`1.5×` Scaled** | `1-Yr` (`12m`) | **`$133,303`** | `$104,532 → $172,491` | **`33.30%`** (`4.5% → 72.5%`) | `-8.04%` (`-14.34%`) |
| **`1.5×` Scaled** | `5-Yr` (`60m`) | **`$421,649`** | `$245,096 → $745,493` | **`33.35%`** (`19.6% → 49.4%`) | `-12.41%` (`-19.45%`) |
| **`1.5×` Scaled** | `11.83-Yr` (`142m`) | **`$3,073,227`** | `$1,312,688 → $7,464,198` | **`33.57%`** (`24.3% → 44.0%`) | **`-14.82%`** (`-22.12%`) |

---

## 2. Overfitting Defense, `191`-Portfolio Placebo Suite & Selection Funnel

To falsify curve-fitting (`python scripts/run_10engine_overfitting_monkey_audit.py`), we tested **191 full `11.86`-year 10-engine portfolios** under identical spreads, swaps, and gap rules:
- **Exact Portfolio Statistical Significance (`N = 5,907`):** Weighted trade expectancy `+0.2759 R/trade` (`SE = 0.0376`), **`t = 7.34`**, **`p = 1.21e-13`**; `1,000`-path trade-order permutation `100% > $100k` (Median Max DD **`-9.31%`**, `P99 = -15.83%`).

| Validation Experiment (`2015–Nov 2026`, `10-Engine`) | `% Profitable` | Pers `1.0×` Med (`P10 → P90`) | Med CAGR / Max DD / Sharpe | Intraday-Constrained Net Med | Med Net R |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Master `10-Engine`** *(Exact Parquet)* | `100%` | **`$1,089,953`** | **`22.30%`** / `-10.81%` / **`1.99`** | **`$280,882`** | `+1,533.6 R` |
| **Test A — Local Jitter Around Rules** (`40×`, `±20–30%`) | **`100.0%` (`40/40`)** | **`$467,540`** (`$389k → $588k`) | **`13.84%`** / `-11.56%` / **`1.37`** (`Max 1.65`) | **`$187,632`** (`$168k → $208k`) | `+977.3 R` |
| **Test C — Random Params on Same Structure** (`50×`) | **`98.0%` (`49/50`)** | `$203,686` (`$129k → $306k`) | `6.18%` / `-16.89%` / `0.69` (`Max 1.22`) | `$98,123` (`$54k → $140k`) | `+422.2 R` |
| **Test B — `50/50` Coin-Flip Entries @ Exact Freq/SL/TP** (`50×`) | **`18.0%` (`9/50`)** | **`$67,430`** (`$50k → $104k`) | **`-3.26%`** / `-41.23%` / **`-0.35`** (`Max 0.24`) | `$16,235` (`-$1.9k → $44k`) | `-206.1 R` |
| **Test D — Blind Monkeys** (`50×`, Random TF/Dir/Algo) | **`28.0%` (`14/50`)** | **`$69,031`** (`$7.8k → $131k`) | **`-3.07%`** / `-45.52%` / **`-0.31`** (`Max 1.00`) | `$14,826` (`-$21k → $60k`) | `-274.0 R` |

- **Empirical `p-value = 0.0196`:** Our portfolio beats **`100.0%` (`150/150`)** of Coin-Flips, Random-Parameter Structural portfolios, and Blind Monkeys, while **`100%` (`40/40`)** of Local Jitters stay profitable (`$389k–$721k`). Because exact plateau-center selection (`22.30%`) outperforms the jitter median (`13.84%`), forward expectation is anchored around the `13%–16%` CAGR neighborhood plateau band.

![10-Engine Overfitting & Monkey Audit](artifacts/10engine_overfitting_monkey_audit.png)

### Cross-Asset Mean-Reversion Screening Funnel (`83,700` Grid Backtests × `49`-Cell Plateaus)
Across the remaining `5` markets (`15m–4h`, `16,740` configs per asset, enforcing 3-way split `PF > 1.02` + `49`-cell `Length × StdDev` plateau density):
- **Promoted (`Engine 9` & `Engine 10`):** **`XAUUSD 1H BB(30, 1.75) + SMA200`** (`26/49 = 53.1%` 3-way green, `7/9` center) & **`SPX500 4H BB(30, 2.50)`** (`13/49 = 26.5%`, `7/9` center) — both strengthen personal Sharpe (`1.88 → 1.99`) **and** reduce `1-hour` continuous daily drawdown risk (`Blown 3/0 → 2/0`).
- **Held Out Under Intraday Variance Budget (`11E` Variant — `DE40 4H BB(40, 2.25) Both 4RR`):** Passed its standalone `49`-cell plateau (`17/49 = 34.7%` 3-way green, `N=168`, `+30.0 R`, `PF 1.24`, `BB(30, 1.75) 3R = +60.0 R`), and as an **`11-Engine` uncapped institutional variant** lifts `1.0×` compounding to **`$1,139,255` (`22.76%` CAGR, `2.01` Sharpe, `-10.14%` Max DD)**. However, it was excluded from the unified `10E` production allocation because stacking a 4th MR engine pushed continuous `1-hour` floating daily drawdown to **`-$5,052`** (breaching the `-5.0%` intraday daily loss ceiling) and trimmed weighting (`0.075%`) lowered net constrained cash (`$162,357` vs `$168,792`).
- **Rejected (`JPXJPY`, `EURUSD`):** `JPXJPY` turned net negative under `20 pt` stressed friction (`0.98` median `49`-cell PF); `EURUSD` failed (`4/49–6/49` green, `0.93–0.98` stressed median PF after `-0.70p/-0.10p` `3×` Wed swaps).

![All-Asset Mean Reversion 49-Cell Plateaus](artifacts/all_assets_mr_plateaus.png)
![NQ Mean Reversion 3-Way Plateaus](artifacts/nq_mean_reversion_3way_plateaus.png)

---

## 3. Complete `10-Engine` Portfolio Architecture (`5,907` Trades)

| # | Engine | Market | Timeframe & Logic | Target R:R | Trades | Win Rate | Total R | Base Risk (`1.0×`) |
| :---: | :--- | :---: | :--- | :---: | :---: | :---: | :---: | :---: |
| **1** | **Gold Daily Manipulation** | `XAUUSD` | Daily outside bar + `20/50` EMA; 15m 50% limit (`72h`) | **`1:1.97 R`** | `234` | `44.0%` | **`+71.9 R`** | **`0.35% ($350)`** |
| **2** | **Dhairya `60/180` EMA** | `NQ` | `15m` Long-Only Trend; `2×ATR` min `5 pt` SL; `0.50 pt` fric | **`1:10.0 R`** | `684` | `13.3%` | **`+286.2 R`** | **`0.15% ($150)`** |
| **3** | **Gold `1H` EMA `5/35`** | `XAUUSD` | `1h` Long-Only Trend; 5-bar swing SL min `$2`; `400`-bar hold | **`1:4.0 R`** | `620` | `24.7%` | **`+148.9 R`** | **`0.15% ($150)`** |
| **4** | **DAX `15m` EMA `25/40`** | `DE40` | `15m` **Both-Dirs** Trend; `2×ATR` min `10 pt` SL; `2.0 pt` fric | **`1:8.0 R`** | `1,752` | `15.2%` | **`+459.6 R`** | **`0.15% ($150)`** |
| **5** | **SPX `4h` EMA `25/50`** | `SPX500` | `4h` Long-Only Trend; `2×ATR` min `2 pt` SL; `90`-bar hold | **`1:6.0 R`** | `142` | `38.7%` | **`+68.8 R`** | **`0.15% ($150)`** |
| **6** | **JPX `30m` EMA `5/15`** | `JPXJPY` | `30m` Long-Only Pure TP/SL; `2×ATR` min `20 pt` SL; `10 pt` fric | **`1:10.0 R`** | `648` | `12.7%` | **`+187.8 R`** | **`0.15% ($150)`** |
| **7** | **EURUSD `1H` EMA `30/50`** | `EURUSD` | `1h` **Both-Dirs** Pure TP/SL; Raw `$7/lot` + `3×` Wed Swaps | **`1:4.0 R`** | `751` | `24.1%` | **`+94.5 R`** | **`0.15% ($150)`** |
| **8** | **NQ `4H` BB `25/2.5` + `ADX<25`** *(MR)* | `NQ` | `4h` **Both-Dirs** `ADX<25` Range Fade; `2.5×ATR` SL; `300`-bar | **`1:3.0 R`** | `205` | `35.6%` | **`+84.4 R`** | **`0.15% ($150)`** |
| **9** | **Gold `1H` BB `30/1.75` + `SMA200`** *(MR)* | `XAUUSD` | `1h` **Both-Dirs** Band Snap-Back + Trend; `3×ATR` SL; `300`-bar | **`1:3.0 R`** | `554` | `31.0%` | **`+92.1 R`** | **`0.15% ($150)`** |
| **10** | **SPX `4H` BB `30/2.50` Both** *(MR)* | `SPX500` | `4h` **Both-Dirs** Band Snap-Back; `2.5×ATR` SL; `300`-bar | **`1:2.0 R`** | `317` | `38.2%` | **`+39.6 R`** | **`0.15% ($150)`** |

---

## 4. Monthly Compounding Performance (`1.0× Base` & `1.5× Scaled`, `2015–Nov 2026`)

### `1.0× Base` (`$100,000 → $1,089,953` | `22.30%` CAGR | `-10.81%` Max DD | `97/143` Positive Months)
| Year | Jan | Feb | Mar | Apr | May | Jun | Jul | Aug | Sep | Oct | Nov | Dec | **Yr Ret** | **End Equity** |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **2015** | -1.9% | +3.9% | +2.5% | +7.2% | +1.1% | -1.4% | +2.7% | +0.2% | -0.9% | +3.8% | +3.2% | -3.2% | **+18.2%** | `$118,181` |
| **2016** | -4.6% | +5.9% | +2.8% | +2.2% | +0.7% | +3.5% | +0.9% | +0.4% | -3.3% | -1.4% | +3.0% | +4.6% | **+15.1%** | `$136,047` |
| **2017** | +2.5% | -0.9% | +1.8% | +0.1% | -2.4% | +1.2% | +3.3% | +2.1% | +8.1% | +4.2% | +3.1% | -1.3% | **+23.8%** | `$168,369` |
| **2018** | +7.4% | -0.6% | -2.5% | +2.5% | -1.4% | +1.7% | -1.1% | +4.4% | +2.6% | -1.8% | +1.4% | +1.1% | **+14.0%** | `$191,910` |
| **2019** | +3.5% | +1.8% | +4.8% | +5.9% | -3.9% | +3.3% | +1.8% | -0.9% | +3.1% | +0.5% | -1.0% | +2.7% | **+23.3%** | `$236,634` |
| **2020** | +2.6% | +0.6% | -4.8% | +1.0% | +3.4% | +4.0% | +5.2% | +2.4% | -1.8% | -1.4% | +4.2% | +7.9% | **+25.0%** | `$295,896` |
| **2021** | +2.9% | +1.2% | +2.0% | -1.3% | +2.5% | -1.7% | +3.7% | +3.1% | +3.7% | -2.6% | +2.4% | -0.5% | **+16.1%** | `$343,681` |
| **2022** | -0.2% | +3.5% | +5.2% | -4.6% | -0.1% | +2.2% | -2.1% | +1.2% | **-6.2%** | -0.1% | -0.1% | +0.2% | **-1.6%** | `$338,055` |
| **2023** | +5.9% | +0.8% | +2.8% | +0.4% | +3.6% | +3.5% | +2.5% | +1.9% | +1.2% | -2.3% | +8.4% | -2.1% | **+29.5%** | `$437,662` |
| **2024** | +0.3% | -0.1% | +7.5% | +0.2% | +6.8% | +4.6% | **+12.3%** | +4.2% | +1.8% | +0.5% | -1.1% | -2.8% | **+38.6%** | `$606,450` |
| **2025** | +4.7% | -0.4% | -1.3% | +1.5% | +1.6% | +10.2% | -0.5% | +7.9% | +10.3% | +8.4% | +2.8% | -0.5% | **+53.6%** | `$931,541` |
| **2026** | +4.9% | -1.8% | -0.5% | +3.9% | +4.6% | -0.1% | -2.4% | +4.7% | -0.6% | +3.1% | +0.3% | — | **+17.0%** | **`$1,089,953`** |

---

## 5. Intraday Daily-Loss-Constrained Capital Mandate (`-5%` Daily / `-10%` Static Floor Stress Case)

To validate intraday tail safety under strict institutional risk mandates (`-$5,000` floating daily drawdown breach & `-$10,000` static equity floor per `$100k`, e.g., FundedNext Static 2-Step `21d/14d` schedule), we audited all `5,907` overlapping positions under **1-hour continuous mark-to-market MAE (`2015–Nov 2026`)**, **`3,063` rolling daily starts**, and **`5,000`-path trade-exact career Monte Carlo**:

| Allocation Policy (`Phase 1 / Phase 2 → Funded`) | `1h` Continuous Audit (`$100k` Net / MaxDayDrop) | Closed-Trade Hist Net (`$100k` / `$300k/mo`) | **5k Career MC Med** (`$300k/mo`) | `3,063`-Start Eval Pass Rate (`Med Days`) |
| :--- | :---: | :---: | :---: | :---: |
| **`V1` Safe Base** (`2.5× / 2.0× → 1.00×`) | **`$132,414`** (`65` chks, **`0/0` blows**, `-$4,688`) | `$191,294` (`$4,030/mo`, `1/0` blows) | `$186,662` (`$3,944/mo`) | `77.4%` (`88d`) |
| **`V2b-FloatSafe` ★** (`2.25× / 2.0× → 1.50×`) | **`$168,792`** (`79` chks, **`2/0` blows**, **`-$4,688`**) | **`$280,882`** (**`$5,918/mo`**, `5/0` blows) | **`$276,392`** (**`$5,839/mo`**) | **`81.0%`** (`98d`, `$616` avg cost) |
| **`V2b-Ref` / `V2d`** (`3.0–3.5× → 1.50–2.00×`) | — *(Closed-Trade Reference)* | `$294,525–$387,512` (`$6.2k–$8.2k/mo`) | `$282.6k–$378.9k` | `69.1%–63.7%` (`69d–62d`) |

- **`10,000`-Path MC Eval Pass Time (`V2b-FloatSafe`):** `83.7%` single-attempt pass rate (`42.0d` P1 Med + `27.5d` P2 Med = `82.6d` clean / `94.2d` w/ retries, `$598` mean fee).

![V2b Constrained Capital Monte Carlo](artifacts/v2b_final_blueprint_monte_carlo.png)

### The5ers High Stakes `$100K` (`2-Step Standard`) Exact Rules & Day-1 Runbook (`Rule B` + Month-End Scaling)
- **Exact Prop Rules:** Unlimited days | P1 `+8%` & P2 `+5%` (`>=3` profitable days `>= +0.5%` closed/day) | **`4%` Daily Loss (`-$4,000`)** from `00:00` `max(Balance, Equity)` | **`8%` Static Loss (`$92,000` floor)** | `$455` refundable fee (`+$40` P1 reward) | `14d` payouts (`80% → 100%` split, `$500` min, `$4,000` cap on `$100k` tier) | Scaling `+10%` cumulative net profit (`$100k → $500k`, withdrawals don't reset progress) | Strict **`±2 min`** high-impact news rule.
- **How to Run Starting Today (`mt5/ConfigE_10Engine_Master_EA.mq5 v4.10`):**
  1. Run 2–4w on a free The5ers MT5 Demo first to verify all 6 Market Watch symbols, `1:25` index margin, and Gold `StopsLevel`.
  2. Keep **`InpPropRuleMode = PROP_RULE_B`** (zero same-symbol or cross-index hedging), **`InpDailyMaxLossUsd = 3600`** (`$100k` tier), and **`InpUseNewsGuard = true` (`±5 min`)**; use **`Sweet` (`2.00× P1 → 1.50× P2 → 1.25× Funded`)** for fast passes (`110.2d` med clean / `133.3d` w/ retries, **`$316,577` `1H` / `$524,488` MC**) or **`Safe` (`1.50× → 1.25× → 1.00×`)** for `73.1%` real-time `1H` pass & `0` eval blows (`155.1d` med clean, **`$205,816` `1H` / `$460,754` MC**).
  3. **Take payouts ONLY at Month-End** once funded (not every 14 days) to keep intramonth DD cushion, and update `InpPropRefCapital` / `InpDailyMaxLossUsd` on each `+10%` scale-up (`$125k → $4,500`, `$150k → $5,400`, `$200k → $7,200`). Full month-by-month scaling ledger & cohorts: [`docs/THE5ERS_HIGH_STAKES_RULE_B.md`](docs/THE5ERS_HIGH_STAKES_RULE_B.md).

---

## 6. Production MetaTrader 5 Execution Engine & Reproducibility

- **Live Multi-Symbol MQL5 EA (`v4.10`, `0 errors, 0 warnings`):** [`mt5/ConfigE_10Engine_Master_EA.mq5`](mt5/ConfigE_10Engine_Master_EA.mq5) executes all 10 engines autonomously across broker symbol aliases (`USTEC/NAS100`, `DE40/DAX30/GER40`, `US500/SPX500/SP500`, `JP225/JPN225`, `XAUUSD`, `EURUSD`), enforces **`Rule B` anti-hedging** (no same-symbol or cross-index opposite trades), `±5 min` MT5 Economic Calendar news filtering, `GlobalVariable`-persisted `00:00 max(Balance, Equity)` daily circuit breaker (`-$3,600` default for The5ers `4%` daily limit), `OrderCalcMargin` check, and spread-to-SL rollover filtering.

```bash
pip install -r requirements.txt
python scripts/run_the5ers_rule_b_audit.py          # The5ers High Stakes + Rule B (1H Ledger, Cohorts & MC)
python scripts/run_full_portfolio_audit.py          # Unlevered 1x-4x compounding & constrained allocation tiers
python scripts/run_monthly_ledger.py                # 143-month return matrices & payout schedules
python scripts/run_monte_carlo_evals.py             # 10k Personal/Eval MC, 5k Career MC & 3,063 rolling starts
python scripts/run_friction_stress_test.py          # Heavy slippage stress & Leave-One-Engine-Out ablation
python scripts/run_stepping_risk_audit.py           # Static vs Pyramiding vs Two-Way volatility scaling
python scripts/run_forensic_robustness_audit.py     # Loss streaks, Outlier removal, OOS splits & Darwinex VaR
python scripts/run_10engine_overfitting_monkey_audit.py # 191-Portfolio Jitter, 50/50 Coin-Flip & Monkey Placebos
```

### Detailed Research Documentation
- **Zero-Illusion Backtesting Playbook ("Holy Grail" Anti-Hype Guide):** [`docs/BACKTESTING_HOLY_GRAIL.md`](docs/BACKTESTING_HOLY_GRAIL.md) — Step-by-step framework covering data hygiene, lookahead prevention, CFD overnight swap reality checks (`-41%` gross drag), MT5 Strategy Tester reconciliation, overfitting/plateau validation, and the 4-gate pre-live checklist.
- **The5ers High Stakes (`4%/8%`) Exact Rules, Day-1 Launch Runbook & Month-End Scaling Ledger (`Rule B`):** [`docs/THE5ERS_HIGH_STAKES_RULE_B.md`](docs/THE5ERS_HIGH_STAKES_RULE_B.md) — Includes pre-swap and real-CFD-swap numbers (`9E` swap-pruned **`$145,289` (`PF 1.25`, `1.30` Sharpe)** at `1.0×` / **`$246,452` MC Med** on `Sweet`).
- Forensic Audits, Overfitting & Darwinex VaR Benchmark: [`docs/FORENSIC_AUDIT_AND_ROBUSTNESS.md`](docs/FORENSIC_AUDIT_AND_ROBUSTNESS.md)
- Complete Strategy Specifications & `11E` Variant Note: [`docs/STRATEGY_RULES.md`](docs/STRATEGY_RULES.md)
- Transaction Costs, Overnight Swaps & Ablation Audits: [`docs/FRICTION_AND_COMMISSIONS.md`](docs/FRICTION_AND_COMMISSIONS.md)
- Constrained Intraday Risk Mandate (`-5%` Daily / `-10%` Floor): [`docs/PROP_FIRM_POLICY.md`](docs/PROP_FIRM_POLICY.md)
- Full 143-Month Personal & Mandate Return Ledgers (`1.0×`, `1.5×`, `V1–V2d`): [`docs/MONTHLY_LEDGER_2015_2026.md`](docs/MONTHLY_LEDGER_2015_2026.md)
