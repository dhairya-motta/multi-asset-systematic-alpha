# Multi-Asset Systematic Alpha Portfolio (`Indices, Metals, FX & Crypto | 2015–Nov 2026`)

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![11E Active Engines](https://img.shields.io/badge/11E__portfolio-9E__%2B__BTC__C1%2FC2-green.svg)]()
[![Swap-Adjusted Sharpe](https://img.shields.io/badge/11E__personal__sharpe-1.95-brightgreen.svg)]()
[![MT5 Tested](https://img.shields.io/badge/MT5__ICMarkets__2025--26-PF__1.17-blue.svg)]()
[![MQL5 Live Engine](https://img.shields.io/badge/MQL5__EA-v4.30__11E__0__errors-blue.svg)]()
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

An institutional, zero-lookahead, **swap-adjusted `11-Engine` (`9E` + `BTC C1 & C2`, `Rule B` anti-hedge)** systematic trading framework across **7 international markets** — US Equity Indices (**`NQ`**, **`SPX500`**), European Equities (**`DE40 / DAX`**), Asia-Pacific Equities (**`JPXJPY / Nikkei 225`**), Precious Metals (**`XAUUSD / Gold`**), G10 FX (**`EURUSD`**), and Crypto (**`BTCUSD`**) — spanning **`2015-01-01` to `2026-11-13`** (`11.86` years; `BTCUSD` `2018–2026`).

> **Headline Production Results (`v4.30` — All 11 Engines = `9E + BTC C1 + BTC C2`, `% Risk` Only, Real Broker Frictions & Swaps):**
> - **Personal Account (`ICMarkets MT5`, `Unrestricted`, `BTCUSD CFD Base 20%/yr`):** **Choice 2 (`R6 SMA50 Tilt` ★)** grows `$100,000 → $824,636` at `1.0×` (`19.46%` CAGR, **`-8.33%` `1H` Floating DD**, **`12/12` profitable years**, `1.74` Sharpe, `2.34` Calmar; `2018–26` overlap: `22.99%` CAGR, **`1.95` Sharpe**; `1.5×`: **`$2,228,684`** at `-12.2%` DD — or **`$2,384,711`** on Crypto Exchange Perp).
> - **Prop Account (`The5ers High Stakes`, `Rule B` + `Nov 30, 2026` Exact Rules + `Strict $4k` Cap):**
>   - *Standard Swaps ON:* **Choice 3 (`R5 Shield`) `Sweet`** hits **`+$258,370`** (`+$775.1k` on `3×`, **`0/0` blows**, `$500k` tier, `96.3%` daily-buy pass, `25.9` trades/mo); **Choice 2 `Safe`** hits **`+$226,737`** (`+$680.2k` `3×`, **`0/0` blows**, `$500k`, `94.7%` pass, `36.1` trades/mo).
>   - *Swap-Free PRO Stage (`help@the5ers.com`) + Official Fixed Salary (`+$4k/mo @ $350k`, `+$10k/mo @ $500k`):* **Choice 3 `Sweet`** reaches **`+$309,174` Trading (`+$927.5k` `3×`, `0/0`) + `+$416,000` Salary = `+$725,174` (`+$2.18M` @ `3×`)**; **Choice 2 `Safe`** reaches **`+$293,381` Trading + `+$396,000` Salary = `+$689,381` (`+$2.07M` @ `3×`)**! Peak margin used (`1:2` BTC / `1:25` Indices) = `26.9%–37.8%`.
> - **Full `11E` & Crypto Audit Report:** [`docs/CRYPTO_11E_PORTFOLIO_AND_VALIDATION.md`](docs/CRYPTO_11E_PORTFOLIO_AND_VALIDATION.md) | [`docs/STRATEGY_RULES.md`](docs/STRATEGY_RULES.md) | [`docs/THE5ERS_HIGH_STAKES_RULE_B.md`](docs/THE5ERS_HIGH_STAKES_RULE_B.md).

---

## 1. Complete `11-Engine` Portfolio Architecture (`9E + BTC C1 & C2 | E10 Disabled`)

All **11 active strategies** run inside [`mt5/ConfigE_10Engine_Master_EA.mq5`](mt5/ConfigE_10Engine_Master_EA.mq5) (**`v4.30`**, `0 errors, 0 warnings`) using dynamic **`ATR`-normalized `% Risk`** (`0.35%` `E1` / `0.15%` `E2–E9, C1, C2` at `1.0×`). Every entry executes strictly at the open of bar `[i]` from signals on completed bar `[i-1]` (`1m` verified on FX/Gold/Indices; `1m` & `5m` verified on Crypto).

| # | Strategy Engine | Market | Timeframe & Entry Rule | SL (`ATR` / Min) | Target R:R | Trades (`WR%`) | Net R (Post-Swap/Cost) | Base Risk (`1.0×`) |
| :---: | :--- | :---: | :--- | :---: | :---: | :---: | :---: | :---: |
| **E1** | **Gold Daily Manipulation** | `XAUUSD` | `D1` outside bar + `20/50` EMA; `50%` limit (`72h` exp) | Bar Extreme (`$0.50`) | **`1:1.97 R`** | `234` (`44.0%`) | **`+67.6 R`** *(t=3.00)* | **`0.35% ($350)`** |
| **E2** | **NQ `15m` EMA `60/180`** | `NQ` | `15m` Long-Only `EMA(60) > EMA(180)` crossover | `2.0× ATR` (`5.0 pt`) | **`1:10.0 R`** | `684` (`13.3%`) | **`+207.2 R`** *(t=2.18)* | **`0.15% ($150)`** |
| **E3** | **Gold `1H` EMA `5/35`** | `XAUUSD` | `1h` Long-Only `EMA(5) > EMA(35)` (`400`-bar max) | 5-bar Swing (`$2.00`) | **`1:4.0 R`** | `620` (`24.7%`) | **`+148.2 R`** *(t=2.78)* | **`0.15% ($150)`** |
| **E4** | **DAX `15m` EMA `25/40`** | `DE40` | `15m` Both-Dirs `EMA(25)/EMA(40)` (`960`-bar max) | `2.0× ATR` (`10.0 pt`) | **`1:8.0 R`** | `1,752` (`15.2%`) | **`+313.2 R`** *(t=2.38)* | **`0.15% ($150)`** |
| **E5** | **SPX `4H` EMA `25/50`** | `SPX500` | `4h` Long-Only `EMA(25) > EMA(50)` (`90`-bar max) | `2.0× ATR` (`2.0 pt`) | **`1:6.0 R`** | `142` (`38.7%`) | **`+33.2 R`** *(t=1.40)* | **`0.15% ($150)`** |
| **E6** | **JPX `30m` EMA `5/15`** | `JPXJPY` | `30m` Long-Only `EMA(5) > EMA(15)` pure TP/SL | `2.0× ATR` (`20.0 pt`) | **`1:10.0 R`** | `649` (`12.7%`) | **`+71.7 R`** *(t=0.80)* | **`0.15% ($150)`** |
| **E7** | **EURUSD `1H` EMA `30/50`** | `EURUSD` | `1h` Both-Dirs `EMA(30)/EMA(50)` pure TP/SL | `2.0× ATR` (`3.0 pip`) | **`1:4.0 R`** | `751` (`24.1%`) | **`+94.5 R`** *(t=1.62)* | **`0.15% ($150)`** |
| **E8** | **NQ `4H` BB `25/2.5` (`MR`)** | `NQ` | `4h` Both-Dirs `ADX<25` + `Close < LoBB / > HiBB` (`300`-bar) | `2.5× ATR` (`5.0 pt`) | **`1:3.0 R`** | `195` (`35.6%`) | **`+41.7 R`** *(t=1.60)* | **`0.15% ($150)`** |
| **E9** | **Gold `1H` BB `30/1.75` (`MR`)** | `XAUUSD` | `1h` Both-Dirs BB snap-back + `SMA(200)` (`300`-bar) | `3.0× ATR` (`$2.00`) | **`1:3.0 R`** | `532` (`31.0%`) | **`+68.4 R`** *(t=1.63)* | **`0.15% ($150)`** |
| **C1** | **BTC `1H` Keltner (`20, 3.0`)** ★ | `BTCUSD` | `1h` **Both-Dirs** `Close` breaks `EMA(20) ± 3.0×ATR(14)` | `2.0× ATR` (`0.25%`) | **`1:6.0 R`** | `480` (`24.0%`) | **`+230.2 R`** *(CFD, t=3.56)* | **`0.15% ($150)`** |
| **C2** | **BTC `4H` Keltner (`15, 3.0`)** ★ | `BTCUSD` | `4h` **Long-Only** `Close` breaks `EMA(15) + 3.0×ATR(14)` | `2.0× ATR` (`0.25%`) | **`1:3.0 R`** | `82` (`50.0%`) | **`+72.1 R`** *(CFD, t=3.97)* | **`0.15% ($150)`** |
| *Off* | *E10 SPX `4H` BB `30/2.50`* | *SPX500* | *Disabled (`InpEnable_SPX_MR = false`): `-86%` CFD swap drag; `11E` > `12E` even Swap-Free* | — | *1:2.0 R* | *317* | *—* | *0.00% (Off)* |

> **3 Selectable `D1 SMA(50)` Portfolio Choices (`ENUM_REGIME_MODE` in `v4.30`):**  
> - **Choice 1 (`Baseline 9E` + `C1+C2`):** `1.00×` on all `11` engines (`Personal 1.0×`: `$792,410`, `-10.9%` DD).  
> - **Choice 2 (`R6 SMA50 Tilt` ★):** Scales `E1–E7` Trend/Breakout trades to **`1.20×`** aligned with `D1_Close[1] > D1_SMA50[1]` and **`0.65×`** counter (`E8–E9` & `C1–C2` stay `1.00×`). **Best overall for Personal (`$824,636` `1.0×` / `$2.23M` `1.5×`) & The5ers `Safe` (`0/0` blows).**  
> - **Choice 3 (`R5 Prop-Shield` ★ for `Sweet` Prop):** Skips counter-`SMA50` `E1–E7` trades (`0.00×`), keeps `E1–E7` aligned (`1.00×`), `E8–E9` (`1.00×`), and **`C1–C2` (`1.00×`)**. **Delivers `96.3%` first-try daily-buy pass & `0/0` blows at `2.00×` P1 sizing (`+$258.4k` Standard / `+$309.2k` Swap-Free / `+$725.2k` w/ Salary)!**

---

## 2. Clean 2-Account Matrix (`11E = 9E + C1 + C2`, Real Swaps, Commissions & `1H` DD)

### A. Personal Account (`ICMarkets MT5`, `Unrestricted`, `BTCUSD CFD Base 20%/yr`)
| Portfolio Choice (`+ C1 + C2` on `BTCUSD` `0.15%` Base Risk) | `2018–26` `1.0×` (`CAGR / 1H DD / Sh`) | `2015–26` `1.0× %` (`1H DD`) | `2015–26` `1.5× %` (`1H DD`) | *(If Crypto on Binance/Bybit `1.5×`)* |
| :--- | :---: | :---: | :---: | :---: |
| **Choice 1: `Baseline 9E + C1 + C2`** | `$603,736` (`22.50% / -10.9% / 1.91`) | `$792,410` (`-10.9%`) | `$2,094,580` (`-15.9%`) | `$2,241,114` (`-15.3%`) |
| **Choice 2: `R6 Tilt ★ + C1 + C2`** | **`$625,622` (`22.99% / -8.1% / 1.95`)** | **`$824,636` (`-8.3%`)** | **`$2,228,684` (`-12.2%`)** | **`$2,384,711` (`-12.2%`)** |
| **Choice 3: `R5 Prop-Shield + C1 + C2`** | `$405,497` (`17.12% / -6.2% / 1.86`) | `$502,625` (`-6.2%`) | `$1,086,778` (`-9.1%`) | `$1,163,550` (`-9.0%`) |

### B. Prop Account (`The5ers High Stakes`, `Rule B`, `Nov 30, 2026` Exact Rules + Rolling Daily Pass Time)
*(Includes `$4/lot` FX, `$0` Indices w/ `X3` weekend swaps, `0.004%` RT Gold, `0.17%` RT BTC, exact `min(Midnight Bal, Midnight Eq) - PrevDayBal >= 0.5%` profitable day rule, and `1:2` BTC / `1:25` Index margin tracker.)*

| Choice (`11E`, `Rule B`) | Preset (`P1/P2->Fd`) | Trades/Weekday (`/mo`) | Bought Every Day (`2,135d`) Clean% (`Med` / `Retry Med`) | Peak Margin | **Standard Swaps ON** (`3×` Accts, Blows, Tier) | **Swap-Free PRO** (`$4k` Cap, `3×`) | **Swap-Free PRO + Salary (`$350k/$500k`)** |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Choice 3 (`R5 Shield`) ★** | **`Sweet` (`2.00/1.50->1.25`)** | `1.14` (`25.9/mo`) | **`96.3%`** (`152.2d` / `156.6d`) | **`30.4%`** | **`+$258,370`** (`+$775.1k`, **`0/0`**, `$500k`) | **`+$309,174`** (`+$927.5k`, **`0/0`**) | **`+$725,174`** (`+$2.18M` @ `3×`) |
| **Choice 2 (`R6 Tilt`) ★** | **`Safe` (`1.50/1.25->1.00`)** | `1.59` (`36.1/mo`) | **`94.7%`** (`166.8d` / `169.7d`) | **`30.5%`** | **`+$226,737`** (`+$680.2k`, **`0/0`**, `$500k`) | **`+$293,381`** (`+$880.1k`, **`0/0`**) | **`+$689,381`** (`+$2.07M` @ `3×`) |
| Choice 2 (`R6 Tilt`) | `Sweet` (`2.00/1.50->1.25`) | `1.59` (`36.1/mo`) | `84.9%` (**`113.1d`** / `124.7d`) | `37.8%` | `+$204,771` (`+$614.3k`, `3/2`, `$450k`) | `+$243,593` (`+$730.8k`, `3/2`) | `+$439,593` (`+$1.32M` @ `3×`) |
| Choice 3 (`R5 Shield`) | `Safe` (`1.50/1.25->1.00`) | `1.14` (`25.9/mo`) | **`99.1%`** (`201.5d` / `201.5d`) | `26.9%` | `+$207,895` (`+$623.7k`, `1/0`, `$450k`) | `+$270,610` (`+$811.8k`, `1/0`) | `+$548,610` (`+$1.65M` @ `3×`) |

---

## 3. Anti-Overfitting, Edge Decay & Time-of-Day Spread Verification

1. **`7×7` Neighborhood Plateaus & `RR × SL` Grids (`C1` & `C2`):** Under `CFD_BASE` (`20%/yr` swaps), **`40/48` (`83.3%`)** neighbors around `C1` stay green (`Med PF 1.40`) and **`40/40` (`100%`)** around `C2` stay green (`Med PF 1.80`). Across **`21 / 21`** `SL × RR` variations (`1.5×–2.5× ATR` × `2R–10R`), **`C1` (`PF 1.11–1.59`)** and **`C2` (`PF 1.95–3.08`)** stay profitable everywhere (`100/100` beat random monkeys). ![Crypto 7x7 Heatmaps](artifacts/crypto_6strat_heatmaps.png)
2. **True Zero-Peek Blind Walk-Forward (`Train ONLY 2018–2021` -> `Test Blind 2022–2026`):** **`14 / 15` (`93.3%`)** top picks frozen purely from `2018–2021` stayed profitable in unseen `2022–2026` (`Med Blind Test PF 1.34`; `C2` ranked `#5/576` in `2018–21` and earned **`PF 2.24 / +34.9 R`** in `2022–26`). `1m` vs `5m` verification (`2024–26`, `1.49M` 1m bars): `+0.01 R` diff on `C1`, `+0.02 R` diff on `C2`.
3. **Mathematical Edge Decay (`0 / 11` Decaying Engines):** OLS `R/yr` slopes show zero significant decay (`p < 0.05`) across all 11 strategies. Portfolio `11E` (`N = 6,121`) averages **`+0.239 R/trade` (`t = +6.54, p < 0.001`)**, strengthening from `+0.192 R` (`<2024`) to **`+0.368 R` (`2024–2026`)**.
4. **Rollover Spread Audit (`21:00–23:59 UTC`):** `NQ 15m` (`-6.7R`), `Gold 1H` (`-10.6R`), and `JPX 30m` (`-23.7R`) lost money during rollover; blocking `21–22 UTC` preserves **`96.6%` (`$512k / $530k`)** of `9E` equity, and charging `4×` rollover spread keeps `$464,849` (`1.34` Sharpe). Live MT5 `InpMaxSpreadRiskFrac = 0.25` guards rollover automatically.
5. **Archived `9E` / `10E` Overfitting Suite (`191` Portfolios):** Zero (`0/150`) Coin-Flip (`18%` green, `-3.26%` CAGR) or Blind Monkey (`28%` green, `-3.07%` CAGR) portfolios matched `10E` (`p = 0.0196`), while **`40/40` (`100%`)** of Local Jitters remained profitable. ![10-Engine Overfitting & Monkey Audit](artifacts/10engine_overfitting_monkey_audit.png)

---

## 4. `11E` Monthly Compounding Ledger (`Choice 2 R6 Tilt + C1 + C2`, `1.0× Personal CFD Base`)
**`12 / 12` Profitable Years** | `$100,000 → $824,636` (`19.46%` CAGR | `-8.38%` Closed DD | **`-8.33%` `1H` Floating DD** | `1.74` Sharpe | `2.34` Calmar | `100/143 = 69.9%` PosMo | Worst Month `-3.77%`)

| Year | Jan | Feb | Mar | Apr | May | Jun | Jul | Aug | Sep | Oct | Nov | Dec | **Yr Ret** | **End Equity** |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **2015** | -1.9% | +2.0% | +2.5% | +4.3% | +0.1% | -3.1% | +2.1% | +0.4% | -1.2% | +1.2% | +3.7% | -3.3% | **+6.6%** | `$106,582` |
| **2016** | -3.2% | +6.0% | +0.9% | +1.2% | -0.9% | +2.5% | +0.4% | -0.5% | -3.5% | -0.9% | +1.5% | +5.2% | **+8.6%** | `$115,727` |
| **2017** | +1.3% | -1.1% | +0.7% | -1.5% | -3.7% | +0.8% | +2.5% | +0.9% | +7.2% | +5.1% | +3.1% | -1.6% | **+13.9%** | `$131,792` |
| **2018** | +5.5% | +1.1% | -2.1% | +1.6% | -0.9% | +2.3% | -1.1% | +2.9% | +2.0% | +0.6% | +0.9% | +2.2% | **+15.9%** | `$152,808` |
| **2019** | +2.7% | +1.5% | +1.7% | +5.8% | -2.0% | +5.0% | -0.1% | +0.1% | +1.2% | +0.6% | -0.6% | +1.9% | **+19.0%** | `$181,822` |
| **2020** | +1.6% | +2.7% | -3.1% | +1.3% | +2.4% | +2.8% | +6.8% | +2.1% | -1.6% | +1.3% | +3.5% | +8.9% | **+32.0%** | `$239,927` |
| **2021** | +2.5% | +1.4% | +1.3% | -3.7% | +2.4% | -2.7% | +2.5% | +1.4% | +2.8% | -0.3% | +3.4% | -1.4% | **+9.6%** | `$263,051` |
| **2022** | -0.5% | +5.4% | +2.5% | -3.8% | +0.5% | +3.3% | -2.7% | +1.4% | **-3.5%** | -0.3% | +0.3% | +0.1% | **+2.2%** | `$268,957` |
| **2023** | +6.5% | +1.0% | +4.2% | +0.1% | +2.2% | +4.3% | +1.2% | +1.7% | -0.1% | -2.4% | +7.7% | -1.1% | **+27.8%** | `$343,762` |
| **2024** | -0.4% | +3.2% | +7.4% | -1.1% | +5.9% | +5.8% | **+10.6%** | +4.7% | +2.0% | +1.0% | -0.8% | -3.7% | **+39.6%** | `$480,026` |
| **2025** | +3.2% | +0.4% | -0.1% | +1.9% | +2.3% | +6.5% | -0.6% | +8.8% | +9.2% | +8.5% | +2.7% | -2.0% | **+48.3%** | `$711,825` |
| **2026** | +4.8% | -1.7% | +0.5% | +1.8% | +4.9% | +1.2% | -3.2% | +5.6% | -1.5% | +1.9% | +0.8% | — | **+15.8%** | **`$824,636`** |

---

## 5. Production MetaTrader 5 Execution (`v4.30`) & Reproducibility

- **MQL5 Master EA (`v4.30`, `0 errors, 0 warnings`):** [`mt5/ConfigE_10Engine_Master_EA.mq5`](mt5/ConfigE_10Engine_Master_EA.mq5) + compiled [`.ex5`](mt5/ConfigE_10Engine_Master_EA.ex5) runs all **`11` active engines (`9E + BTC C1 + BTC C2`)**, defaults to `InpPropRuleMode = PROP_RULE_B`, `InpRegimeMode = REGIME_R6_SMA50_TILT` (switchable to `REGIME_R5_PROP_SHIELD`), `InpDailyMaxLossUsd = 3600`, `InpUseNewsGuard = true` (`±5 min`), and `InpMaxSpreadRiskFrac = 0.25`.

```bash
pip install -r requirements.txt
python scripts/run_the5ers_nov2026_exact_audit.py       # 11E Exact Nov 2026 The5ers Spec (Swap-Free Pro, $350k/$500k Salary & Margin)
python scripts/run_11e_daily_eval_and_freq_audit.py     # 11E Rolling Daily-Buy Eval Pass Times, 5k MC & Trade Frequency
python scripts/run_regime_choices_audit.py                # 3 Final Choices: Baseline 9E vs R6 SMA50 Tilt vs R5 Prop-Shield
python scripts/run_dual_version_personal_and_ruleb_audit.py # Personal $100k: Unrestricted vs Rule B (All Frictions)
python scripts/run_lot_vs_pct_risk_audit.py                # Dynamic % Risk vs Proportional Fixed-Lot Sizing Audit
python scripts/run_the5ers_rule_b_audit.py                # The5ers High Stakes + Rule B (1H Ledger, Cohorts & MC)
python scripts/run_10engine_overfitting_monkey_audit.py   # 191-Portfolio Jitter, 50/50 Coin-Flip & Monkey Placebos
```

### Complete Documentation Index
- **`11E` (`9E + BTC C1 & C2`) Full Audit, Edge Decay, Daily-Buy Pass Times & Competition Setup:** [`docs/CRYPTO_11E_PORTFOLIO_AND_VALIDATION.md`](docs/CRYPTO_11E_PORTFOLIO_AND_VALIDATION.md)
- **Complete Strategy Specifications (`11 Active = E1–E9 + C1–C2`, `E10/C3–C6` Rejections):** [`docs/STRATEGY_RULES.md`](docs/STRATEGY_RULES.md)
- **The5ers High Stakes (`4%/8%`, Strict `$4k` Cap, Swap-Free Pro & Scaling Salary):** [`docs/THE5ERS_HIGH_STAKES_RULE_B.md`](docs/THE5ERS_HIGH_STAKES_RULE_B.md)
- **3 Final Regime Choices (`Baseline` vs. `R6 Tilt` ★ vs. `R5 Prop-Shield`):** [`docs/REGIME_3_CHOICES_AND_SMA50_RULES.md`](docs/REGIME_3_CHOICES_AND_SMA50_RULES.md)
- **Personal `$100K` Report (`Unrestricted` vs `Rule B`, All Real Frictions):** [`docs/PERSONAL_100K_UNRESTRICTED_VS_RULE_B.md`](docs/PERSONAL_100K_UNRESTRICTED_VS_RULE_B.md)
- **Dynamic `%` Risk vs Fixed-Lot Sizing Audit:** [`docs/LOT_SIZING_VS_PCT_RISK_AUDIT.md`](docs/LOT_SIZING_VS_PCT_RISK_AUDIT.md)
- **Zero-Illusion Backtesting Playbook ("Holy Grail" Anti-Hype Guide):** [`docs/BACKTESTING_HOLY_GRAIL.md`](docs/BACKTESTING_HOLY_GRAIL.md)
- **Forensic Robustness, Outlier Checks & Darwinex VaR:** [`docs/FORENSIC_AUDIT_AND_ROBUSTNESS.md`](docs/FORENSIC_AUDIT_AND_ROBUSTNESS.md)
- **Transaction Costs, Swaps, Prop Policy & 143-Month Legacy Reference:** [`docs/FRICTION_AND_COMMISSIONS.md`](docs/FRICTION_AND_COMMISSIONS.md) | [`docs/PROP_FIRM_POLICY.md`](docs/PROP_FIRM_POLICY.md) | [`docs/MONTHLY_LEDGER_2015_2026.md`](docs/MONTHLY_LEDGER_2015_2026.md)
