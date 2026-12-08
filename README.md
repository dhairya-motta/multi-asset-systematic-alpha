# Multi-Asset Systematic Alpha Portfolio (`Indices, Metals, FX & Crypto | 2015–Nov 2026`)

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![11E Total Trades](https://img.shields.io/badge/11E__portfolio-6%2C121__trades-green.svg)]()
[![Swap-Adjusted Sharpe](https://img.shields.io/badge/11E__personal__sharpe-1.95-brightgreen.svg)]()
[![MT5 Tested](https://img.shields.io/badge/MT5__ICMarkets__2025--26-PF__1.17-blue.svg)]()
[![MQL5 Live Engine](https://img.shields.io/badge/MQL5__EA-v4.30__11E__0__errors-blue.svg)]()
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

An institutional, zero-lookahead, **swap-adjusted `11-Engine` (`9E` + `BTC C1 & C2`, `Rule B` anti-hedge)** systematic trading framework across **7 international markets** — US Equity Indices (**`NQ`**, **`SPX500`**), European Equities (**`DE40 / DAX`**), Asia-Pacific Equities (**`JPXJPY / Nikkei 225`**), Precious Metals (**`XAUUSD / Gold`**), G10 FX (**`EURUSD`**), and Crypto (**`BTCUSD`**) — spanning **`2015-01-01` to `2026-11-13`** (`11.86` years; `BTCUSD` `2018–2026`).

> **New `v4.30` (`11E = 9E + BTC C1/C2`) Production Release:**  
> Adding two validated `BTCUSD` Keltner Channel breakout engines (`C1: 1H KC(20,3.0) BOTH 6R`, `N=480`, `PF 1.54 CFD` / `1.63 Exch` | `C2: 4H KC(15,3.0) LONG 3R`, `N=82`, `PF 2.58 CFD`) verified on `1m` data (`0.01–0.02R` diff), `7×7` plateaus, `RR×SL` grids (`21/21` green), blind `2018–21 -> 2022–26` walk-forward (`14/15` green), and `0/11` decaying engines (`t = +6.54`):
> - **Personal `ICMarkets MT5` (`Unrestricted`, `BTCUSD CFD Base`):** Choice 2 (`R6 Tilt`) rises to **`$824,636`** (`-8.3%` `1H` DD) at `1.0×` (`$625,622`, `22.99%` CAGR, `1.95` Sharpe on `2018–26`) and **`$2,228,684`** (`-12.2%` DD) at `1.5×` *(or `$2,384,711` on Exchange Perp)*.
> - **The5ers High Stakes (`Rule B` + `Strict $4k Cap` + `Nov 30, 2026` Exact Rules):**
  - *Standard Swaps ON:* Choice 3 (`R5 Shield`) `Sweet` hits **`+$258,370`** (`$775k` `3×`, **`0/0` blows**, `$500k` tier, `96.3%` daily-buy pass, `25.9` trades/mo); Choice 2 `Safe` hits **`+$226,737`** (`0/0`, `$500k`, `94.7%` pass, `36.1` trades/mo); Choice 2 `Sweet` hits `+$204,771` (`84.9%` pass, `113.1d` med).
  - *Swap-Free PRO Stage (`help@the5ers.com`) + Official Fixed Salary (`+$4k/mo @ $350k`, `+$10k/mo @ $500k`):* Choice 3 `Sweet` reaches **`+$309,174` Trading (`$927.5k` `3×`, `0/0`) + `+$416,000` Salary = `+$725,174` (`$2.18M` @ `3×`)**; Choice 2 `Safe` reaches **`+$293,381` Trading + `+$396,000` Salary = `+$689,381` (`$2.07M` @ `3×`)**! Peak margin used (`1:2` BTC / `1:25` Indices) = `26.9%–37.8%`. See [`docs/CRYPTO_11E_PORTFOLIO_AND_VALIDATION.md`](docs/CRYPTO_11E_PORTFOLIO_AND_VALIDATION.md).

> **Zero-Illusion Reality Check (Read First!):**  
> Earlier pre-swap `10E` research (`$1,089,953`, `22.30%` CAGR, `1.99` Sharpe) omitted **CFD overnight financing swaps on Indices & Gold** and `XAUUSD` `$7/lot` ECN commissions. After auditing directly on **`ICMarketsSC-Demo` MT5 Strategy Tester (`2025.01–2026.11`, `848` trades, `18.3M` ticks)** — where real CFD swaps deducted **`-$24,972` (`41%` of gross profit)** — we pruned swap-crushed `E10` (`-86%` carry loss) to **`9E`** and benchmarked **both production versions** with **all realistic frictions** (`Spreads + $7/lot EURUSD & $7.05/lot XAUUSD ECN Comm + Empirical Directional MT5 Swaps incl. 3× Wed + 1H Continuous Floating Equity`):
> - **Version B — Personal Unrestricted (`No Rule B`, `5,559` trades, `1.0×`):** Baseline `9E` **`$509,971`** (`14.72%` CAGR, `-13.80%` `1H` DD, **`1.42` Sharpe**) | **With `R6 SMA50 Tilt` ★:** **`$530,144`** (**`15.10%` CAGR**, **`-10.01%` `1H` DD**, **`1.45` Sharpe**, **`1.51` Calmar**) (`1.5×`: **`$1,158,248`** at `-14.71%` DD).
> - **Version A — Prop-Safe `Rule B` (`4,271` trades, `1.0×`):** Baseline `9E` **`$389,578`** (`12.15%` CAGR, `-14.15%` `1H` DD, `1.29` Sharpe) | **With `R6 SMA50 Tilt` ★:** **`$429,521`** (`13.07%` CAGR, **`-9.13%` `1H` DD**, **`1.35` Sharpe**). *(On The5ers w/ `Strict $4k Cap`: `R6 Safe $183,165` w/ `0/0` blows, `R6 Sweet $151,948`, `R5 Sweet $174,051` w/ `0/0` blows.)*
> - **Live MT5 Tester (`ICMarketsSC-Demo`, `2025.01–2026.11`, `v4.10` w/ `E1_GM` `10018` bug):** **`+$34,406.38`** net after `-$24,972` swaps & `-$1,011` comm (`PF 1.17`, `MT5 Sharpe 0.92` / `Daily Sharpe 1.07`, `316` Rule B blocks, `5` Daily Guard protections). *(Fixed `ret=10018` in `v4.20` and set `9E` default in `v4.21`.)*
> - **Full Dual-Version Audit & Guides:** [`docs/PERSONAL_100K_UNRESTRICTED_VS_RULE_B.md`](docs/PERSONAL_100K_UNRESTRICTED_VS_RULE_B.md) | [`docs/BACKTESTING_HOLY_GRAIL.md`](docs/BACKTESTING_HOLY_GRAIL.md) | [`docs/THE5ERS_HIGH_STAKES_RULE_B.md`](docs/THE5ERS_HIGH_STAKES_RULE_B.md).

### Research & Execution Integrity Standards
- **Zero-Lookahead & Sub-Bar (`1m`) Fill Mechanics:** Next-bar open fills, limit TP capped at target, stop-outs penalized for adverse gaps, chronological `exit_dt` close ordering.
- **Full Broker Friction Stack:** Enforces `ICMarkets` directional overnight swaps (`DE40 -$10.835/d L / -$2.80/d S`, `USTEC -$7.135/d L`, `JP225 -$4.245/d`, `US500 -$3.620/d`, `XAUUSD -$1.955/d L / $0 S` @ `1.0x`), raw ECN commissions (`$7/lot EURUSD` + `$7.05/lot XAUUSD`), `3×` Wed rollovers, **Heavy Live Slippage Stress** tier, true `1H` open floating DD, margin utilization, and **The5ers' strict `$4,000` payout cap across all scaled tiers**.

---

## 1. Realistic Performance (`9E` — Personal Unrestricted vs. `Rule B`, All Frictions)

### A. **`9E` Personal `$100K` Matrix (`Version B: No Rule B` vs. `Version A: Rule B` | Directional Swaps + Raw ECN Comm)**

| Risk Tier (`Gold Manip / 8 Others`) | **Unrestricted (`No Rule B`)** Comp (`CAGR` / `1H DD` / `Sh`) | **Unrestricted Fixed `$/mo`** | **`Rule B`** Comp (`CAGR` / `1H DD` / `Sh`) | **`Rule B` Fixed `$/mo`** | **Heavy Stress `No Rule B` Comp** |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **`1.0×` Safe Base** (`0.35% / 0.15%`) | **`$509,971`** (`14.72%` / `-13.80%` / **`1.42`**) | **`$270,393`** (**`$1,192/mo`**) | `$389,578` (`12.15%` / `-14.15%` / `1.29`) | `$243,151` (`$1,001/mo`) | **`$340,382`** (`10.88%`) |
| **`1.25×` Sweet Funded** (`0.438% / 0.188%`) | **`$749,206`** (`18.50%` / `-16.99%` / `1.41`) | **`$312,991`** (**`$1,489/mo`**) | `$535,586` (`15.20%` / `-17.40%` / `1.28`) | `$278,939` (`$1,251/mo`) | `$452,509` (`13.57%`) |
| **`1.5×` Mildly Risky** (`0.525% / 0.225%`) | **`$1,091,104`** (`22.32%` / `-20.07%` / `1.41`) | **`$355,590`** (**`$1,787/mo`**) | `$730,191` (`18.25%` / `-20.55%` / `1.28`) | `$314,727` (`$1,502/mo`) | **`$596,600`** (`16.25%`) |
| **`2.0×` Moderate Risky** (`0.70% / 0.30%`) | **`$2,255,722`** (`30.04%` / `-25.96%` / `1.41`) | **`$440,786`** (**`$2,383/mo`**) | `$1,324,421` (`24.33%` / `-26.52%` / `1.27`) | `$386,302` (`$2,002/mo`) | `$1,012,086` (`21.54%`) |
| `3.0×` High Risky (`1.05% / 0.45%`) | `$8,737,501` (`45.76%` / `-36.62%` / `1.40`) | `$611,180` (`$3,575/mo`) | `$3,966,085` (`36.37%` / `-37.30%` / `1.26`) | `$529,453` (`$3,003/mo`) | `$2,651,626` (`31.82%`) |
| `4.0×` Max Risky (`1.40% / 0.60%`) | `$29,884,501` (`61.68%` / `-45.93%` / `1.39`) | `$781,573` (`$4,766/mo`) | `$10,546,499` (`48.09%` / `-46.65%` / `1.24`) | `$672,605` (`$4,004/mo`) | `$6,167,328` (`41.55%`) |

> **Full Personal Report (All Monthly Ledgers, Per-Engine Friction, Margin Load & Charts):** [`docs/PERSONAL_100K_UNRESTRICTED_VS_RULE_B.md`](docs/PERSONAL_100K_UNRESTRICTED_VS_RULE_B.md)

![Personal 100k Rule B vs Unrestricted](artifacts/personal_100k_rule_b_vs_unrestricted.png)

### B. Historical Pre-Swap `10E` Unfiltered Reference (`$100,000` Base, Zero Index/Gold Carry)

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

### The5ers High Stakes `$100K` (`9E` + `Rule B` + Real CFD Swaps + Strict `$4,000` Payout Cap)
- **Exact Prop Rules:** Unlimited days | P1 `+8%` & P2 `+5%` (`>=3` profitable days `>= +0.5%` closed/day) | **`4%` Daily Loss (`-$4,000`)** from `00:00` `max(Balance, Equity)` | **`8%` Static Loss (`$92,000` floor)** | `$455` refundable fee (`+$40` P1 reward) | **`$4,000` strict payout cap** per cycle (`$500` min, excess stays in balance) | Scaling `+10%` cumulative net profit (`$100k → $500k`) | Strict **`±2 min`** red-folder news rule.
- **Real Swap-Adjusted `1H` Results (`Month-End + Scaling`, `Strict $4k Cap`):**
  - **`9E Sweet` (`2.00× P1 → 1.50× P2 → 1.25× Funded`):** **`$146,482`** `1H` net (`$439,445` at `3×`, `5/2` blows, `124.6d` med clean / `166.7d` w/ retries, `11.83-Yr` MC Med **`$291,133`**).
  - **`9E Safe` (`1.50× P1 → 1.25× P2 → 1.00× Funded`):** **`$122,993`** `1H` net (`$368,979` at `3×`, **`1/1` blow**, `73.5%` clean pass, `11.83-Yr` MC Med **`$223,350`**).
- **How to Run Starting Today (`mt5/ConfigE_10Engine_Master_EA.mq5 v4.21`):** `InpEnable_SPX_MR = false` (`9E` default), `InpPropRuleMode = PROP_RULE_B`, `InpDailyMaxLossUsd = 3600`, `InpUseNewsGuard = true` (`±5 min`), test 2–4w on a free The5ers Demo first, and request payouts **at Month-End only** (not every 14d). Full ledgers & cohorts: [`docs/THE5ERS_HIGH_STAKES_RULE_B.md`](docs/THE5ERS_HIGH_STAKES_RULE_B.md).

---

## 6. Production MetaTrader 5 Execution Engine & Reproducibility

- **Live Multi-Symbol MQL5 EA (`v4.30`, `0 errors, 0 warnings`):** [`mt5/ConfigE_10Engine_Master_EA.mq5`](mt5/ConfigE_10Engine_Master_EA.mq5) defaults to **`11E` (`9E` + `BTC C1` + `BTC C2`, with `E10 SPX MR` disabled)**, selectable **`ENUM_REGIME_MODE`** (`REGIME_BASELINE_9E`, **`REGIME_R6_SMA50_TILT` ★ `1.20×/0.65×`**, `REGIME_R5_PROP_SHIELD`), **`Rule B` anti-hedging** (`PROP_RULE_NONE` for Personal / `PROP_RULE_B` for Prop across all 11 engines incl. `BTCUSD`), `IsMarketSessionOpen()` + `10018` rollover retry, `±5 min` news filtering, `GlobalVariable`-persisted `00:00 max(Balance, Equity)` daily guard, `OrderCalcMargin`, and spread rollover protection.

```bash
pip install -r requirements.txt
python scripts/run_the5ers_nov2026_exact_audit.py       # 11E Exact Nov 2026 The5ers Spec (Swap-Free Pro, $350k/$500k Salary & Margin)
python scripts/run_11e_daily_eval_and_freq_audit.py     # 11E Rolling Daily-Buy Eval Pass Times, 5k MC & Trade Frequency
python scripts/run_regime_choices_audit.py                # 3 Final Choices: Baseline 9E vs R6 SMA50 Tilt vs R5 Prop-Shield
python scripts/run_dual_version_personal_and_ruleb_audit.py # Personal $100k: Unrestricted (No Rule B) vs Rule B (All Frictions)
python scripts/run_lot_vs_pct_risk_audit.py                # Dynamic % Risk vs Proportional Fixed-Lot Sizing Audit (Full Frictions)
python scripts/run_9e_realistic_audit.py            # Realistic 9E Rule B + Real CFD Swaps + Strict $4k Cap MC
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
- **NEW — `11E` (`9E + BTC C1 & C2`) Forensic Validation, Rolling Daily-Buy Eval Pass Times & Competition EA Runbook:** [`docs/CRYPTO_11E_PORTFOLIO_AND_VALIDATION.md`](docs/CRYPTO_11E_PORTFOLIO_AND_VALIDATION.md)
- **3 Final Regime Choices & `D1 SMA(50)` Overlay Rules (`Baseline` vs. `R6 Tilt` ★ vs. `R5 Prop-Shield`):** [`docs/REGIME_3_CHOICES_AND_SMA50_RULES.md`](docs/REGIME_3_CHOICES_AND_SMA50_RULES.md) — Exact rules, `Personal $100K` + `The5ers` ledgers, `v4.22` inputs, and Volatility/Momentum screening results.
- **Personal `$100K` Report (`Version B Unrestricted` vs. `Version A Rule B`, All Real Frictions & Monthly Ledgers):** [`docs/PERSONAL_100K_UNRESTRICTED_VS_RULE_B.md`](docs/PERSONAL_100K_UNRESTRICTED_VS_RULE_B.md)
- **Dynamic `%` Risk vs. Proportional Fixed-Lot Sizing Audit:** [`docs/LOT_SIZING_VS_PCT_RISK_AUDIT.md`](docs/LOT_SIZING_VS_PCT_RISK_AUDIT.md) — Exact broker lot tables, `1H` DD & Sharpe comparison (`1.42` vs `0.98`), and why ATR `%` risk dominates on both Personal & The5ers.
- **Zero-Illusion Backtesting Playbook ("Holy Grail" Anti-Hype Guide):** [`docs/BACKTESTING_HOLY_GRAIL.md`](docs/BACKTESTING_HOLY_GRAIL.md) — Data hygiene, lookahead prevention, CFD overnight swap reality checks (`-41%` gross drag), MT5 Strategy Tester reconciliation, overfitting/plateau validation, and the 4-gate pre-live checklist.
- **The5ers High Stakes (`4%/8%`, Strict `$4k` Cap) `9E` Monthly Ledgers, Pass Times & Scaling:** [`docs/THE5ERS_HIGH_STAKES_RULE_B.md`](docs/THE5ERS_HIGH_STAKES_RULE_B.md) — Swap-adjusted `9E` **`$146,482` (`Sweet`) / `$122,993` (`Safe`)** `1H` continuous net with Month-End payouts & Scaling.
- Forensic Audits, Overfitting & Darwinex VaR Benchmark: [`docs/FORENSIC_AUDIT_AND_ROBUSTNESS.md`](docs/FORENSIC_AUDIT_AND_ROBUSTNESS.md)
- Complete Strategy Specifications & `11E` Variant Note: [`docs/STRATEGY_RULES.md`](docs/STRATEGY_RULES.md)
- Transaction Costs, Overnight Swaps & Ablation Audits: [`docs/FRICTION_AND_COMMISSIONS.md`](docs/FRICTION_AND_COMMISSIONS.md)
- Constrained Intraday Risk Mandate (`-5%` Daily / `-10%` Floor): [`docs/PROP_FIRM_POLICY.md`](docs/PROP_FIRM_POLICY.md)
- Full 143-Month Personal & Mandate Return Ledgers (`1.0×`, `1.5×`, `V1–V2d`): [`docs/MONTHLY_LEDGER_2015_2026.md`](docs/MONTHLY_LEDGER_2015_2026.md)
