# Multi-Asset Systematic Alpha Portfolio (`Indices, Metals, FX & Crypto | 2015–Nov 2026`)

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![12E Active Engines](https://img.shields.io/badge/12E__portfolio-9E__%2B__BTC__C1%2FC2__%2B__N1__NQ__ER20-green.svg)]()
[![Swap-Adjusted Sharpe](https://img.shields.io/badge/12E__personal__sharpe-2.05-brightgreen.svg)]()
[![MT5 Tested](https://img.shields.io/badge/MT5__ICMarkets__2025--26-PF__1.17-blue.svg)]()
[![MQL5 Live Engine](https://img.shields.io/badge/MQL5__EA-v4.40__12E__0__errors-blue.svg)]()
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

An institutional, zero-lookahead, **swap-adjusted `12-Engine` (`9E` + `BTC C1/C2` + `N1` NQ M5 Noise-ER20 Gap, `Rule B` anti-hedge)** systematic trading framework across **7 international markets** — US Equity Indices (**`NQ`**, **`SPX500`**), European Equities (**`DE40 / DAX`**), Asia-Pacific Equities (**`JPXJPY / Nikkei 225`**), Precious Metals (**`XAUUSD / Gold`**), G10 FX (**`EURUSD`**), and Crypto (**`BTCUSD`**) — spanning **`2015-01-01` to `2026-11-13`** (`11.86` years; `BTCUSD` `2018–2026`).

> **New `v4.40` (`12E` = `11E` + `N1` NQ M5 Noise-ER20 + Cash Gap Alignment) Production Release (`% Risk` Only, Real Swaps & Frictions):**
> - **Standalone `N1` (`NQ M5 Noise-ER20 + Cash Gap Alignment`, `@ 1.25 pt` MNQ, `15:55 NY` EOD Flat):** `1,261` trades | `40.8%` WR | **`+268.7 R` Net** (`+352.5 R` Gross) | **`PF 1.42`** | **`-24.5 R`** Max DD | **`1.23` Sharpe** (`12/12` positive years, `0` edge decay `Slope t = +0.45`, beats `100%` of random monkeys).
> - **Personal Account (`ICMarkets MT5`, `Unrestricted`, `BTCUSD CFD Base 20%/yr`):** **Choice 2 (`R6 SMA50 Tilt` ★)** grows `$100,000 → $1,563,080` at `1.0×` (**`26.08%` CAGR**, `-10.86%` `1H` Floating DD, **`12/12` profitable years**, **`2.05` Sharpe**, `2.40` Calmar) and **`$5,724,378`** at `1.5×` (`40.66%` CAGR, `-15.87%` `1H` DD)!
> - **Prop Account (`The5ers High Stakes`, `Rule B` + `Nov 30, 2026` Exact Rules + `Strict $4k` Cap):**
>   - *Choice 3 (`R5 Shield`) `Safe` (`1.50/1.25 -> 1.00`):* **`+$299,996`** Standard Swaps ON (**`0/0` blows**, `$500k` tier, **`100.0%` daily-buy pass**, `25.2%` peak margin) | **`+$856,456`** Swap-Free PRO + Official Salary!
>   - *Choice 2 (`R6 Tilt`) `Safe` (`1.50/1.25 -> 1.00`):* **`+$285,562`** Standard Swaps ON (**`0/0` blows**, `$500k` tier, `90.7%` pass, `30.1%` peak margin) | **`+$865,574`** Swap-Free PRO + Official Salary!
>   - *Choice 3 (`R5 Shield`) `Sweet` (`2.00/1.50 -> 1.25`):* **`+$330,135`** Standard Swaps ON (`1/1` blows, `$500k` tier, `97.8%` pass) | **`+$877,852`** Swap-Free PRO + Official Salary!
> - **Full Reports:** [`docs/NQ_M5_NOISE_ER20_GAP_12E_REPORT.md`](docs/NQ_M5_NOISE_ER20_GAP_12E_REPORT.md) | [`docs/CRYPTO_11E_PORTFOLIO_AND_VALIDATION.md`](docs/CRYPTO_11E_PORTFOLIO_AND_VALIDATION.md) | [`docs/STRATEGY_RULES.md`](docs/STRATEGY_RULES.md) | [`docs/THE5ERS_HIGH_STAKES_RULE_B.md`](docs/THE5ERS_HIGH_STAKES_RULE_B.md).

![12E NQ M5 Noise-ER20 Gap Full Report](artifacts/m5_noise_er20_gap_full_report.png)

---

## 1. Complete `12-Engine` Portfolio Architecture (`9E + BTC C1/C2 + N1 | E10 Disabled`)

All **12 active strategies** run inside [`mt5/ConfigE_10Engine_Master_EA.mq5`](mt5/ConfigE_10Engine_Master_EA.mq5) (**`v4.40`**, `0 errors, 0 warnings`) using dynamic **`ATR`-normalized `% Risk`** (`0.35%` `E1` / `0.25%` `N1` / `0.15%` `E2–E9, C1, C2` at `1.0×`). Every entry executes strictly at the open of bar `[i]` from signals on completed bar `[i-1]`.

| # | Strategy Engine | Market | Timeframe & Entry Rule | SL (`ATR` / Min) | Target / Exit | Trades (`WR%`) | Net R (Post-Swap/Cost) | Base Risk (`1.0×`) |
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
| **C1** | **BTC `1H` Keltner (`20, 3.0`)** ★ | `BTCUSD` | `1h` Both-Dirs `Close` breaks `EMA(20) ± 3.0×ATR(14)` | `2.0× ATR` (`0.25%`) | **`1:6.0 R`** | `480` (`24.0%`) | **`+230.2 R`** *(CFD, t=3.56)* | **`0.15% ($150)`** |
| **C2** | **BTC `4H` Keltner (`15, 3.0`)** ★ | `BTCUSD` | `4h` Long-Only `Close` breaks `EMA(15) + 3.0×ATR(14)` | `2.0× ATR` (`0.25%`) | **`1:3.0 R`** | `82` (`50.0%`) | **`+72.1 R`** *(CFD, t=3.97)* | **`0.15% ($150)`** |
| **N1** | **NQ `M5` Noise-ER20 Gap** ★ | `NQ` | `M5` `[09:40, 15:00) NY`: `NoiseBand` + `ER20>0.40` + `EMA16` + `8-bar` + **`CashGap>0/<0`** | `2.0× ATR14_SMA` (`2.5 pt`) | **`3.5× Trail` / `15:55 NY`** | `1,261` (`40.8%`) | **`+268.7 R`** *(MNQ, t=4.56)* | **`0.25% ($250)`** |
| *Off* | *E10 SPX `4H` BB `30/2.50`* | *SPX500* | *Disabled (`InpEnable_SPX_MR = false`): `-86%` CFD swap drag* | — | *1:2.0 R* | *317* | *—* | *0.00% (Off)* |

> **3 Selectable `D1 SMA(50)` Portfolio Choices (`ENUM_REGIME_MODE` in `v4.40`):**  
> - **Choice 1 (`Baseline`):** `1.00×` on all `12` engines (`Personal 1.0×`: `$1,500,695`, `25.65%` CAGR, `-10.45%` DD, `2.02` Sharpe).  
> - **Choice 2 (`R6 SMA50 Tilt` ★):** Scales `E1–E7` Trend/Breakout trades to **`1.20×`** aligned with `D1_Close[1] > D1_SMA50[1]` and **`0.65×`** counter (`E8–E9`, `C1–C2`, and `N1` stay `1.00×`). **Best overall for Personal (`$1,563,080` `1.0×` / `$5,724,378` `1.5×`, `2.05` Sharpe) & The5ers `Safe` (`+$285.6k`, `0/0` blows).**  
> - **Choice 3 (`R5 Prop-Shield` ★ for Prop):** Skips counter-`SMA50` `E1–E7` trades (`0.00×`), keeps `E1–E7` aligned (`1.00×`), `E8–E9` (`1.00×`), `C1–C2` (`1.00×`), and **`N1` (`1.00×`)**. **Delivers `100.0%` clean first-try pass & `0/0` blows on The5ers `Safe` (`+$300.0k` Standard / `+$856.5k` w/ Salary) and `+$330.1k` Standard on `Sweet`!**

---

## 2. Clean 2-Account Matrix (`12E`, Real Swaps, Commissions & `1H` DD)

### A. Personal Account (`ICMarkets MT5`, `Unrestricted`, `BTCUSD CFD Base` + `1.25 pt` MNQ)
| Portfolio Choice (`12E`) | `1.0×` End Equity (`CAGR`) | `1.0× 1H DD` | `1.0× Sharpe / Calmar` | `1.5×` End Equity (`CAGR / 1H DD`) |
| :--- | :---: | :---: | :---: | :---: |
| **Choice 1: `Baseline 12E`** | `$1,500,695` (`25.65%`) | `-10.45%` | `2.02 / 2.45` | `$5,369,605` (`-15.26%`) |
| **Choice 2: `R6 Tilt ★ (12E)`** | **`$1,563,080` (`26.08%`)** | `-10.86%` | **`2.05 / 2.40`** | **`$5,724,378` (`40.66% / -15.87%`)** |
| **Choice 3: `R5 Prop-Shield (12E)`** | `$957,180` (`21.00%`) | **`-9.98%`** | `2.03 / 2.10` | `$2,820,181` (`-14.61%`) |

### B. Prop Account (`The5ers High Stakes`, `Rule B`, `Nov 30, 2026` Exact Rules + Rolling Daily Pass Time)
| Choice (`12E`, `Rule B`) | Preset (`P1/P2->Fd`) | Trades/Weekday (`/mo`) | Bought Every Day (`2018–26`) Clean% (`Med` / `Retry Med`) | Peak Margin | **Standard Swaps ON** (`Blows`, Tier) | **Swap-Free PRO + Salary (`$350k/$500k`)** |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **Choice 3 (`R5 Shield`) ★** | **`Safe` (`1.50/1.25->1.00`)** | `1.45` (`32.6/mo`) | **`100.0%`** (`165.3d` / `165.3d`) | **`25.2%`** | **`+$299,996`** (**`0/0`**, `$500k`) | **`+$856,456`** |
| **Choice 2 (`R6 Tilt`) ★** | **`Safe` (`1.50/1.25->1.00`)** | `1.86` (`41.9/mo`) | **`90.7%`** (`134.8d` / `143.5d`) | **`30.1%`** | **`+$285,562`** (**`0/0`**, `$500k`) | **`+$865,574`** |
| **Choice 3 (`R5 Shield`)** | **`Sweet` (`2.00/1.50->1.25`)** | `1.45` (`32.6/mo`) | **`97.8%`** (`133.4d` / `134.8d`) | `31.9%` | **`+$330,135`** (`1/1`, `$500k`) | **`+$877,852`** |
| Choice 2 (`R6 Tilt`) | `Sweet` (`2.00/1.50->1.25`) | `1.86` (`41.9/mo`) | `88.4%` (**`104.4d`** / `111.6d`) | `43.3%` | `+$208,887` (`4/4`, `$350k`) | `+$593,824` |

*(Previous **`11E`** benchmarks remain archived in [`docs/CRYPTO_11E_PORTFOLIO_AND_VALIDATION.md`](docs/CRYPTO_11E_PORTFOLIO_AND_VALIDATION.md).)*

---

## 3. Anti-Overfitting, Edge Decay & Time-of-Day Spread Verification

1. **`N1` (`NQ M5 Noise-ER20 + Cash Gap`) Validation (`2015–2026`):** `0.05` daily correlation to `11E`; `12/12` profitable years (`2015–19 Sh +0.99`, `2020–23 +1.33`, `2024–25 +1.47`, `2026 +1.68` @ `1.25 pt`); Daily Mean `t = +4.56`; zero decay (`Slope t = +0.45`); beats `100%` (`50/50`) of random monkeys (`Med -0.27` vs Real `+1.23`); retains `+130.8 R` after deleting `-Top20Days` and `+180.3 R (PF 1.26, Sh +0.84)` at `2.50 pt` 2× stress. Unfiltered `ER` & `SL × Trail` grids passed **`30/30` (`100%`)** and **`20/20` (`100%`)** respectively.
2. **`7×7` Neighborhood Plateaus (`C1` & `C2`):** **`40/48` (`83.3%`)** neighbors around `C1` (`Med PF 1.40`) and **`40/40` (`100%`)** around `C2` (`Med PF 1.80`) stay green; blind `2018–21 → 2022–26` walk-forward **`14/15` (`93.3%`)** green (`t = +3.56` & `+3.97`). ![Crypto 7x7 Heatmaps](artifacts/crypto_6strat_heatmaps.png)
3. **Rollover Spread Audit (`21:00–23:59 UTC`):** Live MT5 `InpMaxSpreadRiskFrac = 0.25` guards rollover automatically; `N1` flattens at `15:55 NY` before rollover.
4. **Archived `9E` / `10E` Overfitting Suite (`191` Portfolios):** `0/150` random portfolios matched `10E` (`p = 0.0196`), while `40/40` (`100%`) of local parameter jitters stayed profitable. ![10-Engine Overfitting & Monkey Audit](artifacts/10engine_overfitting_monkey_audit.png)

---

## 4. `12E` Monthly Compounding Ledger (`Choice 2 R6 Tilt + N1 @ 0.25%`, `1.0× Personal MT5`)
**`12 / 12` Profitable Years** | `$100,000 → $1,563,080` (`26.08%` CAGR | `-10.53%` Closed DD | `-10.86%` `1H` Floating DD | **`2.05` Sharpe** | `2.40` Calmar | `109/143 = 76.2%` PosMo | Worst Month `-4.84%`)

| Year | Jan | Feb | Mar | Apr | May | Jun | Jul | Aug | Sep | Oct | Nov | Dec | **Yr Ret** | **End Equity** |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **2015** | -1.8% | +2.1% | +1.6% | +6.4% | +1.0% | -2.1% | +2.0% | -0.8% | -1.4% | +1.0% | +3.3% | -2.6% | **+8.6%** | `$108,631` |
| **2016** | -2.9% | +6.3% | +1.1% | +0.3% | +3.6% | +1.4% | +1.1% | -0.0% | -4.8% | +0.4% | +1.4% | +7.7% | **+15.9%** | `$125,878` |
| **2017** | +1.1% | -3.2% | -0.8% | -1.9% | -4.0% | +2.7% | +2.7% | +4.3% | +5.9% | +5.9% | +5.7% | -1.8% | **+16.9%** | `$147,102` |
| **2018** | +6.4% | +0.1% | -1.0% | +2.6% | -1.7% | +2.0% | +1.1% | +2.2% | +2.3% | +2.3% | +3.6% | +4.7% | **+27.2%** | `$187,167` |
| **2019** | +1.8% | +0.5% | +3.0% | +5.8% | -3.8% | +6.7% | -1.7% | +1.2% | +1.0% | +2.2% | -0.8% | +3.9% | **+21.0%** | `$226,463` |
| **2020** | +1.7% | +4.1% | -4.7% | +1.9% | +1.9% | +4.0% | +6.5% | +2.3% | +1.3% | +2.8% | +2.9% | +8.6% | **+38.2%** | `$312,941` |
| **2021** | +3.7% | +1.2% | +3.5% | -3.1% | +5.0% | -2.6% | +5.1% | +1.5% | +2.6% | +0.4% | +2.5% | +0.0% | **+21.2%** | `$379,315` |
| **2022** | -0.9% | +6.6% | +1.0% | -1.2% | +3.1% | +3.3% | -1.0% | +1.6% | -4.7% | -0.2% | -0.5% | +2.4% | **+9.4%** | `$415,005` |
| **2023** | +6.7% | +0.8% | +4.4% | +0.3% | +3.3% | +5.7% | +0.4% | +2.8% | +0.5% | -3.4% | +6.7% | -1.0% | **+30.3%** | `$540,647` |
| **2024** | +1.4% | +2.7% | +7.4% | -0.5% | +6.1% | +5.8% | **+12.9%** | +5.3% | +3.5% | +1.9% | +0.9% | +0.2% | **+58.3%** | `$855,928` |
| **2025** | +2.3% | +0.5% | +0.6% | +2.1% | +2.8% | +6.0% | -0.7% | +11.0% | +8.9% | +8.9% | +1.8% | -2.9% | **+48.6%** | `$1,272,215` |
| **2026** | +5.4% | -0.8% | +1.5% | +3.3% | +4.5% | +1.0% | -4.0% | +7.5% | +0.4% | +1.6% | +0.8% | — | **+22.9%** | **`$1,563,080`** |

---

## 5. Production MetaTrader 5 Execution (`v4.40`) & Reproducibility

- **MQL5 Master EA (`v4.40`, `0 errors, 0 warnings`):** [`mt5/ConfigE_10Engine_Master_EA.mq5`](mt5/ConfigE_10Engine_Master_EA.mq5) + compiled [`.ex5`](mt5/ConfigE_10Engine_Master_EA.ex5) runs all **`12` active engines (`9E + BTC C1/C2 + N1 NQ M5 Noise-ER20 Gap`)**, defaults to `InpPropRuleMode = PROP_RULE_B`, `InpRegimeMode = REGIME_R6_SMA50_TILT` (switchable to `REGIME_R5_PROP_SHIELD`), `InpNqErRiskPct = 0.25`, `InpDailyMaxLossUsd = 3600`, `InpUseNewsGuard = true` (`±5 min`), and `InpMaxSpreadRiskFrac = 0.25`.

```bash
pip install -r requirements.txt
python scripts/run_12e_nq_m5_noise_er20_gap_audit.py  # 12E Standalone N1 & Personal/The5ers Choice 1/2/3 + Eval Speed
python scripts/run_the5ers_nov2026_exact_audit.py       # 11E Exact Nov 2026 The5ers Spec (Swap-Free Pro, $350k/$500k Salary & Margin)
python scripts/run_11e_daily_eval_and_freq_audit.py     # 11E Rolling Daily-Buy Eval Pass Times, 5k MC & Trade Frequency
python scripts/run_regime_choices_audit.py                # 3 Final Choices: Baseline 9E vs R6 SMA50 Tilt vs R5 Prop-Shield
python scripts/run_dual_version_personal_and_ruleb_audit.py # Personal $100k: Unrestricted vs Rule B (All Frictions)
python scripts/run_lot_vs_pct_risk_audit.py                # Dynamic % Risk vs Proportional Fixed-Lot Sizing Audit
python scripts/run_the5ers_rule_b_audit.py                # The5ers High Stakes + Rule B (1H Ledger, Cohorts & MC)
python scripts/run_10engine_overfitting_monkey_audit.py   # 191-Portfolio Jitter, 50/50 Coin-Flip & Monkey Placebos
```

### Complete Documentation Index
- **`12E` (`11E + N1 NQ M5 Noise-ER20 Gap`) Complete Report, Research & Monthly/Prop Ledgers:** [`docs/NQ_M5_NOISE_ER20_GAP_12E_REPORT.md`](docs/NQ_M5_NOISE_ER20_GAP_12E_REPORT.md)
- **`11E` (`9E + BTC C1 & C2`) Audit, Edge Decay, Daily-Buy Pass Times & Competition Setup:** [`docs/CRYPTO_11E_PORTFOLIO_AND_VALIDATION.md`](docs/CRYPTO_11E_PORTFOLIO_AND_VALIDATION.md)
- **Complete Strategy Specifications (`12 Active = E1–E9 + C1–C2 + N1`, `E10/C3–C6` Rejections):** [`docs/STRATEGY_RULES.md`](docs/STRATEGY_RULES.md)
- **The5ers High Stakes (`4%/8%`, Strict `$4k` Cap, Swap-Free Pro & Scaling Salary):** [`docs/THE5ERS_HIGH_STAKES_RULE_B.md`](docs/THE5ERS_HIGH_STAKES_RULE_B.md)
- **3 Final Regime Choices (`Baseline` vs. `R6 Tilt` ★ vs. `R5 Prop-Shield`):** [`docs/REGIME_3_CHOICES_AND_SMA50_RULES.md`](docs/REGIME_3_CHOICES_AND_SMA50_RULES.md)
- **Personal `$100K` Report (`Unrestricted` vs `Rule B`, All Real Frictions):** [`docs/PERSONAL_100K_UNRESTRICTED_VS_RULE_B.md`](docs/PERSONAL_100K_UNRESTRICTED_VS_RULE_B.md)
- **Dynamic `%` Risk vs Fixed-Lot Sizing Audit:** [`docs/LOT_SIZING_VS_PCT_RISK_AUDIT.md`](docs/LOT_SIZING_VS_PCT_RISK_AUDIT.md)
- **Zero-Illusion Backtesting Playbook ("Holy Grail" Anti-Hype Guide):** [`docs/BACKTESTING_HOLY_GRAIL.md`](docs/BACKTESTING_HOLY_GRAIL.md)
- **Forensic Robustness, Outlier Checks & Darwinex VaR:** [`docs/FORENSIC_AUDIT_AND_ROBUSTNESS.md`](docs/FORENSIC_AUDIT_AND_ROBUSTNESS.md)
- **Transaction Costs, Swaps, Prop Policy & 143-Month Legacy Reference:** [`docs/FRICTION_AND_COMMISSIONS.md`](docs/FRICTION_AND_COMMISSIONS.md) | [`docs/PROP_FIRM_POLICY.md`](docs/PROP_FIRM_POLICY.md) | [`docs/MONTHLY_LEDGER_2015_2026.md`](docs/MONTHLY_LEDGER_2015_2026.md)
